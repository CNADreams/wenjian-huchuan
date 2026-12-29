# -*- coding: utf-8 -*-
"""服务端可独立测试的工具：文件哈希与可选 mDNS 局域网发现。

从 serve.py 低风险抽出（见 docs/ARCHITECTURE.md）。serve.py 单独部署、
本模块缺失时会自动降级（哈希走内联实现，mDNS 不广播），不破坏启动。
只用标准库，无硬依赖。
"""
import hashlib
import socket
import struct
import threading

MDNS_GROUP = '224.0.0.251'
MDNS_PORT = 5353
DEFAULT_HOSTNAME = 'phoneshare'


def file_sha256(path, chunk_size=1024 * 1024):
    """流式计算文件 SHA256，返回小写十六进制；大文件不占内存。"""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# ---------- 最小 mDNS responder ----------
# 只回答 <hostname>.local 的 A 记录查询，让手机可用
# http://phoneshare.local:端口 访问，不必记局域网 IP。
# Android 部分浏览器/系统对 .local 解析支持不一，属可选增强：
# 解析不了时仍可用 IP 或二维码，README 已说明。

def _encode_name(name):
    out = b''
    for label in name.rstrip('.').split('.'):
        raw = label.encode('utf-8')
        out += bytes([len(raw)]) + raw
    return out + b'\x00'


def _parse_questions(data):
    """解析 DNS 查询的问题段，返回 [(name, qtype)]；解析失败返回 []。"""
    try:
        if len(data) < 12:
            return []
        qdcount = struct.unpack('>H', data[4:6])[0]
        pos = 12
        questions = []
        for _ in range(qdcount):
            labels = []
            while True:
                if pos >= len(data):
                    return []
                length = data[pos]
                if length == 0:
                    pos += 1
                    break
                if length & 0xC0 == 0xC0:  # 压缩指针：问题段一般不用，放弃
                    return []
                pos += 1
                labels.append(data[pos:pos + length].decode('utf-8', 'ignore'))
                pos += length
            if pos + 4 > len(data):
                return []
            qtype, _qclass = struct.unpack('>HH', data[pos:pos + 4])
            pos += 4
            questions.append(('.'.join(labels).lower(), qtype))
        return questions
    except Exception:
        return []


def build_mdns_response(query, hostname, ip):
    """若 query 在问 hostname.local 的 A 记录，构造响应包；否则 None。"""
    target = (hostname or DEFAULT_HOSTNAME).lower() + '.local'
    hit = any(name == target and qtype in (1, 255)
              for name, qtype in _parse_questions(query))
    if not hit:
        return None
    try:
        rdata = socket.inet_aton(ip)
    except OSError:
        return None
    header = struct.pack('>HHHHHH', 0, 0x8400, 0, 1, 0, 0)  # 响应+权威
    answer = (_encode_name(target)
              + struct.pack('>HHIH', 1, 0x8001, 120, len(rdata)) + rdata)
    return header + answer


class MdnsResponder(threading.Thread):
    """后台线程监听 mDNS 组播并回答 A 查询；任何失败静默退出。"""

    def __init__(self, ip, hostname=DEFAULT_HOSTNAME):
        super().__init__(daemon=True, name='phoneshare-mdns')
        self.ip = ip
        self.hostname = hostname
        self._stop = threading.Event()

    def stop(self):
        self._stop.set()

    def run(self):
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('', MDNS_PORT))
            mreq = struct.pack('4s4s', socket.inet_aton(MDNS_GROUP),
                               socket.inet_aton('0.0.0.0'))
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
            sock.settimeout(1.0)
            while not self._stop.is_set():
                try:
                    data, addr = sock.recvfrom(4096)
                except socket.timeout:
                    continue
                resp = build_mdns_response(data, self.hostname, self.ip)
                if resp:
                    try:
                        sock.sendto(resp, (MDNS_GROUP, MDNS_PORT))
                    except OSError:
                        pass
        except Exception:
            pass  # 端口被占/无权限等：静默跳过，不影响主服务
        finally:
            if sock is not None:
                try:
                    sock.close()
                except OSError:
                    pass


def start_mdns(ip, hostname=DEFAULT_HOSTNAME):
    """启动 mDNS 广播线程并返回它；ip 无效时返回 None。"""
    if not ip or ip.startswith('127.'):
        return None
    responder = MdnsResponder(ip, hostname)
    responder.start()
    return responder


# ---------- 单文件分享签名（时效链接） ----------
import base64 as _base64
import hashlib as _hashlib
import hmac as _hmac
import json as _json
import time as _time

CLIPBOARD_MAX_CHARS = 20000
CLIPBOARD_HISTORY = 20
SHARE_MAX_HOURS = 24 * 30


def _b64u(raw):
    return _base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')


def _b64u_decode(text):
    text = str(text or '')
    return _base64.urlsafe_b64decode(text + '=' * (-len(text) % 4))


def make_share_token(key, rel_path, expires_at):
    """生成带时效签名的分享 token：payload.mac，mac 为 HMAC-SHA256。"""
    payload = _json.dumps({'p': str(rel_path), 'exp': int(expires_at)},
                          ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    body = _b64u(payload)
    mac = _hmac.new(key, body.encode('ascii'), _hashlib.sha256).hexdigest()
    return body + '.' + mac


def parse_share_token(key, token, now=None):
    """校验分享 token，返回相对路径；签名不对/已过期/格式坏返回 None。"""
    try:
        body, mac = str(token or '').rsplit('.', 1)
        expect = _hmac.new(key, body.encode('ascii'), _hashlib.sha256).hexdigest()
        if not _hmac.compare_digest(mac, expect):
            return None
        data = _json.loads(_b64u_decode(body).decode('utf-8'))
        exp = int(data.get('exp') or 0)
        if exp <= int(now if now is not None else _time.time()):
            return None
        rel = str(data.get('p') or '')
        if not rel or rel.startswith('/') or '..' in rel.replace('\\', '/').split('/'):
            return None
        return rel
    except Exception:
        return None


def normalize_share_hours(value, default=24):
    """分享有效期（小时）：1..720，非法返回 None。"""
    if value is None or value == '':
        return default
    try:
        hours = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return hours if 1 <= hours <= SHARE_MAX_HOURS else None


def validate_clipboard_text(text):
    """剪贴板文本校验：返回 (ok, 清洗后文本或错误信息)。"""
    if not isinstance(text, str):
        return False, '剪贴板内容必须是文字'
    text = text.strip('\x00')
    if not text.strip():
        return False, '剪贴板内容为空'
    if len(text) > CLIPBOARD_MAX_CHARS:
        return False, '剪贴板内容太长，最多 %d 字' % CLIPBOARD_MAX_CHARS
    return True, text
