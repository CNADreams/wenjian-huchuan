# -*- coding: utf-8 -*-
"""账号口令本地留档存储（DPAPI 加密）。

服务端只存口令哈希；桌面端为了「一键复制登录信息」需要记住刚生成的明文。
旧版把明文直接写进 账号口令.json，本机文件被拷走即等于全部账号密码泄露。
本模块改用 Windows DPAPI（CryptProtectData，绑定当前 Windows 用户）加密后
再落盘：换一台电脑 / 换一个 Windows 账号都解不开。

文件格式（v2）：
    {"__format__": "dpapi-v1",
     "items": {"<账号id>": {"name": ..., "pass_enc": "<base64>", "at": ...}}}
读到旧版明文格式（顶层直接是 {id: {"pass": ...}}）时自动迁移为加密格式。
非 Windows 或 DPAPI 不可用时安全降级：不落盘明文，load 仍可读旧文件
（仅内存返回），save 直接放弃并返回 False，调用方按「本机未留档」处理。
"""
import base64
import ctypes
import json
import os
import sys
import time

FORMAT_TAG = 'dpapi-v1'
_ENTROPY = b'PhoneShare-creds-v1'


class _DataBlob(ctypes.Structure):
    _fields_ = [('cbData', ctypes.c_ulong),
                ('pbData', ctypes.POINTER(ctypes.c_char))]


def _blob(data):
    buf = ctypes.create_string_buffer(data, len(data))
    return _DataBlob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf


def dpapi_available():
    return sys.platform == 'win32' and hasattr(ctypes, 'windll')


def dpapi_protect(plain):
    """明文 str -> 密文 bytes；失败抛 OSError。"""
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    data, _keep1 = _blob(plain.encode('utf-8'))
    entropy, _keep2 = _blob(_ENTROPY)
    out = _DataBlob()
    ok = crypt32.CryptProtectData(
        ctypes.byref(data), 'PhoneShare', ctypes.byref(entropy),
        None, None, 0, ctypes.byref(out))
    if not ok:
        raise OSError('CryptProtectData 失败，错误码 %d' % kernel32.GetLastError())
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(out.pbData)


def dpapi_unprotect(cipher):
    """密文 bytes -> 明文 str；失败抛 OSError。"""
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    data, _keep1 = _blob(cipher)
    entropy, _keep2 = _blob(_ENTROPY)
    out = _DataBlob()
    ok = crypt32.CryptUnprotectData(
        ctypes.byref(data), None, ctypes.byref(entropy),
        None, None, 0, ctypes.byref(out))
    if not ok:
        raise OSError('CryptUnprotectData 失败，错误码 %d' % kernel32.GetLastError())
    try:
        return ctypes.string_at(out.pbData, out.cbData).decode('utf-8')
    finally:
        kernel32.LocalFree(out.pbData)


class CredsStore:
    """口令留档读写。protector/unprotector 可注入，便于非 Windows 测试。"""

    def __init__(self, path, protector=None, unprotector=None):
        self.path = path
        if protector is None and dpapi_available():
            protector, unprotector = dpapi_protect, dpapi_unprotect
        self._protect = protector
        self._unprotect = unprotector

    @property
    def can_encrypt(self):
        return self._protect is not None and self._unprotect is not None

    def _read_raw(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def load(self):
        """返回 {id: {'name','pass','at'}} 明文视图；旧明文格式自动迁移。"""
        raw = self._read_raw()
        if raw.get('__format__') == FORMAT_TAG:
            out = {}
            for acc_id, rec in (raw.get('items') or {}).items():
                if not isinstance(rec, dict):
                    continue
                pw = ''
                enc = rec.get('pass_enc') or ''
                if enc and self.can_encrypt:
                    try:
                        pw = self._unprotect(base64.b64decode(enc))
                    except Exception:
                        pw = ''  # 换了电脑/用户解不开：按未留档处理，不崩
                out[acc_id] = {'name': rec.get('name', ''), 'pass': pw,
                               'at': rec.get('at', 0)}
            return out
        # 旧版明文格式
        out = {}
        for acc_id, rec in raw.items():
            if isinstance(rec, dict):
                out[acc_id] = {'name': rec.get('name', ''),
                               'pass': rec.get('pass', ''),
                               'at': rec.get('at', 0)}
        if out and self.can_encrypt:
            self.save(out)  # 读到旧格式立刻迁移为加密落盘
        return out

    def save(self, data):
        """加密落盘；无加密能力时拒绝写明文，返回 False。"""
        if not self.can_encrypt:
            return False
        items = {}
        for acc_id, rec in (data or {}).items():
            if not isinstance(rec, dict):
                continue
            pw = rec.get('pass') or ''
            items[acc_id] = {
                'name': rec.get('name', ''),
                'pass_enc': base64.b64encode(self._protect(pw)).decode('ascii') if pw else '',
                'at': rec.get('at') or int(time.time()),
            }
        payload = {'__format__': FORMAT_TAG, 'items': items}
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
            tmp = self.path + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(payload, f, ensure_ascii=False, indent=1)
            os.replace(tmp, self.path)
            return True
        except OSError:
            return False

    def remember(self, acc_id, name, pw):
        if not acc_id:
            return False
        data = self.load()
        data[acc_id] = {'name': name, 'pass': pw, 'at': int(time.time())}
        return self.save(data)

    def forget(self, acc_id):
        data = self.load()
        if acc_id in data:
            del data[acc_id]
            return self.save(data)
        return True
