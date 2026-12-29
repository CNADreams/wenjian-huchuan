#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手机 <-> 电脑 文件管理（浏览器版 v8.2）

v8.2 变更（2026-12-15）：
    · 修复部分移动网络拦截 443 端口导致公网地址打不开的问题
    · 公网地址统一附带 Cloudflare 备用 HTTPS 端口 8443，分享页与配置文件同步
    · 隧道脚本、守护脚本与地址解析均支持带端口地址

v8.1 变更（2026-12-15）：
    · 图片/视频预览支持连续浏览：预览层新增「上一个 / 下一个」与位置计数
    · 序列按当前目录的图片与视频顺序生成，可用左右方向键切换
    · 视频继续在浏览器内直接播放，支持拖动进度

v8.0 变更（2026-12-09）：
    · 新增 /api/desk_notify：仅本机回环连接且持管理员口令可读，供桌面端托盘气泡提醒
    · 桌面版启动器轮询本机事件，新设备、删除申请、上传与新消息弹系统托盘气泡
    · 群聊消息不进托盘提醒，避免与群聊页重复打扰
    · 修复删除消息误报「编号格式不对」：请求体的 ids 数组原先被参数过滤丢弃

v7.9.1 变更（2026-12-09）：
    · 访客切换群标签时同步发送目标，群聊消息只进入对应群聊记录
    · 群聊消息从通知记录与弹窗中分离，通知页只保留系统通知和删除申请

v7.5 变更（2026-12-07）：
    · 侧边栏「消息」拆分为「通知」（仅系统通知/删除申请）与「群聊」（文字、群消息、媒体）
    · 群组管理移到「群聊」页；管理员可在群卡片和群标签两处重命名群组，修复重复 id 导致的显示错乱
    · 桌面版单窗口：重复启动只聚焦已有窗口，不再弹出多个应用窗口

v6.22 变更（2026-12-07）：
    · 消息可清理：管理员可删除单条、勾选批量删除、按分区清空（普通/私密/各群）、一键清空全部
    · 删除带图片/视频的消息时，附件文件一起移入回收站（可恢复），消息与文件同步清理
    · 仅管理员可操作，删除后推送事件让其他在线设备自动刷新消息列表

v6.21 变更（2026-12-07）：
    · 侧边栏固定显示：电脑宽屏默认固定在左侧、内容区自动留白，省去每次点「☰」
    · 侧边栏顶部加「固定 / 自动隐藏」开关，选择记在本机；手机窄屏默认仍为抽屉，避免挤占屏幕
    · 访客同样固定显示侧边栏，但管理员专属入口照旧隐藏；网页端与移动端 UI 比例同步优化

v6.20 变更（2026-12-07）：
    · 消息分组：管理员可建多个访客组，每组最多 50 台设备，从已固定并备注过的设备里拉人
    · 一条群消息每位成员只收一次，消息页按「普通 / 管理员私密 / 各群组」分区显示
    · 新增「仅管理员可见」发送目标，访客完全看不到这部分内容
    · 群里可发图片和视频：上传到群文件夹，消息气泡显示缩略图与播放控件，点击可预览
    · 修正改口令时确认框的占位文字，明确写出要填当前管理员口令码

v6.19 变更（2026-12-07）：
    · 固定设备：设备页可把某台设备标为「固定」，系统用浏览器指纹记住它
    · 换 IP、换入口（局域网/公网、IPv4/IPv6）后仍能认出同一台固定设备，不再重复要管理员批准
    · 固定设备会生成一个 12 位设备码，Cookie 丢失时可在等待页输入设备码人工恢复
    · 设备页显示设备码与固定状态；自动识别会推送一条通知给管理员

v6.18 变更（2026-12-07）：
    · 存储空间移到首页：登录后在文件页顶部直接看到占用与磁盘剩余，点「明细」展开各文件夹
    · 「设备」页只保留设备 IP 列表与封禁 IP 列表
    · 侧边栏新增「安全设置」：管理员口令码、访客口令、封禁策略、严格模式移入此页
    · 删除申请改到「消息」页处理，通知弹窗点击后直达对应页面

v6.17 变更（2026-12-07）：
    · 「消息」页加排序下拉：可选「正序（旧→新）」或「倒序（新→旧）」，选择记在本机，刷新后保留

v6.16 变更（2026-12-06）：
    · 电脑端「消息」页：消息气泡和通知记录支持右键菜单，一键复制整条文字
      （有选中文字时优先复制选中部分；局域网 http 下也能用）

v6.15 变更（2026-12-06）：
    · 后台口令设置加「生成」「复制」两个按钮：一键生成强随机口令（16 位，大小写+数字+符号，
      用浏览器 crypto 安全随机数），一键复制到剪贴板（非安全上下文自动回退到旧接口）

v6.14 变更（2026-12-06）：
    · 实时通知：页面开着就有新动态立刻在右下角弹出（服务器推送 /api/events，断线自动重连并补发）
    · 会通知的事：访客上传文件、自己另一台设备传来文件、新设备等待授权/首次来访、
      访客申请删除、删除申请被同意/拒绝、设备被允许/拒绝/移除、有人输错口令或被封禁、文字消息
    · 新增「消息」页（侧边栏，所有角色可见）：像文件传输助手那样发文字给管理员/回访客/群发，
      文字消息存程序目录 messages.json（仅管理员可读全部，访客只看得到自己这段对话）
    · 新增 /api/msg_send、/api/msgs、/api/notify_log；通知记录保留最近 200 条（服务重启清空）
    · 页面在后台时可发系统通知（需 https 且用户授权）；提示音可关
    · 修复 v6.13 遗留问题：同一连接上先来一个普通请求、再来带 JSON 请求体的 POST（解锁/改密码/发消息）时，
      请求体被当成「上一个请求已读过」而不读取，表现为提示「请输入口令码」「消息是空的」。每个请求开始前重置。
    · 接口响应不再顺带下发上一个请求留下的登录 Cookie

v6.13 变更（2026-12-06）：
    · 安全修复：接口响应曾不分身份一律写管理员口令 Cookie，访客换标签页即成管理员；现按身份签发
    · 登录改为 POST，口令不进网址；Cookie 里是本机密钥签出的签名而非口令本身（改口令即失效）
    · 口令类参数（解锁、改设置、SMB 改密码）改走 JSON 请求体
    · SMB「开启共享」只授权 phoneshare，不再开给 Everyone；提权脚本能回传结果
    · 同一端口只允许一个服务进程（allow_reuse_address=False），杜绝新旧进程抢 8080
    · 私人空间自动上锁：进入要输口令码，离开或闲置 300 秒上锁（/api/unlock、/api/lock）
    · 新增 /api/badge + /api/badge_seen（删除申请数、访客新上传数）、/api/usage（存储占用）、
      /api/qr（局域网二维码，需 pip 安装 segno）
    · 配置修改前自动备份到 cfgbak；日志超过 5MB 转存为 server.log.1；server_version 不再硬编码

v6.12 变更（2026-12-05）：
    · 根目录不再显示「私人空间」（管理员经「管理员配置」入口进入，去掉重复入口）
    · 侧边栏「设置」移入「设备」页（合并为「设备与设置」，仅管理员可见）
    · 「设备」页新增「封禁名单」：列出输错口令被封禁的 IP，可一键解封/手动封禁
    · 新增 /api/ban_list（读封禁名单）与 /api/ban_set（unban/ban，仅管理员）

v6.11 变更（2026-12-05）：
    · SMB 共享页新增开关：一键开启/关闭 445 端口共享（提权执行，电脑弹 UAC 确认）
    · SMB 共享页新增账号密码设置：手机直接改 phoneshare 账号密码
    · 新增 /api/smb_status（查询共享/账号状态）与 /api/smb_set（on/off/setpw，仅管理员）
    · 修复：文件列表容器 id="grid" 丢失导致手机「网络错误+看不到文件夹」
    · 「版本更新」入口移到侧边栏最底部，所有角色可见

v6.10 变更（2026-12-05）：
    · 侧边栏新增「设置」页（仅管理员可见）：手机上也能改口令码、访客口令、封禁策略
    · 改口令码/访客口令需二次输入当前口令码确认（防已登录手机被捡走直接改密夺权）
    · 新增 /api/settings（读设置状态，不返回明文）与 /api/settings_set（写设置，同步 lock.json）

v6.9 变更（2026-12-05）：
    · 清理：移除前端残留的「保险箱密码」弹窗逻辑（v6.8 已并入口令码，不再单独提示）
    · 清理：修正变更日志里一段错乱的历史文本

v6.8 变更（2026-12-05）：
    · 管理员密码统一：口令码即全部权限，进「管理员配置」不再单独设/输保险箱密码
    · 保险箱校验值改由口令码生成；管理员登录后自动解锁，访客仍被拦截

v6.7 变更（2026-12-05）：
    · 侧边栏新增「分享」页：一键复制不含口令的纯网址（局域网/公网），口令单独发送
    · 新增 /api/share_info（仅管理员）返回干净公网地址
    · 侧边栏新增「SMB 共享说明」（仅管理员可见），说明 445 状态与关闭方法，不改实际服务

v6.6 变更（2026-12-05）：
    · 恢复访客浏览/搜索/预览/下载与「申请删除」权限（回到 v6.4 的权限模型）
    · 保留 v6.4 的访客上传目录隔离：访客只能往「访客上传」传文件

v6.4 变更（2026-12-05）：
    · 访客专属上传目录「访客上传」，访客只能往这里传，别处只读
    · 单文件上限：管理员 8GB、访客 2GB
    · 安全：上传的 html/svg/xml 不再内联执行，改为下载；加 CSP、nosniff
    · 安全：浏览器端口令由 localStorage 改为 sessionStorage，Cookie 加 HttpOnly

v6.3 变更（2026-12-05）：
    · 访客可上传与下载（仍不能删除、改名、移动、看保险箱、管设备）
    · 修复：分片上传的初始化与落盘未校验保险箱目录，可能被用于往保险箱写入

v6.2 变更（2026-12-05）：
    · 侧边栏新增「管理员配置」，直接进入保险箱目录（私人空间）
    · 仅管理员可见可进；访客看不到该项，服务端仍按保险箱规则拒绝

v6.1 变更（2026-12-05）：
    · 新增侧边栏导航：文件 / 设备，全局切换
    · 设备页显示真实 IP（经隧道时取 CF-Connecting-IP）、机型、系统、浏览器
    · 设备可加备注，便于分辨谁是谁
    · 设备管理（允许/拒绝/移除/备注）开放给管理员在手机上操作，访客一律拒绝

v6.0 变更（2026-12-05）：
    · 访客不能删除：访客端只显示「申请删除」，提交后进入待审批队列
    · 删除申请需管理员同意：在「管理」面板审批，电脑或手机（管理员身份）均可
    · 访客既不能直接删，也不能自行审批；审批接口对访客一律拒绝

v5.9 变更（2026-12-05）：
    · 新增“保险箱文件夹”：共享文件\私人空间
    · 只有管理员身份 + 密码才能打开；访客看不到这个文件夹，也搜不到里面内容
    · 保险箱已并入管理员口令码：登录口令码即全部权限，无需单独密码
    · 公网地址.txt 已从共享根目录移入保险箱，不再对所有人可见

v5.8 变更（2026-12-05）：
    · 新增设备授权：可开启严格模式，新设备需在电脑上批准后才能访问
    · 设备记录可见（名称/IP/最近访问/状态），可允许、拒绝、移除
    · 授权以浏览器本地生成的设备号识别，存于 devices.json
    · 本机 127.0.0.1 永久放行，作为管理入口
    · 可选访客口令（后台设置.txt 的「访客口令：」）：访客只读，只能浏览与下载

v5.7 变更（2026-12-05）：
    · 上传改为任务面板：逐文件显示状态、进度、速度，可单独取消
    · 支持“重试失败”与“全部关闭”，失败不必整批重来
    · 顶部“＋ 上传”改为选择菜单：选择文件 / 拍照上传 / 上传文件夹，并显示目标目录
    · 多文件并发时显示整体进度，不再在文件之间跳

v5.6 变更（2026-12-05）：
    · HEIC/HEIF 不再当作可缩略图格式，改显示扩展名徽标；图片加载失败自动回退
    · 缩略图缓存设上限（3000 条），超出按最久未使用淘汰
    · 回收站超过 30 天自动清理，界面显示总占用
    · 列表支持按名称/时间/大小排序，卡片显示日期
    · 点文件改为页内预览（图片/视频/音频/文本/PDF）
    · 搜索命中关键词高亮，可从结果跳回所在目录
    · 新增“移动到…”；上传改为 2 并发；刷新后重选同一文件可续传
    · 磁盘满、权限不足等错误给出中文提示

v5.5 变更（2026-12-05）：界面改版
v5.4 变更（2026-12-05）：
    · 大文件上传改为 4MB 分片：断线后从已收到的字节处续传，不再整包重来
    · 分片落位按 offset 写入，重复发送同一片不会损坏文件
    · 未完成的分片会话保留 24 小时，启动时自动清理过期会话

v5.3 变更（2026-12-05）：
    · 上传增加完整性校验：收到的字节数不足会报错并删除半截文件，不再“假成功”
    · 上传同名文件自动改名为 xxx(1).ext，不再静默覆盖原文件
    · 单文件下载/预览改为流式发送，不再把整个文件读进内存（5GB 级文件也能传）
    · 支持 HTTP Range：视频可在手机浏览器里拖动进度，下载中断可从断点续传
    · 打包下载改为“服务端生成 + 浏览器直接落盘”，不再在手机内存里堆整个 ZIP
    · 单文件选择时不打包，直接走原文件下载
    · 音视频改为 inline，可在手机浏览器内直接播放
    · 新增文件名搜索（/api/search），大目录按批显示“加载更多”
    · 支持整文件夹上传（保留目录结构）
    · 打包时对已压缩格式（jpg/mp4/zip/apk 等）跳过压缩，加快速度

v5.2 及更早：
    · 口令 + 连续输错封禁（v4）
    · 删除改为移入回收站，可恢复/彻底删除（v5）

用法:
    python serve.py [端口] [目录]
默认:
    端口 8080，目录 D:\\手机互传

后台设置.txt（同目录，兼容旧的 auth.txt）可写如下标注行：
    第一行 = 访问口令（空/删掉 = 不校验）
    第二行 = 可选 "最大错误次数 封禁秒数"，默认 "5 300"
改完保存即生效，不用重启。
"""
import http.server
import socketserver
import os
import sys
import io
import re
import json
import time
import shutil
import hashlib
import hmac
import threading
import mimetypes
import socket
import urllib.parse
import datetime
import zipfile
import base64
import tempfile
import subprocess
import queue
import ssl
from http.server import BaseHTTPRequestHandler

try:
    from ps_common import (file_sha256 as _file_sha256, start_mdns as _start_mdns,
                           make_share_token as _make_share_token,
                           parse_share_token as _parse_share_token,
                           normalize_share_hours as _normalize_share_hours,
                           validate_clipboard_text as _validate_clipboard_text,
                           CLIPBOARD_HISTORY as _CLIPBOARD_HISTORY)
except ImportError:  # serve.py 单独部署时降级：哈希内联实现，mDNS 不广播
    def _file_sha256(path, chunk_size=1024 * 1024):
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()

    def _start_mdns(ip, hostname='phoneshare'):
        return None

    # 分享签名/剪贴板校验的内联降级实现（与 ps_common 保持一致）
    _CLIPBOARD_HISTORY = 20

    def _b64u(raw):
        return base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')

    def _make_share_token(key, rel_path, expires_at):
        payload = json.dumps({'p': str(rel_path), 'exp': int(expires_at)},
                             ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        body = _b64u(payload)
        return body + '.' + hmac.new(key, body.encode('ascii'), hashlib.sha256).hexdigest()

    def _parse_share_token(key, token, now=None):
        try:
            body, mac = str(token or '').rsplit('.', 1)
            expect = hmac.new(key, body.encode('ascii'), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(mac, expect):
                return None
            data = json.loads(base64.urlsafe_b64decode(
                body + '=' * (-len(body) % 4)).decode('utf-8'))
            if int(data.get('exp') or 0) <= int(now if now is not None else time.time()):
                return None
            rel = str(data.get('p') or '')
            if not rel or rel.startswith('/') or '..' in rel.replace('\\', '/').split('/'):
                return None
            return rel
        except Exception:
            return None

    def _normalize_share_hours(value, default=24):
        if value is None or value == '':
            return default
        try:
            hours = int(str(value).strip())
        except (TypeError, ValueError):
            return None
        return hours if 1 <= hours <= 24 * 30 else None

    def _validate_clipboard_text(text):
        if not isinstance(text, str):
            return False, '剪贴板内容必须是文字'
        text = text.strip('\x00')
        if not text.strip():
            return False, '剪贴板内容为空'
        if len(text) > 20000:
            return False, '剪贴板内容太长，最多 20000 字'
        return True, text


def _b64u_decode_text(s):
    """解码前端生成的 URL-safe Base64；用于无查询串下载链接。"""
    s = s.replace('-', '+').replace('_', '/')
    s += '=' * (-len(s) % 4)
    return base64.b64decode(s.encode('ascii')).decode('utf-8')


def _decode_dl_payload(s):
    """解码单段下载地址，返回（口令，文件路径）。"""
    text = _b64u_decode_text(s)
    token, sep, path = text.partition('\n')
    if not sep:
        raise ValueError('bad download payload')
    return token, path


try:
    from PIL import Image
    HAS_PIL = True
except Exception:
    HAS_PIL = False

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
# 桌面版：允许外部指定程序数据目录（配置/日志/回收站等），避免打包后写进临时解压目录
BASE = os.environ.get('PS_BASE_DIR') or os.path.dirname(os.path.abspath(__file__))


def _resolve_root():
    """共享目录优先级：命令行参数 > 同目录 share_dir.txt > 默认值（方便一键部署到任意路径）"""
    if len(sys.argv) > 2 and sys.argv[2].strip():
        return os.path.abspath(sys.argv[2].strip())
    cfg = os.path.join(BASE, 'share_dir.txt')
    if os.path.isfile(cfg):
        try:
            with open(cfg, encoding='utf-8-sig') as f:
                v = f.read().strip()
            if v:
                return os.path.abspath(v)
        except OSError:
            pass
    return os.path.abspath(r'D:\手机互传\共享文件')


ROOT = _resolve_root()
LOG_FILE = os.path.join(BASE, 'server.log')
LOG_MAX = 5 * 1024 * 1024
CFG_BAK_DIR = os.path.join(BASE, 'cfgbak')
_log_lock = threading.Lock()


def backup_cfg(path):
    """改配置前留一份备份到 程序\\cfgbak，每个文件最多留 8 份（v6.13）"""
    try:
        with open(path, 'rb') as f:
            data = f.read()
    except OSError:
        return
    name = os.path.basename(path)
    try:
        os.makedirs(CFG_BAK_DIR, exist_ok=True)
        dst = os.path.join(CFG_BAK_DIR, '%s.%s.bak' % (
            name, datetime.datetime.now().strftime('%Y%m%d-%H%M%S')))
        if os.path.exists(dst):
            return
        with open(dst, 'wb') as f:
            f.write(data)
        olds = sorted(x for x in os.listdir(CFG_BAK_DIR) if x.startswith(name + '.'))
        for x in olds[:-8]:
            try:
                os.remove(os.path.join(CFG_BAK_DIR, x))
            except OSError:
                pass
    except OSError:
        pass
CACHE = os.path.join(BASE, 'thumbcache')
SETTINGS_FILE = os.path.join(BASE, '后台设置.txt')
PUBADDR_FILE = os.path.join(BASE, '公网地址.txt')
# v8.2：部分移动网络会拦截 443 端口，改用 Cloudflare 备用 HTTPS 端口
PUBLIC_PORT = 8443
AUTH_FILE = SETTINGS_FILE if os.path.isfile(SETTINGS_FILE) else os.path.join(BASE, 'auth.txt')

# ---------- 访问账号（主账号给指定的人创建的专属账号密码，访客权限） ----------
ACCOUNTS_FILE = os.path.join(BASE, '访问账号.json')


def accounts_load():
    try:
        with open(ACCOUNTS_FILE, encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, list):
            return [a for a in data if isinstance(a, dict) and a.get('name') and a.get('hash')]
    except (OSError, ValueError):
        pass
    return []


def accounts_save(lst):
    try:
        backup_cfg(ACCOUNTS_FILE)
    except Exception:
        pass
    tmp = ACCOUNTS_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(lst, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ACCOUNTS_FILE)


# 口令哈希：新数据统一使用 PBKDF2-HMAC-SHA256，兼容历史单次 SHA-256 并在验证成功后自动升级。
PBKDF2_ITER = 120000
PBKDF2_PREFIX = 'pbkdf2$%d$' % PBKDF2_ITER


def pbkdf2_hash(material, salt):
    return PBKDF2_PREFIX + hashlib.pbkdf2_hmac(
        'sha256', material.encode('utf-8'), str(salt).encode('utf-8'),
        PBKDF2_ITER).hex()


def account_hash(salt, pw):
    return pbkdf2_hash('%s|%s' % (salt, pw), salt)


def verify_account_hash(salt, pw, stored):
    """返回 (是否匹配, 是否为需升级的旧哈希)。"""
    stored = str(stored or '')
    if stored.startswith('pbkdf2$'):
        return hmac.compare_digest(account_hash(salt, pw), stored), False
    legacy = hashlib.sha256(('%s|%s' % (salt, pw)).encode('utf-8')).hexdigest()
    return hmac.compare_digest(legacy, stored), True


def account_secret(acc):
    """Cookie 凭证的签名材料：改密、禁用或删除后旧凭证自动失效"""
    return 'acc:%s:%s' % (acc.get('id', ''), acc.get('hash', ''))


def accounts_find_by_name(name):
    """按账号名查找；已过期账号视为不存在，无法再登录。"""
    for a in accounts_load():
        if a.get('name') == name and not account_expired(a):
            return a
    return None


def accounts_find_by_secret(secret):
    """按签名凭证查找账号；停用或已过期的账号旧凭证立即失效。"""
    if not secret or not secret.startswith('acc:'):
        return None
    for a in accounts_load():
        if a.get('enabled', True) and not account_expired(a) \
                and hmac.compare_digest(account_secret(a), secret):
            return a
    return None


# ---------- 账号权限、登录设备与后台操作记录 ----------
PERM_LABELS = {'view': '浏览文件', 'download': '下载文件', 'upload': '上传文件', 'message': '发送群聊'}
PERM_ALL = tuple(PERM_LABELS)
AUDIT_FILE = os.path.join(BASE, '后台操作记录.json')
LOGIN_FILE = os.path.join(BASE, '账号登录记录.json')
_record_lock = threading.Lock()


def normalize_perms(value=None):
    """权限统一成列表；旧账号没有权限字段时默认全部开放，兼容升级。"""
    if value is None:
        return list(PERM_ALL)
    if isinstance(value, dict):
        return [k for k in PERM_ALL if value.get(k)]
    if isinstance(value, str):
        value = [x.strip() for x in re.split(r'[,，\s]+', value) if x.strip()]
    if isinstance(value, (list, tuple, set)):
        return [k for k in PERM_ALL if k in value]
    return []


def account_perms(acc):
    return normalize_perms(acc.get('perms'))


# ---------- 账号有效期（临时账号） ----------
# expires 存到期时间戳，0 表示永不过期；旧账号没有该字段时按永不过期处理。
ACCOUNT_TTL_PRESETS = (3, 7, 30, 365)
ACCOUNT_TTL_MAX = 3650


def account_expires(acc):
    """账号到期时间戳；0 表示永不过期。"""
    try:
        return int(acc.get('expires') or 0)
    except (TypeError, ValueError):
        return 0


def account_expired(acc, now=None):
    """账号是否已过期。"""
    exp = account_expires(acc)
    if not exp:
        return False
    return exp <= int(now if now is not None else time.time())


def account_days_left(acc, now=None):
    """距离到期的剩余天数（向上取整）；永不过期返回 0，已过期返回 0。"""
    exp = account_expires(acc)
    if not exp:
        return 0
    now = int(now if now is not None else time.time())
    if exp <= now:
        return 0
    return (exp - now + 86399) // 86400


def normalize_ttl_days(value):
    """把有效期天数规范化：0=永不过期，1-3650 天；非法值返回 None。"""
    if value is None or value == '':
        return None
    try:
        days = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    if days == 0:
        return 0
    if 1 <= days <= ACCOUNT_TTL_MAX:
        return days
    return None


def _record_load(path):
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        return [x for x in data if isinstance(x, dict)] if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _record_save(path, rows, limit):
    with _record_lock:
        rows = rows[-limit:]
        try:
            backup_cfg(path)
        except Exception:
            pass
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)


def audit_add(action, detail='', actor='管理员', account_id='', ip='', devid=''):
    row = {'t': int(time.time()), 'action': str(action)[:80], 'detail': str(detail)[:500],
           'actor': str(actor or '管理员')[:80], 'account_id': str(account_id or ''),
           'ip': str(ip or '')[:64], 'devid': str(devid or '')[:64]}
    _record_save(AUDIT_FILE, _record_load(AUDIT_FILE) + [row], 1000)


def login_add(name, ok, ip='', devid='', ua='', account_id='', detail=''):
    info = ua_info(ua)
    row = {'t': int(time.time()), 'name': str(name or '管理员')[:80], 'ok': bool(ok),
           'ip': str(ip or '')[:64], 'devid': str(devid or '')[:64],
           'os': info.get('os', ''), 'model': info.get('model', ''),
           'browser': info.get('browser', ''), 'account_id': str(account_id or ''),
           'detail': str(detail or '')[:200]}
    _record_save(LOGIN_FILE, _record_load(LOGIN_FILE) + [row], 1200)


CLIPBOARD_FILE = os.path.join(BASE, '剪贴板.json')
TRANSFER_FILE = os.path.join(BASE, '传输记录.json')


def clipboard_add(text, actor='管理员'):
    row = {'t': int(time.time()), 'text': text, 'actor': str(actor or '管理员')[:80]}
    _record_save(CLIPBOARD_FILE, _record_load(CLIPBOARD_FILE) + [row],
                 _CLIPBOARD_HISTORY)
    return row


def transfer_add(kind, rel, size, actor='管理员'):
    """传输历史：上传/下载各记一条（账号、文件、大小、时间），保留最近 500 条。"""
    try:
        row = {'t': int(time.time()), 'kind': kind, 'path': str(rel)[:500],
               'name': os.path.basename(str(rel)), 'size': int(size or 0),
               'actor': str(actor or '管理员')[:80]}
        _record_save(TRANSFER_FILE, _record_load(TRANSFER_FILE) + [row], 500)
    except Exception:
        pass


def set_admin_password(pw):
    """首次安装/初始化时写管理员口令；配置文件不存在也能创建。"""
    path = settings_path()
    if not os.path.isfile(path):
        path = SETTINGS_FILE
    try:
        with open(path, encoding='utf-8-sig') as f:
            lines = f.read().splitlines()
    except OSError:
        lines = ['# 手机互传 后台设置', '封禁：5 300']
    out, changed = [], False
    for line in lines:
        label, sep, _value = line.partition('：')
        if not sep:
            label, sep, _value = line.partition(':')
        if sep and label.strip() == '口令码':
            out.append('口令码：' + pw)
            changed = True
        else:
            out.append(line)
    if not changed:
        out.insert(0, '口令码：' + pw)
    backup_cfg(path)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(out) + '\n')
    _auth_cache['mtime'] = None
    return path


def settings_path():
    """口令配置的真实来源。
       v7.1：网页版和桌面版可以共用同一份配置（环境变量 PS_SHARED_SETTINGS）。
       任一方在后台改口令，另一方下一请求按 mtime 自动重读，实现双向同步。
       未指定共享源时，仍用自己目录下的 后台设置.txt / auth.txt。"""
    shared = (os.environ.get('PS_SHARED_SETTINGS') or '').strip()
    if shared and os.path.isfile(shared):
        return shared
    p = os.path.join(BASE, '后台设置.txt')
    return p if os.path.isfile(p) else os.path.join(BASE, 'auth.txt')
FAILS_FILE = os.path.join(BASE, 'authfails.json')
DEV_FILE = os.path.join(BASE, 'devices.json')
LOCK_FILE = os.path.join(BASE, 'lock.json')
DELDIR = os.path.join(BASE, 'deleted')
DELREQ_FILE = os.path.join(BASE, 'delreq.json')
GUEST_DIR = '访客上传'          # 访客只能往这里传，启动时按后台设置覆盖
MAX_UPLOAD = 8 * 1024 ** 3       # 单文件上限 8GB（管理员）
MAX_GUEST_UPLOAD = 2 * 1024 ** 3  # 访客单文件上限 2GB
ZIPDIR = os.path.join(BASE, '_zipcache')
UPCHUNK_DIR = os.path.join(BASE, '_uploadcache')
COOKIE = 'psauth'
VERSION = '11.2.1'

# ---- 登录凭证签名（v6.13）----
# Cookie 里不再放口令本身，放的是「用本机密钥对口令做的签名」。
# 口令一改，旧签名立即对不上，登录态自动作废。
# v7.2：网页版/桌面版共用签名密钥，Cookie 通用——两个窗口同时在线，互不顶掉。
SIGN_FILE = os.path.join(BASE, '.session_key')
_shared_sign = (os.environ.get('PS_SESSION_KEY') or '').strip()
if _shared_sign and os.path.isfile(_shared_sign):
    SIGN_FILE = _shared_sign
_sign_cache = {'key': None}
_sign_lock = threading.Lock()


def _sign_key():
    key = _sign_cache['key']
    if key and len(key) == 32:
        return key
    with _sign_lock:
        key = _sign_cache['key']
        if key and len(key) == 32:
            return key
        try:
            with open(SIGN_FILE, 'rb') as f:
                key = f.read()
        except OSError:
            key = b''
        if len(key) != 32:
            key = os.urandom(32)
            try:
                with open(SIGN_FILE, 'wb') as f:
                    f.write(key)
            except OSError:
                pass
        _sign_cache['key'] = key
        return key


def _sign_mac(pw, nonce):
    msg = 'v1|%s|%s' % (hashlib.sha256(pw.encode('utf-8')).hexdigest(), nonce)
    return hmac.new(_sign_key(), msg.encode('ascii'), hashlib.sha256).hexdigest()


def make_member(pw):
    """给一个口令签发登录凭证（放 Cookie 用）"""
    nonce = os.urandom(12).hex()
    return 'm1.%s.%s' % (nonce, _sign_mac(pw, nonce))


def member_matches(cred, pw):
    """凭证是否有效且对应这个口令"""
    if not cred or not pw or not cred.startswith('m1.'):
        return False
    nonce, _, mac = cred[3:].partition('.')
    if not re.fullmatch(r'[0-9a-f]{24}', nonce) or not re.fullmatch(r'[0-9a-f]{64}', mac):
        return False
    return hmac.compare_digest(_sign_mac(pw, nonce), mac)
SMB_SHARE_NAME = '手机互传'          # SMB 共享名
SMB_ACCOUNT = 'phoneshare'           # SMB 专用本地账号名
IMAGE_EXT = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.heic', '.heif', '.tif', '.tiff'}
VIDEO_EXT = {'.mp4', '.m4v', '.mov', '.mkv', '.webm', '.avi', '.3gp', '.ts', '.flv', '.wmv'}
AUDIO_EXT = {'.mp3', '.flac', '.wav', '.aac', '.m4a', '.ogg', '.opus', '.wma', '.ape'}
# 这些格式本身已压缩，打包时不再重复压缩，只存储
PRECOMPRESSED_EXT = IMAGE_EXT | VIDEO_EXT | AUDIO_EXT | {
    '.zip', '.rar', '.7z', '.gz', '.bz2', '.xz', '.zst',
    '.apk', '.ipa', '.exe', '.msi', '.dmg',
    '.docx', '.xlsx', '.pptx', '.jar', '.whl',
}
os.makedirs(ROOT, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)
os.makedirs(DELDIR, exist_ok=True)
os.makedirs(ZIPDIR, exist_ok=True)
os.makedirs(UPCHUNK_DIR, exist_ok=True)
# 只有 Pillow 能解码的格式才生成缩略图；HEIC/HEIF 不支持，改显示扩展名徽标
THUMB_EXT = IMAGE_EXT - {'.heic', '.heif'}
DEL_RETAIN_DAYS = 30      # 回收站保留天数
THUMB_MAX_FILES = 3000    # 缩略图缓存条目上限
mimetypes.add_type('image/webp', '.webp')
mimetypes.add_type('video/mp4', '.mp4')
mimetypes.add_type('video/webm', '.webm')

_auth_cache = {'mtime': None, 'token': '', 'maxfails': 5, 'locksec': 300}


def log(msg):
    line = '[%s] %s' % (datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg)
    try:
        with _log_lock:
            # v6.13 日志轮转：超过 5MB 先转存为 server.log.1（只留一份）
            if os.path.getsize(LOG_FILE) > LOG_MAX:
                os.replace(LOG_FILE, LOG_FILE + '.1')
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
    except OSError:
        pass
    if sys.stdout:
        try:
            sys.stdout.write(line + '\n')
            sys.stdout.flush()
        except Exception:
            pass


SENSITIVE_PARAMS = ('k', 'pw', 'password', 'token')


def redact(path):
    """日志脱敏：把口令、保险箱密码、打包 token 的值抹成 ***
       既覆盖 ?k= 也覆盖 &k=，并兼容大小写。"""
    out = path or ''
    for name in SENSITIVE_PARAMS:
        out = re.sub(r'(?i)([?&]%s=)[^&\s]*' % re.escape(name), r'\1***', out)
    return out


def eq(a, b):
    """常量时间比对；hmac.compare_digest 不支持非 ASCII 字符串，先编码成 bytes。"""
    try:
        return hmac.compare_digest(a, b)
    except TypeError:
        try:
            return hmac.compare_digest(str(a).encode('utf-8'), str(b).encode('utf-8'))
        except Exception:
            return False


def _auth_numbers(s, default):
    """从字符串里取两个正整数，取不到就用默认值"""
    mf, ls = default
    nums = [x for x in (s or '').replace(',', ' ').replace('，', ' ').split() if x.isdigit()]
    if len(nums) >= 1 and int(nums[0]) > 0:
        mf = int(nums[0])
    if len(nums) >= 2 and int(nums[1]) > 0:
        ls = int(nums[1])
    return mf, ls


def load_auth():
    """统一读取 程序\后台设置.txt（若不存在则退回旧的 auth.txt）
       支持带标注：口令码：xxx ／ 封禁：5 300 ／ 访客口令：xxx ／ 保险箱密码：xxx
       # 开头为注释；SMB 相关行只作记录，不参与口令判断。
    """
    path = settings_path()
    try:
        st = os.stat(path)
    except OSError:
        _auth_cache.update({'mtime': None, 'token': '', 'maxfails': 5, 'locksec': 300,
                            'guest': '', 'lockpw': ''})
        return _auth_cache['token'], 5, 300
    if _auth_cache['mtime'] != st.st_mtime:
        token, maxfails, locksec, guest, lockpw = '', 5, 300, '', ''
        positional = []
        try:
            with open(path, encoding='utf-8-sig') as f:
                raw_lines = f.read().splitlines()
            for raw in raw_lines:
                line = raw.strip()
                if not line or line.startswith('#'):
                    continue
                label, sep, value = line.partition('：')
                if not sep:
                    label, sep, value = line.partition(':')
                if sep:
                    label, value = label.strip(), value.strip()
                    if ('封禁' in label) or ('策略' in label) or ('次数' in label):
                        maxfails, locksec = _auth_numbers(value, (maxfails, locksec))
                    elif ('访客上传' in label) or ('公网' in label) or ('地址' in label) or ('生成时间' in label) or ('隧道' in label):
                        pass  # 仅作记录（隧道脚本自动写入），不参与口令判断
                    elif '访客' in label:
                        guest = value
                    elif '保险箱' in label:
                        lockpw = value
                    elif ('SMB' in label.upper()) or ('共享' in label) or (label == '域'):
                        pass
                    elif ('口令' in label) or ('密码' in label):
                        token = value
                    else:
                        positional.append(line)
                else:
                    positional.append(line)
            positional = [x for x in positional if 'http' not in x.lower()]
            for i, line in enumerate(positional):
                if i == 0 and not token:
                    token = line
                elif i == 1 and all(x.isdigit() for x in line.replace(',', ' ').split()):
                    maxfails, locksec = _auth_numbers(line, (maxfails, locksec))
                elif not guest:
                    guest = line
        except OSError:
            pass
        # v6.8 管理员密码统一：保险箱直接用口令码，不再单独维护一个密码
        if token:
            sync_lock_from_password(token)
        _auth_cache.update({'mtime': st.st_mtime, 'token': token, 'maxfails': maxfails,
                            'locksec': locksec, 'guest': guest, 'lockpw': lockpw})
    return _auth_cache['token'], _auth_cache['maxfails'], _auth_cache['locksec']


def load_guest():
    load_auth()
    return _auth_cache.get('guest', '')


def local_ip_set():
    """本机所有 IPv4 地址 + 回环；用于判定“是不是这台电脑自己在访问”"""
    ips = {'127.0.0.1', '::1'}
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('192.168.1.1', 80))
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return ips


LOCAL_IPS = local_ip_set()


def is_local_ip(ip):
    return ip in LOCAL_IPS or ip.startswith('127.')


def is_loopback(ip):
    """仅本机回环连接：Cloudflare 隧道进程就是从这里连到 8080 的。
       比 is_local_ip 更窄，避免局域网客户端伪造头冒充隧道。"""
    ip = (ip or '').strip()
    return ip.startswith('127.') or ip == '::1' or ip.lower().startswith('::ffff:127.')


_dev_lock = threading.Lock()


def dev_load():
    try:
        with open(DEV_FILE, encoding='utf-8') as f:
            d = json.load(f)
        if isinstance(d, dict):
            d.setdefault('strict', False)
            if not isinstance(d.get('devs'), dict):
                d['devs'] = {}
            return d
    except (OSError, ValueError):
        pass
    return {'strict': False, 'devs': {}}


def dev_save(d):
    try:
        with open(DEV_FILE, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except OSError:
        pass


def ua_info(ua):
    """从 User-Agent 里拆出系统、版本、机型代码、浏览器"""
    ua = ua or ''
    out = {'os': '', 'model': '', 'browser': ''}
    m = re.search(r'Android\s+([0-9.]+)', ua)
    if m:
        out['os'] = 'Android ' + m.group(1)
        tail = re.search(r'Android\s+[0-9.]+;(.*?)(?:\s+Build/|\))', ua)
        if tail:
            for seg in tail.group(1).split(';'):
                s = seg.strip()
                if not s:
                    continue
                low = s.lower()
                if low in ('u', 'wv', 'mobile', 'tablet'):
                    continue
                if re.match(r'^[a-z]{2}(-[a-z]{2,3})?$', s, re.I):
                    continue          # zh-cn 这类语言段，不是机型
                if s.startswith(('Build/', 'AppleWebKit')):
                    continue
                out['model'] = s[:28]
                break
    elif 'iPhone' in ua:
        m = re.search(r'iPhone OS\s+([0-9_]+)', ua)
        out['os'] = 'iOS ' + (m.group(1).replace('_', '.') if m else '')
        out['model'] = 'iPhone'
    elif 'iPad' in ua:
        out['os'] = 'iPadOS'
        out['model'] = 'iPad'
    elif 'Windows NT' in ua:
        out['os'] = 'Windows'
    elif 'Macintosh' in ua:
        out['os'] = 'macOS'
    elif 'Linux' in ua:
        out['os'] = 'Linux'
    if 'MicroMessenger' in ua:
        out['browser'] = '微信'
    elif 'MiuiBrowser' in ua:
        mv = re.search(r'MiuiBrowser/([0-9]+)', ua)
        out['browser'] = '小米浏览器' + ((' ' + mv.group(1)) if mv else '')
    elif 'HuaweiBrowser' in ua:
        out['browser'] = '华为浏览器'
    elif 'Quark' in ua:
        out['browser'] = '夸克'
    elif 'UCBrowser' in ua:
        out['browser'] = 'UC'
    else:
        for name, pat in (('Edge', 'Edg/'), ('Chrome', 'Chrome/'),
                          ('Firefox', 'Firefox/'), ('Safari', 'Safari/')):
            if pat in ua:
                out['browser'] = name
                if name in ('Chrome', 'Edge'):
                    mv = re.search(re.escape(pat) + r'([0-9]+)', ua)
                    if mv:
                        out['browser'] = name + ' ' + mv.group(1)
                break
    return out


def dev_label(ua):
    ua = ua or ''
    if 'iPhone' in ua:
        osname = 'iPhone'
    elif 'iPad' in ua:
        osname = 'iPad'
    elif 'Android' in ua:
        osname = '安卓手机'
    elif 'Windows' in ua:
        osname = 'Windows 电脑'
    elif 'Mac OS X' in ua or 'Macintosh' in ua:
        osname = 'Mac'
    elif 'Linux' in ua:
        osname = 'Linux'
    else:
        osname = '未知设备'
    if 'MicroMessenger' in ua:
        br = '微信'
    elif 'Edg/' in ua:
        br = 'Edge'
    elif 'Chrome/' in ua:
        br = 'Chrome'
    elif 'Firefox/' in ua:
        br = 'Firefox'
    elif 'Safari/' in ua:
        br = 'Safari'
    else:
        br = '浏览器'
    return '%s · %s' % (osname, br)


def dev_touch(devid, ip, ua, state=None, rip=None, fp=None):
    """记录/更新一台设备；state 传入时覆盖原状态；rip 为隧道传回的真实 IP；
       fp 为 v6.19 浏览器指纹，保留最近 6 个以便设备升级浏览器后仍能认出。"""
    if not devid:
        return None
    now = int(time.time())
    with _dev_lock:
        d = dev_load()
        rec = d['devs'].get(devid) or {}
        rec.setdefault('name', dev_label(ua))
        rec['ip'] = ip
        if rip and rip != ip:
            rec['rip'] = rip
        rec['ua'] = (ua or '')[:220]
        fps = rec.setdefault('fps', [])
        if fp and fp not in fps:
            fps.append(fp)
            if len(fps) > 6:
                del fps[:-6]
        rec['last'] = now
        rec.setdefault('first', now)
        rec.setdefault('state', 'auto')
        if state:
            rec['state'] = state
        d['devs'][devid] = rec
        dev_save(d)
        return rec


def lock_load():
    """保险箱配置：{dir, salt, hash, token, hours}"""
    try:
        with open(LOCK_FILE, encoding='utf-8') as f:
            d = json.load(f)
        if isinstance(d, dict) and d.get('dir') and d.get('hash'):
            d.setdefault('hours', 12)
            return d
    except (OSError, ValueError):
        pass
    return None


def lock_save(d):
    backup_cfg(LOCK_FILE)
    try:
        with open(LOCK_FILE, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except OSError:
        pass


def lock_hash(cfg, pw):
    salt = str(cfg.get('salt', ''))
    stored = str(cfg.get('hash', ''))
    if stored.startswith('pbkdf2$'):
        return pbkdf2_hash(salt + (pw or ''), salt)
    return hashlib.sha256((salt + (pw or '')).encode('utf-8')).hexdigest()


def sync_lock_from_password(pw):
    """后台设置里的「保险箱密码」改了，就重建 lock.json 里的盐与校验值"""
    cfg = lock_load()
    if not cfg:
        return
    if eq(lock_hash(cfg, pw), cfg.get('hash', '')):
        if not str(cfg.get('hash', '')).startswith('pbkdf2$'):
            cfg['hash'] = pbkdf2_hash(str(cfg.get('salt', '')) + (pw or ''), cfg.get('salt', ''))
            lock_save(cfg)
        return
    salt = os.urandom(16).hex()
    cfg['salt'] = salt
    cfg['hash'] = pbkdf2_hash(salt + (pw or ''), salt)
    cfg['token'] = hashlib.sha256(os.urandom(32)).hexdigest()[:32]
    lock_save(cfg)
    log('  -> 保险箱已统一到管理员口令码')


def write_settings(field, value):
    """改写 后台设置.txt 里某一项（口令码 / 访客口令 / 封禁），保存即生效。
       返回 True 表示已写入；找不到对应行时返回 False（调用方自行决定是否追加）。
       field: 要匹配的标签关键词（如 '口令码' / '访客口令' / '封禁'）。
       注意「口令码」要精确匹配，避免误改「访客口令」。
    """
    path = settings_path()
    try:
        with open(path, encoding='utf-8-sig') as f:
            lines = f.read().splitlines()
    except OSError:
        return False
    out = []
    changed = False
    for line in lines:
        s = line.strip()
        if s.startswith('#'):
            out.append(line)
            continue
        label, sep, _v = line.partition('：')
        if not sep:
            label, sep, _v = line.partition(':')
        if not sep:
            out.append(line)
            continue
        label = label.strip()
        # 精确匹配：'口令码' 不等于 '访客口令'
        if field == '口令码':
            hit = (label == '口令码')
        elif field == '访客口令':
            hit = (label == '访客口令')
        elif field == '封禁':
            hit = ('封禁' in label) or ('策略' in label) or ('次数' in label)
        else:
            hit = (label == field)
        if hit:
            out.append(label + '：' + value)
            changed = True
        else:
            out.append(line)
    if not changed:
        return False
    backup_cfg(path)
    try:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write('\n'.join(out) + '\n')
    except OSError:
        return False
    # 让 load_auth 下次重读（清掉 mtime 缓存）
    _auth_cache['mtime'] = None
    return True


# v6.13：Windows 的命令行外壳没有控制台就起不来（静默退出码 5）。后台服务是用 pythonw 无窗口启动的，
# 子进程拿不到控制台，所以这里明确给它一个「有控制台但不显示窗口」的环境，查询时也不会在桌面闪黑框。
_PS_FLAGS = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def _run_powershell(script, elevated=False, outfile=None):
    """执行一段 PowerShell 脚本（返回 (ok, stdout, stderr)）。
       脚本先写入唯一命名的临时 .ps1 文件（UTF-8 with BOM），再用 -File 执行，
       避免中文参数在命令行里乱码、以及并发请求互相覆盖临时文件。
       若提供 outfile，脚本应自行把结果写入该文件（用 Set-Content），执行后 Python 读回该文件作为 stdout，
       以规避 pythonw 无控制台时 subprocess 捕获 stdout 为空的问题。
       elevated=True 时通过 Start-Process -Verb RunAs 提权，会在电脑桌面弹 UAC 确认框；
       提权进程无法直接取回输出，故结果只反映「是否成功发起」，实际效果需用查询接口复核。"""
    uniq = '%s_%d' % (re.sub(r'[^A-Za-z0-9_]', '', threading.current_thread().name) or 't',
                      int(time.time() * 1000))
    tmp = os.path.join(_smb_tmpdir(), '_smb_%s.ps1' % uniq)
    try:
        with open(tmp, 'w', encoding='utf-8-sig') as f:
            f.write(script)
    except OSError as e:
        return False, '', '无法写入临时脚本：%s' % e
    if outfile:
        try:
            if os.path.exists(outfile):
                os.remove(outfile)
        except OSError:
            pass
    # stdin 明确给 DEVNULL：后台服务进程的标准输入句柄可能无效，子进程继承到它会直接失败
    try:
        if elevated:
            launcher = (
                "Start-Process -FilePath 'powershell.exe' "
                "-ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-WindowStyle','Hidden','-File','%s' "
                "-Verb RunAs -Wait" % tmp.replace("'", "''")
            )
            # 最多等 3 分钟：要给用户时间在电脑上点 UAC 确认框
            out = subprocess.run(
                ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', launcher],
                stdin=subprocess.DEVNULL, creationflags=_PS_FLAGS, capture_output=True, text=True, encoding='gbk', errors='ignore', timeout=180)
        else:
            out = subprocess.run(
                ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-WindowStyle', 'Hidden', '-File', tmp],
                stdin=subprocess.DEVNULL, creationflags=_PS_FLAGS, capture_output=True, text=True, encoding='gbk', errors='ignore', timeout=30)
        stdout = out.stdout or ''
        # 提权进程的输出拿不到，所以约定由脚本自己把结果写进 outfile
        if outfile and os.path.exists(outfile):
            try:
                with open(outfile, encoding='utf-8-sig') as f:
                    stdout = f.read()
            except OSError:
                pass
        return out.returncode == 0, stdout, out.stderr
    except subprocess.TimeoutExpired:
        return False, '', ('等待电脑上的确认超时，操作未执行' if elevated else '操作超时')
    except OSError as e:
        return False, '', '无法调用 powershell：%s' % e
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass


_smb_cache = {'ts': 0, 'state': None, 'lock': threading.Lock()}


def _smb_tmpdir():
    """v6.22：提权脚本与结果文件放到纯 ASCII 的系统临时目录。
       原先放 BASE（路径含中文「手机互传」），经 Start-Process -Verb RunAs 的
       -ArgumentList 传给提权进程时中文在命令行里会乱码，导致脚本找不到、结果文件写不出，
       表现为「结果不确定」但实际没执行。"""
    d = os.path.join(tempfile.gettempdir(), 'phone_smb')
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        return tempfile.gettempdir()
    return d


def _smb_outfile():
    return os.path.join(_smb_tmpdir(), '_smb_out_%s_%d.txt' % (
        threading.current_thread().name, int(time.time() * 1000)))


def smb_elevated(script):
    """提权执行一段 PowerShell，并把结果带回来。
       script 里把结果放进 $r（成功写 'XX_OK'，出错抛异常）；外层包一层 try/catch，
       把 $r 写进临时文件，Python 再读回来。返回 (执行完成, 结果文本, 错误说明)。"""
    outfile = _smb_outfile()
    wrapped = (
        "$ErrorActionPreference = 'Stop'\n"
        "$r = $null\n"
        "try {\n" + script + "\n}\n"
        "catch { $r = 'ERR:' + $_.Exception.Message }\n"
        "try { Set-Content -LiteralPath '%s' -Value ([string]$r) -Encoding UTF8 } catch {}\n"
    ) % outfile.replace("'", "''")
    try:
        ok, out, err = _run_powershell(wrapped, elevated=True, outfile=outfile)
    finally:
        try:
            if os.path.exists(outfile):
                os.remove(outfile)
        except OSError:
            pass
    return ok, (out or '').strip(), err


def _smb_result(ok, mark, want, what):
    """把提权脚本的结果翻译成给手机的 (ok, json)"""
    if ok and mark == want:
        return True, {'ok': True, 'action': what}
    if mark.startswith('ERR:'):
        return False, {'ok': False, 'error': '没有成功：%s' % mark[4:].strip()}
    if not ok:
        return False, {'ok': False, 'error': '没有等到电脑上的确认，操作未执行（%s）' % (mark or '未点「是」')}
    return False, {'ok': False, 'error': '结果不确定，请点「刷新」查看当前状态'}


def smb_query_state():
    """查询 SMB 共享与账号状态（只读，无需提权）。返回 dict。
       结果通过临时文件回传，规避 pythonw 无控制台时 stdout 捕获失效的问题。
       结果缓存 5 秒，避免并发/重复请求反复拉起 PowerShell 进程。"""
    with _smb_cache['lock']:
        if _smb_cache['state'] is not None and time.time() - _smb_cache['ts'] < 5:
            return _smb_cache['state']
    outfile = _smb_outfile()
    script = (
        "$sh = Get-SmbShare -Name '%s' -ErrorAction SilentlyContinue; "
        "$acct = $false; "
        "try { $u = [ADSI]('WinNT://./%s,user'); $acct = ($null -ne $u) } catch { $acct = $false }; "
        "$l1 = $(if ($sh) { 'SHARE=1|PATH=' + $sh.Path } else { 'SHARE=0' }); "
        "$l2 = 'ACCT=' + $(if ($acct) { '1' } else { '0' }); "
        "Set-Content -Path '%s' -Value ($l1 + \"`n\" + $l2) -Encoding UTF8"
    ) % (SMB_SHARE_NAME, SMB_ACCOUNT, outfile.replace("'", "''"))
    ok, out, err = _run_powershell(script, outfile=outfile)
    try:
        if os.path.exists(outfile):
            os.remove(outfile)
    except OSError:
        pass
    res = {'share': False, 'account': False, 'path': ''}
    for line in (out or '').splitlines():
        line = line.strip()
        if line.startswith('SHARE=1'):
            res['share'] = True
            res['path'] = line.split('PATH=', 1)[1] if 'PATH=' in line else ''
        elif line == 'SHARE=0':
            res['share'] = False
        elif line.startswith('ACCT=1'):
            res['account'] = True
        elif line.startswith('ACCT=0'):
            res['account'] = False
    with _smb_cache['lock']:
        _smb_cache['state'] = res
        _smb_cache['ts'] = time.time()
    return res


def _with_public_port(url):
    """v8.2：给 trycloudflare 地址补上备用端口；已有端口则原样保留。
       手机流量下 443 端口可能被运营商拦截，8443 实测可用。"""
    if not url:
        return ''
    rest = url.split('://', 1)[-1]
    if ':' in rest:
        return url
    return '%s:%d' % (url, PUBLIC_PORT)


def sync_public_addr():
    """把 程序\公网地址.txt 的最新地址同步进 后台设置.txt
       隧道每次重启由 public-tunnel.ps1 调用同名逻辑；服务启动时也跑一次兜底。
       返回同步后的地址（没有地址文件则返回空串）。
    """
    try:
        with open(PUBADDR_FILE, encoding='utf-8-sig') as f:
            txt = f.read()
    except OSError:
        return ''
    m = re.search(r'https://[a-z0-9][a-z0-9-]*\.trycloudflare\.com(?::\d+)?', txt)
    if not m:
        return ''
    url = _with_public_port(m.group(0))
    when = ''
    mt = re.search(r'生成时间[：:]\s*([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]{8})', txt)
    if mt:
        when = mt.group(1).strip()
    path = settings_path()
    try:
        with open(path, encoding='utf-8-sig') as f:
            lines = f.read().splitlines()
    except OSError:
        return url
    out, has_url, has_when = [], False, False
    for l in lines:
        s = l.strip()
        if s.startswith('公网地址：') or s.startswith('公网地址:'):
            out.append('公网地址：' + url)
            has_url = True
        elif s.startswith('公网地址生成时间') or s.startswith('地址生成时间'):
            out.append('公网地址生成时间：' + (when or time.strftime('%Y-%m-%d %H:%M:%S')))
            has_when = True
        else:
            out.append(l)
    if not has_url:
        out += ['', '# ⑥ 公网地址（隧道每次重启自动改写，不用手改）',
                '公网地址：' + url,
                '公网地址生成时间：' + (when or time.strftime('%Y-%m-%d %H:%M:%S'))]
    elif not has_when and when:
        out.append('公网地址生成时间：' + when)
    new = '\n'.join(out) + '\n'
    try:
        if new != ('\n'.join(lines) + '\n'):
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(new)
            log('  -> 后台设置已同步公网地址')
    except OSError:
        pass
    # 同步保险箱内的副本（共享文件\<保险箱>\公网地址.txt）
    try:
        cfg = lock_load()
        if cfg and cfg.get('dir'):
            dst = os.path.join(ROOT, cfg['dir'], '公网地址.txt')
            if os.path.isdir(os.path.dirname(dst)):
                same = False
                if os.path.isfile(dst):
                    with open(dst, 'rb') as fa, open(PUBADDR_FILE, 'rb') as fb:
                        same = (fa.read() == fb.read())
                if not same:
                    shutil.copyfile(PUBADDR_FILE, dst)
                    log('  -> 保险箱内公网地址副本已同步')
    except OSError:
        pass
    return url


class FailStore:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.data = {}
        self.load()

    def load(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                self.data = json.load(f) or {}
        except Exception:
            self.data = {}

    def save(self):
        try:
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f)
        except OSError:
            pass

    def banned(self, ip):
        e = self.data.get(ip)
        if not e:
            return 0
        return max(0, int(float(e.get('until') or 0) - time.time()))

    def fail(self, ip, maxfails, locksec):
        with self.lock:
            now = time.time()
            e = self.data.get(ip) or {'n': 0, 'until': 0}
            e['n'] = int(e.get('n') or 0) + 1
            banned = False
            if e['n'] >= maxfails:
                e['until'] = now + locksec
                e['n'] = 0
                banned = True
            self.data[ip] = e
            self.save()
            return int(e['n']), banned, locksec

    def clear(self, ip):
        with self.lock:
            if ip in self.data:
                del self.data[ip]
                self.save()

    def ban(self, ip, seconds):
        """手动封禁某个 IP 指定秒数（seconds<=0 时表示解封）。"""
        with self.lock:
            if seconds <= 0:
                if ip in self.data:
                    del self.data[ip]
                    self.save()
                return
            e = self.data.get(ip) or {'n': 0, 'until': 0}
            e['until'] = time.time() + seconds
            self.data[ip] = e
            self.save()

    def purge(self):
        with self.lock:
            now = time.time()
            changed = False
            for ip in list(self.data):
                e = self.data.get(ip) or {}
                if not e.get('n') and float(e.get('until') or 0) <= now:
                    del self.data[ip]
                    changed = True
            if changed:
                self.save()


FAILS = FailStore(FAILS_FILE)

# ---- 私人空间自动上锁（v6.13）----
# 记录每台管理员设备「最后一次访问私人空间」的时间；超过 UNLOCK_IDLE_SEC 没有访问就自动上锁。
UNLOCK_IDLE_SEC = 300
_unlock = {'dev': {}, 'lock': threading.Lock()}


def unlock_mark(key):
    """解锁某设备（key 为设备 ID）"""
    if not key:
        return
    with _unlock['lock']:
        dev = _unlock['dev']
        for k in [k for k, ts in dev.items() if time.time() - ts > 86400]:
            dev.pop(k, None)
        dev[key] = time.time()


def unlock_fresh(key):
    """是否处于解锁状态；在解锁状态下每次调用都刷新计时"""
    if not key:
        return False
    now = time.time()
    with _unlock['lock']:
        dev = _unlock['dev']
        ts = dev.get(key)
        if ts is None:
            return False
        if now - ts > UNLOCK_IDLE_SEC:
            dev.pop(key, None)
            return False
        dev[key] = now
        return True


def unlock_drop(key):
    """立即上锁某设备"""
    if not key:
        return
    with _unlock['lock']:
        _unlock['dev'].pop(key, None)


# ---- 新上传提醒（v6.13）----
SEEN_FILE = os.path.join(BASE, 'seen.json')
_seen = {'up': 0.0}
_seen_lock = threading.Lock()


def _seen_load():
    try:
        with open(SEEN_FILE, encoding='utf-8') as f:
            _seen['up'] = float(json.load(f).get('up') or 0)
    except (OSError, ValueError, AttributeError):
        _seen['up'] = 0.0


def _seen_save():
    try:
        with open(SEEN_FILE, 'w', encoding='utf-8') as f:
            json.dump(_seen, f)
    except OSError:
        pass


_seen_load()


def guest_new_uploads():
    """访客上传目录里，比上次查看时间新的条目数"""
    d = os.path.join(ROOT, GUEST_DIR)
    n = 0
    try:
        for name in os.listdir(d):
            try:
                if os.path.getmtime(os.path.join(d, name)) > _seen['up']:
                    n += 1
            except OSError:
                continue
    except OSError:
        return 0
    return n


def seen_mark_up():
    with _seen_lock:
        _seen['up'] = time.time()
        _seen_save()


# ---- 存储占用（v6.13）----
_usage = {'ts': 0.0, 'data': None, 'lock': threading.Lock()}


def _dir_size(p):
    total = 0
    for root, _dirs, files in os.walk(p):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def calc_usage():
    """共享目录下各顶层条目的大小 + 磁盘剩余；结果缓存 60 秒"""
    with _usage['lock']:
        if _usage['data'] is not None and time.time() - _usage['ts'] < 60:
            return _usage['data']
        items = []
        total = 0
        try:
            names = sorted(os.listdir(ROOT))
        except OSError:
            names = []
        for n in names:
            p = os.path.join(ROOT, n)
            try:
                size = _dir_size(p) if os.path.isdir(p) else os.path.getsize(p)
            except OSError:
                continue
            items.append({'name': n, 'size': size, 'size_h': human(size)})
            total += size
        try:
            du = shutil.disk_usage(ROOT)
            free, disk = du.free, du.total
        except OSError:
            free, disk = 0, 0
        _usage['data'] = {'items': items, 'total': total, 'total_h': human(total),
                          'free': free, 'free_h': human(free), 'disk': disk}
        _usage['ts'] = time.time()
        return _usage['data']


# ---- 局域网二维码（v6.13）----
_qr_cache = {}
_qr_lock = threading.Lock()


def make_qr_png(text):
    try:
        import segno
    except ImportError:
        return None
    try:
        buf = io.BytesIO()
        segno.make(text, error='m').save(buf, kind='png', scale=6, border=2)
        return buf.getvalue()
    except Exception:
        return None


def human(n):
    n = float(n)
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return ('%.0f %s' % (n, unit)) if unit == 'B' else ('%.1f %s' % (n, unit))
        n /= 1024.0


def oserr_msg(e):
    """把常见的系统错误翻译成看得懂的话"""
    en = getattr(e, 'errno', None)
    if en == 28:
        return '磁盘空间不足，请先清理共享目录或回收站'
    if en == 13:
        return '没有写入权限'
    if en == 32:
        return '文件正被其他程序占用'
    return str(e)


def safe_path(rel):
    rel = (rel or '').replace('\\', '/').strip('/')
    p = os.path.abspath(os.path.join(ROOT, rel))
    if p == ROOT or p.startswith(ROOT + os.sep):
        return p
    return None


def guest_path_ok(rel):
    """访客的写入目标必须落在「访客上传」目录内"""
    g = GUEST_DIR.strip('/').replace('\\', '/')
    r = (rel or '').replace('\\', '/').strip('/')
    return bool(g) and (r == g or r.startswith(g + '/'))


def guest_write_ok(rel, devid):
    """v6.20：访客可以写到访客上传目录，也可以写到自己所在群的文件夹"""
    if guest_path_ok(rel):
        return True
    if not devid:
        return False
    r = (rel or '').replace('\\', '/').strip('/')
    for g in (group_load()['groups'].values()):
        if devid in (g.get('members') or []) and is_under(r, g.get('dir') or ''):
            return True
    return False


def load_guest_dir():
    """从后台设置读「访客上传目录：」，缺省为 访客上传"""
    try:
        with open(settings_path(), encoding='utf-8-sig') as f:
            for line in f:
                t = line.strip()
                if t.startswith('访客上传目录'):
                    v = t.split('：', 1)[-1].split(':', 1)[-1].strip()
                    v = v.strip('/').replace('\\', '/') or '访客上传'
                    return v
    except OSError:
        pass
    return '访客上传'


def rel_of(abs_path):
    r = os.path.relpath(abs_path, ROOT).replace('\\', '/')
    return '' if r == '.' else r


def unique_path(folder, name):
    """同名文件自动加 (1)、(2)…，避免静默覆盖已有文件"""
    dest = os.path.join(folder, name)
    if not os.path.exists(dest):
        return dest
    base, ext = os.path.splitext(name)
    n = 1
    while True:
        dest = os.path.join(folder, '%s(%d)%s' % (base, n, ext))
        if not os.path.exists(dest):
            return dest
        n += 1


def parse_range(hdr, size):
    """解析单段 Range 头。
    返回 (start, end)；返回 None 表示按完整文件发送；返回 'bad' 表示应当回 416。
    """
    if not hdr or size <= 0:
        return None
    m = re.match(r'^\s*bytes\s*=\s*(\d*)\s*-\s*(\d*)\s*$', hdr)
    if not m:
        return None  # 多段或非法格式：忽略 Range，按整文件发送
    a, b = m.group(1), m.group(2)
    if a == '' and b == '':
        return None
    if a == '':
        # bytes=-N 取末尾 N 字节
        n = int(b)
        if n <= 0:
            return 'bad'
        start = max(0, size - n)
        end = size - 1
    else:
        start = int(a)
        end = int(b) if b != '' else size - 1
        if end < start:
            return 'bad'
    if start >= size:
        return 'bad'
    return start, min(end, size - 1)


def sweep_zipcache(max_age=1800):
    """清理超过 max_age 秒的临时打包文件"""
    try:
        now = time.time()
        for n in os.listdir(ZIPDIR):
            p = os.path.join(ZIPDIR, n)
            try:
                if os.path.isfile(p) and now - os.path.getmtime(p) > max_age:
                    os.remove(p)
            except OSError:
                pass
    except OSError:
        pass


def up_paths(uid):
    """分片上传的临时文件与元信息文件路径"""
    return os.path.join(UPCHUNK_DIR, uid + '.part'), os.path.join(UPCHUNK_DIR, uid + '.json')


def sweep_uploadcache(max_age=86400):
    """清理超过 max_age 秒未完成的分片上传（默认 24 小时）"""
    try:
        now = time.time()
        for n in os.listdir(UPCHUNK_DIR):
            p = os.path.join(UPCHUNK_DIR, n)
            try:
                if os.path.isfile(p) and now - os.path.getmtime(p) > max_age:
                    os.remove(p)
            except OSError:
                pass
    except OSError:
        pass


def sweep_thumbs(max_files=THUMB_MAX_FILES):
    """缩略图缓存超过上限时，按最久未使用淘汰到九成"""
    try:
        items = []
        for n in os.listdir(CACHE):
            p = os.path.join(CACHE, n)
            try:
                items.append((os.path.getmtime(p), p))
            except OSError:
                pass
        if len(items) <= max_files:
            return
        items.sort()
        drop = len(items) - int(max_files * 0.9)
        for _, p in items[:drop]:
            try:
                os.remove(p)
            except OSError:
                pass
        log('  -> 缩略图缓存清理 %d 个（上限 %d）' % (drop, max_files))
    except OSError:
        pass


def sweep_deleted(days=DEL_RETAIN_DAYS):
    """回收站中超过保留期的条目自动彻底删除"""
    try:
        now = time.time()
        n = 0
        for name in os.listdir(DELDIR):
            p = os.path.join(DELDIR, name)
            try:
                if now - os.path.getmtime(p) <= days * 86400:
                    continue
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    os.remove(p)
                n += 1
            except OSError:
                pass
        if n:
            log('  -> 回收站自动清理 %d 项（超过 %d 天）' % (n, days))
    except OSError:
        pass


def move_to_deleted(p):
    """把文件/文件夹移到回收文件夹，名字前加时间戳"""
    name = os.path.basename(p.rstrip('\\/')) or 'item'
    stamp = int(time.time() * 1000)
    dest = os.path.join(DELDIR, '%d__%s' % (stamp, name))
    while os.path.exists(dest):
        stamp += 1
        dest = os.path.join(DELDIR, '%d__%s' % (stamp, name))
    shutil.move(p, dest)
    return dest


# ---------------- 删除申请（访客提交，管理员同意后才删） ----------------
_delreq_lock = threading.Lock()


def delreq_load():
    with _delreq_lock:
        try:
            with open(DELREQ_FILE, encoding='utf-8-sig') as f:
                d = json.load(f)
            if isinstance(d, dict) and isinstance(d.get('items'), dict):
                return d
        except (OSError, ValueError):
            pass
        return {'items': {}}


def delreq_save(d):
    with _delreq_lock:
        try:
            with open(DELREQ_FILE, 'w', encoding='utf-8') as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
        except OSError:
            pass


def delreq_add(rec):
    """记录一条申请；同一路径已有待批准时返回 None（去重）"""
    d = delreq_load()
    for x in d['items'].values():
        if x.get('path') == rec['path'] and x.get('state') == 'pending':
            return None
    d['items'][rec['id']] = rec
    if len(d['items']) > 60:
        order = sorted(d['items'], key=lambda k: d['items'][k].get('time', 0))
        for k in order[:-60]:
            d['items'].pop(k, None)
    delreq_save(d)
    return rec['id']


def del_id_to_path(iid):
    iid = os.path.basename((iid or '').strip())
    if not iid:
        return None
    p = os.path.abspath(os.path.join(DELDIR, iid))
    if p.startswith(DELDIR + os.sep) and os.path.exists(p):
        return p
    return None


def orig_name(iid):
    return iid.split('__', 1)[1] if '__' in iid else iid


SETUP = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>手机互传 · 首次设置</title>
<style>body{font-family:system-ui,"Microsoft YaHei",sans-serif;background:#f3f5f9;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0;color:#1f2937}.box{background:#fff;padding:34px;border-radius:18px;box-shadow:0 12px 40px #1e293b18;width:min(420px,90vw)}h1{font-size:24px;margin:0 0 8px}p{color:#64748b;line-height:1.7;margin:0 0 20px}input{box-sizing:border-box;width:100%;padding:12px;border:1px solid #dbe2ea;border-radius:10px;margin:6px 0 14px;font-size:15px}button{width:100%;padding:12px;border:0;border-radius:10px;background:#3568f0;color:#fff;font-size:15px;cursor:pointer}.tip{min-height:22px;color:#dc2626;font-size:13px;margin-top:10px}</style></head>
<body><div class="box"><h1>首次使用，请设置管理员</h1><p>以后用这个管理员密码进入后台、创建账号并分配权限。请使用至少 8 位的强密码。</p>
<form id="f"><input id="pw" type="password" placeholder="管理员密码（至少 8 位）" autocomplete="new-password"><input id="pw2" type="password" placeholder="再输入一次管理员密码" autocomplete="new-password"><button type="submit">设置并进入</button><div id="tip" class="tip"></div></form></div>
<script>document.getElementById('f').onsubmit=async function(e){e.preventDefault();var a=document.getElementById('pw').value,b=document.getElementById('pw2').value,t=document.getElementById('tip');if(a.length<8){t.textContent='管理员密码至少 8 位';return}if(a!==b){t.textContent='两次输入的密码不一致';return}try{var r=await fetch('/api/setup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pass:a})});var d=await r.json();if(!d.ok){t.textContent=d.error||'设置失败';return}location.href='/'}catch(x){t.textContent='设置失败，请稍后重试'}};</script></body></html>"""

LOGIN = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>需要口令</title>
<style>
:root{--bg:#f3f5f9;--card:#fff;--line:#e4e8f0;--txt:#141922;--sub:#79839a;
--accent:#3568f0;--accentfill:#3568f0;--danger:#dd4747;--shadow:0 10px 30px -18px rgba(16,24,40,.35)}
@media (prefers-color-scheme:dark){
:root{--bg:#0e1116;--card:#161b22;--line:#2a323d;--txt:#e6ebf3;--sub:#93a0b4;
--accent:#7aa2ff;--accentfill:#3d6be0;--danger:#ff7373;--shadow:0 10px 30px -10px rgba(0,0,0,.6)}
}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
background:var(--bg);color:var(--txt);padding:24px 20px;
font:15px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:26px 22px 22px;
width:100%;max-width:400px;box-shadow:var(--shadow)}
.badge{width:44px;height:44px;border-radius:14px;background:var(--accentfill);color:#fff;
display:flex;align-items:center;justify-content:center;margin-bottom:16px}
.badge svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
h1{font-size:19px;font-weight:600;margin:0 0 6px;letter-spacing:.2px}
p{color:var(--sub);font-size:13px;line-height:1.6;margin:0 0 20px}
input{width:100%;padding:14px;font-size:16px;color:var(--txt);background:var(--bg);
border:1px solid var(--line);border-radius:12px;outline:none;transition:border-color .15s,box-shadow .15s}
input:focus{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 18%,transparent)}
button{margin-top:14px;width:100%;padding:14px;font-size:16px;font-weight:500;border:0;
border-radius:12px;background:var(--accentfill);color:#fff;transition:transform .12s}
button:active{transform:scale(.985)}
.tip{color:var(--danger);font-size:13px;margin-top:14px;line-height:1.6;
background:color-mix(in srgb,var(--danger) 10%,transparent);border-radius:10px;padding:10px 12px}
</style></head><body>
<div class="card">
  <div class="badge"><svg viewBox="0 0 24 24"><rect x="4" y="10" width="16" height="10" rx="2.5"/><path d="M8 10V7.5a4 4 0 0 1 8 0V10"/></svg></div>
  <h1>手机 ↔ 电脑 文件 {edition}</h1>
  <p>{hint}</p>
  <form method="post" action="/login">
    <input name="u" type="text" placeholder="账号（没分配账号请留空）" autocomplete="username" style="margin-bottom:10px">
    <input name="k" type="password" placeholder="口令码 / 账号密码" autofocus autocomplete="current-password">
    <button>进入</button>
  </form>
  {msg}
</div></body></html>
"""

# v7.1：桌面版和网页版各用一份配置，登录页必须指对文件，否则用户拿 A 的口令登 B。
if os.environ.get('PS_BASE_DIR'):
    LOGIN_HINT = ('管理员留空账号并输入管理员密码；访问账号选择自己的账号名并输入账号密码。<br>'
                  '账号由管理员在桌面版「账号」页创建并分配权限。')
    LOGIN_EDITION = '<span style="font-size:12px;font-weight:400;color:var(--sub)">桌面版</span>'
else:
    LOGIN_HINT = '管理员留空账号并输入管理员密码；访问账号填写自己的账号名和密码。<br>账号由管理员创建并分配权限。'
    LOGIN_EDITION = ''

# v6.19：浏览器指纹脚本。指纹与设备 Cookie 分开保存；Cookie 因换 IP / 换入口丢失时，
# 浏览器仍能重新算出同一个指纹，服务端据此认出已标记为「固定」的设备。
FP_JS = r"""<script>
(function(){
  function mix(s,a,b){
    for(var i=0;i<s.length;i++){a=Math.imul(a^s.charCodeAt(i),16777619)>>>0;b=((b<<5)+b+s.charCodeAt(i))>>>0}
    return ('00000000'+a.toString(16)).slice(-8)+('00000000'+b.toString(16)).slice(-8)
  }
  function fp(){
    var z='';try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
    var s=[navigator.userAgent||'',navigator.language||'',(navigator.languages||[]).join(','),
      screen.width+'x'+screen.height+'x'+screen.colorDepth,(window.devicePixelRatio||1)+'',
      z,(navigator.hardwareConcurrency||0)+'',(navigator.deviceMemory||0)+'',navigator.platform||''].join('|');
    return mix(s,2166136261>>>0,5381>>>0)
  }
  try{document.cookie='psfp='+fp()+'; Path=/; Max-Age=31536000; SameSite=Lax'}catch(e){}
})();
</script>"""

PENDING = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta http-equiv="refresh" content="6;url={{NEXT}}">
<title>{{TITLE}}</title>
<style>
:root{--bg:#f3f5f9;--card:#fff;--line:#e4e8f0;--txt:#141922;--sub:#79839a;
--shadow:0 10px 30px -18px rgba(16,24,40,.35)}
@media (prefers-color-scheme:dark){
:root{--bg:#0e1116;--card:#161b22;--line:#2a323d;--txt:#e6ebf3;--sub:#93a0b4;
--shadow:0 10px 30px -10px rgba(0,0,0,.6)}
}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
background:var(--bg);color:var(--txt);padding:24px 20px;
font:15px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:26px 22px 22px;
width:100%;max-width:400px;box-shadow:var(--shadow)}
.badge{width:44px;height:44px;border-radius:14px;color:#fff;display:flex;align-items:center;
justify-content:center;margin-bottom:16px}
.badge svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.9;
stroke-linecap:round;stroke-linejoin:round}
h1{font-size:19px;font-weight:600;margin:0 0 8px;letter-spacing:.2px}
p{color:var(--sub);font-size:13px;line-height:1.7;margin:0 0 18px}
.meta{display:flex;justify-content:space-between;gap:12px;font-size:13px;padding:9px 0;
border-top:1px solid var(--line)}
.meta span{color:var(--sub)}
.meta b{font-weight:500;color:var(--txt);text-align:right;word-break:break-all}
.btn{display:block;margin-top:16px;text-align:center;padding:13px;border-radius:12px;
background:var(--card);border:1px solid var(--line);color:var(--txt);text-decoration:none;font-size:15px}
.hint{margin-top:12px;font-size:12px;color:var(--sub);text-align:center}
.recover{margin-top:16px;padding-top:14px;border-top:1px solid var(--line)}
.rct{font-size:12px;color:var(--sub);margin-bottom:8px}
.rcr{display:flex;gap:8px}
.rcr input{flex:1;min-width:0;border:1px solid var(--line);border-radius:10px;
background:var(--card);color:var(--txt);padding:10px;font-size:14px}
.rcr button{border:1px solid var(--line);border-radius:10px;background:var(--card);
color:var(--txt);padding:0 16px;font-size:14px;cursor:pointer}
.rcm{min-height:16px;margin-top:6px;font-size:12px;color:var(--sub)}
</style>{{FPJS}}</head><body>
<div class="card">
  <div class="badge" style="background:{{COLOR}}">
    <svg viewBox="0 0 24 24"><path d="M12 3l7 3v6c0 4.2-2.9 7.6-7 9-4.1-1.4-7-4.8-7-9V6z"/><path d="M12 9v4"/><path d="M12 16.5v.01"/></svg>
  </div>
  <h1>{{TITLE}}</h1>
  <p>{{TIP}}</p>
  <div class="meta"><span>设备</span><b>{{NAME}}</b></div>
  <div class="meta"><span>来源地址</span><b>{{IP}}</b></div>
  <div class="recover">
    <div class="rct">这台设备以前固定过？输入 12 位设备码可以直接恢复授权</div>
    <div class="rcr"><input id="dcode" maxlength="12" placeholder="设备码" autocomplete="off"><button onclick="claimCode()">恢复</button></div>
    <div class="rcm" id="rcmsg"></div>
  </div>
  <a class="btn" href="{{NEXT}}">重新检查</a>
  <div class="hint">本页每 6 秒自动刷新，批准后会自动进入文件页。</div>
</div>
<script>
(function(){
  if(location.search.indexOf('fpchk=1')<0){location.replace(location.pathname+'?fpchk=1')}
})();
function claimCode(){
  var c=document.getElementById('dcode').value.trim().toLowerCase();
  var m=document.getElementById('rcmsg');
  if(!/^[0-9a-f]{12}$/.test(c)){m.textContent='设备码为 12 位字母数字';return}
  fetch('/api/dev_claim?code='+c+'&quiet=1',{method:'POST'})
    .then(function(r){return r.json()}).then(function(d){
      if(d&&d.ok){m.textContent='已识别，正在进入…';location.href='/'}
      else{m.textContent=(d&&d.error)||'恢复失败'}
    }).catch(function(){m.textContent='网络错误'});
}
</script></body></html>
"""

# ---------- PWA（添加到主屏幕）与品牌图标 ----------
# 图标用标准库现生成 PNG（蓝底 + 白色双向箭头），不依赖 Pillow/外部文件。
_icon_cache = {}


def _png_bytes(size):
    import struct as _st
    import zlib as _zl
    bg = (53, 104, 240)
    fg = (255, 255, 255)
    rows = []
    for y in range(size):
        row = bytearray()
        v = y / size
        for x in range(size):
            u = x / size
            # 上箭头（左半）与下箭头（右半）的粗略形状
            up = (0.30 < u < 0.46 and 0.30 < v < 0.72) or \
                 (0.20 < u < 0.56 and 0.18 < v < 0.34 and abs(u - 0.38) < (v - 0.14))
            down = (0.54 < u < 0.70 and 0.28 < v < 0.70) or \
                   (0.44 < u < 0.80 and 0.66 < v < 0.82 and abs(u - 0.62) < (0.86 - v))
            row += bytes(fg if (up or down) else bg)
        rows.append(b'\x00' + bytes(row))
    raw = b''.join(rows)

    def chunk(tag, data):
        c = _st.pack('>I', len(data)) + tag + data
        return c + _st.pack('>I', _zl.crc32(tag + data) & 0xffffffff)

    ihdr = _st.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', _zl.compress(raw, 6)) + chunk(b'IEND', b''))


def app_icon_png(size):
    if size not in _icon_cache:
        _icon_cache[size] = _png_bytes(size)
    return _icon_cache[size]


PWA_MANIFEST = json.dumps({
    'name': '手机互传', 'short_name': '手机互传',
    'description': '手机与电脑互传文件',
    'start_url': '/', 'scope': '/', 'display': 'standalone',
    'background_color': '#f3f5f9', 'theme_color': '#3568f0',
    'icons': [
        {'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png',
         'purpose': 'any maskable'},
        {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png',
         'purpose': 'any maskable'},
    ],
}, ensure_ascii=False)

# Service worker：只缓存应用壳（图标/manifest），绝不缓存 API 与文件下载，
# 页面本身走网络优先，断网时给出提示而不是旧数据。
PWA_SW = """
var CACHE='phoneshare-shell-v1';
var SHELL=['/manifest.webmanifest','/icon-192.png','/icon-512.png'];
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(SHELL)}));
  self.skipWaiting();
});
self.addEventListener('activate',function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.map(function(k){if(k!==CACHE)return caches.delete(k)}));
  }));
  self.clients.claim();
});
self.addEventListener('fetch',function(e){
  var u=new URL(e.request.url);
  if(e.request.method!=='GET')return;
  if(u.pathname.indexOf('/api/')===0||u.pathname==='/file'||u.pathname==='/zip'
     ||u.pathname.indexOf('/dl')===0||u.pathname.indexOf('/s/')===0
     ||u.pathname==='/thumb')return;  // API/下载永不缓存
  if(SHELL.indexOf(u.pathname)>=0){
    e.respondWith(caches.match(e.request).then(function(r){return r||fetch(e.request)}));
    return;
  }
  e.respondWith(fetch(e.request).catch(function(){
    return new Response('网络已断开，恢复后刷新即可',
      {headers:{'Content-Type':'text/plain; charset=utf-8'}});
  }));
});
"""

PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#3568f0">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="手机互传">
<title>手机互传 · 手机 &lt;-&gt; 电脑 文件</title>
<script>
(function(){try{var t=localStorage.getItem('ps-theme');
if(t==='dark'||t==='light')document.documentElement.dataset.theme=t;}catch(e){}
if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js').catch(function(){})}})();
</script>
{{FPJS}}
<style>
:root{
--bg:#f3f5f9;--card:#fff;--card2:#f6f8fb;--line:#e4e8f0;
--txt:#141922;--sub:#79839a;--accent:#3568f0;--accent2:#e9efff;--accentfill:#3568f0;
--danger:#dd4747;--danger2:#fdeeee;
--shadow:0 1px 2px rgba(16,24,40,.05),0 10px 24px -16px rgba(16,24,40,.2);
--r:14px;--navw:206px;
}
@media (prefers-color-scheme:dark){
:root{--bg:#0e1116;--card:#161b22;--card2:#1d232c;--line:#2a323d;
--txt:#e6ebf3;--sub:#93a0b4;--accent:#7aa2ff;--accent2:#1c2740;--accentfill:#3d6be0;
--danger:#ff7373;--danger2:#361f21;--shadow:0 1px 2px rgba(0,0,0,.5);}
}
:root[data-theme="dark"]{--bg:#0e1116;--card:#161b22;--card2:#1d232c;--line:#2a323d;
--txt:#e6ebf3;--sub:#93a0b4;--accent:#7aa2ff;--accent2:#1c2740;--accentfill:#3d6be0;
--danger:#ff7373;--danger2:#361f21;--shadow:0 1px 2px rgba(0,0,0,.5);color-scheme:dark}
:root[data-theme="light"]{--bg:#f3f5f9;--card:#fff;--card2:#f6f8fb;--line:#e4e8f0;
--txt:#141922;--sub:#79839a;--accent:#3568f0;--accent2:#e9efff;--accentfill:#3568f0;
--danger:#dd4747;--danger2:#fdeeee;color-scheme:light}
.upprog{height:5px;border-radius:3px;background:var(--card2);margin-top:5px;overflow:hidden}
.upprog i{display:block;height:100%;width:0;background:var(--accentfill);border-radius:3px;transition:width .25s}
.empty .ebtns{margin-top:14px;display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
.empty .ebtns button{border:1px solid var(--line);background:var(--card);color:var(--txt);
border-radius:10px;padding:9px 16px;font-size:13.5px;cursor:pointer}
.empty .ebtns button.pri{background:var(--accentfill);border-color:var(--accentfill);color:#fff}
.clipitem{border-top:1px solid var(--line);padding:10px 0;font-size:13.5px}
.clipitem .ct{white-space:pre-wrap;word-break:break-all}
.clipitem .cm{color:var(--sub);font-size:12px;margin-top:4px;display:flex;gap:8px;align-items:center}
.clipitem .cm button{border:1px solid var(--line);background:var(--card);color:var(--txt);
border-radius:8px;padding:4px 10px;font-size:12px;cursor:pointer}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:var(--bg);color:var(--txt);
font:15px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
padding-bottom:calc(80px + env(safe-area-inset-bottom))}
body.upopen{padding-bottom:calc(38vh + env(safe-area-inset-bottom))}
header{position:sticky;top:0;z-index:5;background:var(--card);border-bottom:1px solid var(--line);
padding:calc(10px + env(safe-area-inset-top)) 12px 10px;backdrop-filter:saturate(1.6) blur(14px)}
@supports (background:color-mix(in srgb,#fff 80%,transparent)){
header{background:color-mix(in srgb,var(--card) 86%,transparent)}
}
.crumb{display:flex;align-items:center;gap:6px;overflow-x:auto;font-size:13.5px;scrollbar-width:none}
.crumb::-webkit-scrollbar{display:none}
.crumb a{color:var(--sub);text-decoration:none;padding:5px 10px;border-radius:999px;background:var(--card2);white-space:nowrap}
.crumb a:last-child{color:var(--accent);background:var(--accent2);font-weight:500}
.crumb span{color:var(--sub);opacity:.6}
.bar{display:flex;gap:8px;margin-top:9px}
.bar button{flex:1;min-width:0;border:1px solid var(--line);background:var(--card);color:var(--txt);
border-radius:12px;padding:9px 4px;font-size:12.5px;line-height:1.2;
transition:transform .12s ease,background .15s ease}
.bar button:active{transform:scale(.97);background:var(--card2)}
.bar button:disabled{opacity:.4}
.bar button.pri{background:var(--accentfill);border-color:var(--accentfill);color:#fff;font-weight:500}
.bar button.sq{flex:0 0 60px}
.search{flex:1;display:flex;align-items:center;gap:7px;min-width:0;border:1px solid var(--line);
background:var(--card2);border-radius:12px;padding:0 10px}
.search svg{width:16px;height:16px;flex:none;fill:none;stroke:var(--sub);stroke-width:1.9;stroke-linecap:round}
.search input{flex:1;min-width:0;border:0;background:transparent;color:var(--txt);font-size:14px;padding:10px 0;outline:none}
.search input::-webkit-search-decoration,.search input::-webkit-search-cancel-button{-webkit-appearance:none}
.search:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 15%,transparent)}
.bar button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:12px;padding:14px 12px 2px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:8px;
position:relative;overflow:hidden;box-shadow:var(--shadow);
transition:transform .12s ease,border-color .15s ease,box-shadow .15s ease}
.tile:active{transform:scale(.985)}
.tile.selected{border-color:var(--accent);box-shadow:0 0 0 1.5px var(--accent),var(--shadow)}
.thumb{aspect-ratio:1/1;border-radius:10px;background:var(--card2);display:grid;place-items:center;
overflow:hidden;color:var(--sub)}
.thumb.dir{background:var(--accent2);color:var(--accent)}
.thumb.lock{background:var(--card2);color:var(--sub)}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.thumb .ic{font-size:28px;line-height:1}
.ext{font-size:14px;font-weight:600;letter-spacing:.6px;text-transform:uppercase}
.k-img{color:#0e9488}.k-vid{color:#7c5cff}.k-aud{color:#c2760a}
.k-zip{color:#dd4747}.k-doc{color:var(--accent)}.k-other{color:var(--sub)}
@media (prefers-color-scheme:dark){
.k-img{color:#2dd4bf}.k-vid{color:#a78bfa}.k-aud{color:#fbbf24}
.k-zip{color:#ff8080}.k-other{color:var(--sub)}
}
.tile .pick{position:absolute;left:12px;top:12px;width:20px;height:20px;z-index:2;accent-color:var(--accent)}
.tile .nm{margin-top:8px;font-size:12.5px;line-height:1.35;min-height:2.7em;word-break:break-all;
display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.tile .sz{color:var(--sub);font-size:11px;margin-top:3px}
.tile .more{position:absolute;right:10px;top:10px;width:24px;height:24px;border-radius:50%;
border:1px solid var(--line);background:var(--card);color:var(--sub);font-size:14px;
line-height:1;padding:0;z-index:2}
.tile .mini{width:calc(50% - 3px);margin:8px 1px 0;padding:8px 0;font-size:12px;
border:1px solid var(--line);background:var(--card);border-radius:9px;color:var(--txt)}
.tile .mini.danger{color:var(--danger);border-color:var(--danger);background:var(--danger2)}
.dim{display:flex;align-items:center;justify-content:space-between;gap:12px;
color:var(--sub);font-size:12.5px;padding:10px 14px 18px}
#sortbtn{border:0;background:transparent;color:var(--accent);font-size:12.5px;padding:4px 2px;white-space:nowrap}
mark{background:color-mix(in srgb,var(--accent) 24%,transparent);color:inherit;border-radius:4px;padding:0 1px}
#viewer{position:fixed;inset:0;z-index:30;background:rgba(8,11,18,.94);display:none;
grid-template-rows:auto 1fr;padding:calc(10px + env(safe-area-inset-top)) 14px calc(14px + env(safe-area-inset-bottom))}
#viewer.on{display:grid}
#viewer .vbar{display:grid;grid-template-columns:1fr auto;align-items:center;gap:10px;color:#fff;padding:4px 0 12px}
#viewer .vbar b{min-width:0;font-weight:500;font-size:14px;overflow:hidden;
text-overflow:ellipsis;white-space:nowrap}
#viewer .vbar button{border:1px solid rgba(255,255,255,.28);background:transparent;color:#fff;
border-radius:999px;padding:6px 14px;font-size:13px;flex:none}
#viewer .vnav{display:flex;align-items:center;gap:6px;flex:none}
#viewer .vnav button{padding:6px 12px}
#viewer .vnav button:disabled{opacity:.35}
#viewer .vnav span{font-size:12px;color:rgba(255,255,255,.7);min-width:44px;text-align:center}
#viewer .vbody{min-height:0;display:flex;align-items:center;justify-content:center;overflow:auto}
#viewer img,#viewer video{max-width:100%;max-height:100%;border-radius:10px;background:#000}
#viewer audio{width:100%;max-width:360px}
#viewer pre{color:#e9eef7;background:#12161f;border:1px solid #273040;border-radius:12px;
padding:14px;font-size:12.5px;line-height:1.65;max-width:100%;max-height:100%;overflow:auto;
white-space:pre-wrap;word-break:break-word;margin:0}
#viewer iframe{width:100%;height:100%;border:0;border-radius:10px;background:#fff}
.empty{border:1px dashed var(--line);border-radius:var(--r);padding:34px 18px;margin:10px 12px;
text-align:center;color:var(--sub);font-size:13px;line-height:1.9}
#mask{position:fixed;inset:0;background:rgba(10,14,22,.4);display:none;z-index:9}
#sheet{position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));
background:var(--card);border-radius:18px;padding:6px;display:none;z-index:10;
box-shadow:0 -10px 40px rgba(10,14,22,.25)}
#sheet button,#sheet a{display:block;width:100%;padding:14px 12px;border:0;background:transparent;
color:var(--txt);font-size:16px;border-bottom:1px solid var(--line);border-radius:12px;text-decoration:none;text-align:left;box-sizing:border-box}
#sheet button:last-child,#sheet a:last-child{border-bottom:0}
#sheet button.danger,#sheet a.danger{color:var(--danger)}
#toast{position:fixed;left:50%;transform:translateX(-50%);bottom:96px;
background:rgba(22,26,36,.94);color:#fff;padding:11px 18px;border-radius:14px;
font-size:13.5px;line-height:1.5;display:none;z-index:20;max-width:86vw;text-align:center;
box-shadow:0 8px 30px rgba(0,0,0,.28)}
/* v6.16 右键菜单 */
#ctxmenu{position:fixed;z-index:40;display:none;background:var(--card);border:1px solid var(--line);
border-radius:12px;box-shadow:0 10px 34px rgba(0,0,0,.22);padding:5px;min-width:132px}
#ctxmenu button{display:block;width:100%;text-align:left;border:0;background:transparent;color:var(--txt);
padding:10px 12px;font-size:13.5px;border-radius:8px;cursor:pointer}
#ctxmenu button:hover{background:var(--accentfill);color:#fff}
/* v6.14 右下角实时通知 */
#notify{position:fixed;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:18;
display:flex;flex-direction:column;gap:8px;width:min(340px,calc(100vw - 20px));
max-height:72vh;overflow:hidden;pointer-events:none}
body.upopen #notify{bottom:calc(38vh + 14px + env(safe-area-inset-bottom))}
.note{pointer-events:auto;position:relative;background:var(--card);border:1px solid var(--line);
border-left:4px solid var(--accent);border-radius:12px;padding:10px 32px 9px 12px;cursor:pointer;
box-shadow:0 8px 26px -8px rgba(10,14,22,.4);animation:notein .22s ease;
transition:opacity .25s ease,transform .25s ease}
.note.lv-ok,.note.lv-msg{border-left-color:#18a57a}
.note.lv-warn{border-left-color:#d98a0b}
.note.lv-danger{border-left-color:var(--danger)}
.note .nt{display:block;font-size:13.5px;font-weight:600;color:var(--txt);line-height:1.4}
.note .nb{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;
font-size:12.5px;color:var(--txt);opacity:.86;line-height:1.5;margin-top:2px;word-break:break-word}
.note .nm{display:block;font-size:11px;color:var(--sub);margin-top:4px}
.note .nx{position:absolute;right:5px;top:3px;border:0;background:transparent;color:var(--sub);
font-size:16px;padding:4px 7px;line-height:1}
.note.out{opacity:0;transform:translateX(14px)}
@keyframes notein{from{opacity:0;transform:translateY(10px) scale(.98)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.note{animation:none}}
/* v6.14 消息页 / v7.4：拆成「通知」和「群聊」两页 */
#msgpage,#chatpage{display:none;padding:12px}
#msgpage.on,#chatpage.on{display:block}
.mrow{display:flex;flex-direction:column;max-width:90%;margin:10px 0}
.mrow.me{margin-left:auto;align-items:flex-end}
.mrow .who{font-size:11.5px;color:var(--sub);margin-bottom:3px}
.mrow .bub{background:var(--card2);border:1px solid var(--line);border-radius:14px;padding:8px 12px;
font-size:14px;line-height:1.55;color:var(--txt);white-space:pre-wrap;word-break:break-word}
.mrow.me .bub{background:var(--accent2);border-color:transparent}
.mrow .bts{display:flex;gap:14px;margin-top:3px;font-size:11px;color:var(--sub)}
.mrow .bts button{border:0;background:transparent;color:var(--accent);font-size:11.5px;padding:0}
.mfile{margin-top:6px;max-width:260px}
.mfile img{display:block;width:100%;max-height:200px;object-fit:cover;border-radius:10px;cursor:zoom-in}
.mfile video{display:block;width:100%;max-height:240px;border-radius:10px;background:#000}
.mfile a{display:inline-block;margin-top:5px;font-size:12px;color:var(--accent);word-break:break-all}
#msg-to{width:100%;margin:0 0 8px;border:1px solid var(--line);background:var(--card2);color:var(--txt);
border-radius:10px;padding:9px 10px;font-size:13px}
.msgorder{display:flex;align-items:center;gap:8px;margin:2px 0 8px;font-size:12.5px;color:var(--sub)}
.msgorder select{border:1px solid var(--line);background:var(--card2);color:var(--txt);
border-radius:9px;padding:6px 9px;font-size:12.5px}
.msgtools{display:flex;gap:8px;flex-wrap:wrap;margin-top:4px}
.msgtools button,.msgpick{border:1px solid var(--line);background:var(--card);border-radius:999px;
padding:7px 13px;font-size:12.5px;color:var(--txt)}
.msgpick{display:inline-block;border-color:var(--accentfill);background:var(--accentfill);color:#fff;font-weight:500}
.msgview{margin-top:4px;max-height:52vh;overflow:auto}
.msgtabs{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 10px;padding-bottom:8px;border-bottom:1px solid var(--line)}
.msgtabs button{border:1px solid var(--line);background:var(--card2);border-radius:999px;
padding:6px 12px;font-size:12.5px;color:var(--sub);white-space:nowrap}
.msgtabs button.on{background:var(--accentfill);border-color:var(--accentfill);color:#fff;font-weight:500}
.msgtabs button .rn{margin-left:4px;opacity:.7;font-size:11px}
.msgcompose{border:1px solid var(--line);border-radius:12px;padding:10px;background:var(--card2);margin-bottom:10px}
.msgdelbar{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}
.msgdelbar button{border:1px solid var(--line);background:var(--card2);border-radius:9px;padding:7px 11px;font-size:12.5px;color:var(--txt)}
.msgdelbar button.danger{color:var(--danger);border-color:var(--danger)}
.mrow .pickbox{flex:none;accent-color:var(--accent);width:16px;height:16px;margin-top:3px}
.mrow .bts button.danger{color:var(--danger)}
.gcard{border:1px solid var(--line);border-radius:12px;padding:10px;margin:8px 0;background:var(--card2)}
.gcard .gt{display:flex;align-items:center;justify-content:space-between;gap:8px;font-weight:500;margin-bottom:6px}
.gcard .gt button{border:1px solid var(--line);background:var(--card);color:var(--txt);border-radius:8px;padding:4px 9px;font-size:12px}
.gcard .gt button.danger{color:var(--danger);border-color:var(--danger)}
.gcard .gm{font-size:12px;color:var(--sub);line-height:1.7;word-break:break-all}
.gcard .gm span{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:1px 8px;margin:2px 4px 2px 0;background:var(--card)}
.gcard .gm button{border:0;background:transparent;color:var(--danger);font-size:11px;padding:0 2px}
.gcard select{width:100%;border:1px solid var(--line);background:var(--card);color:var(--txt);border-radius:9px;padding:7px 8px;font-size:12.5px;margin-top:6px}
.nrow{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--line);font-size:12.5px;line-height:1.5}
.nrow:last-child{border-bottom:0}
.nrow .dot{flex:none;width:9px;height:9px;border-radius:50%;background:var(--accent);margin-top:6px}
.nrow.lv-ok .dot,.nrow.lv-msg .dot{background:#18a57a}
.nrow.lv-warn .dot{background:#d98a0b}
.nrow.lv-danger .dot{background:var(--danger)}
.nrow .nt{color:var(--txt);font-weight:500}
.nrow .nb{color:var(--sub);word-break:break-word}
.nrow time{color:var(--sub);font-size:11px;white-space:nowrap;margin-left:auto}
#up{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);
padding:10px 14px calc(10px + env(safe-area-inset-bottom));display:none;z-index:15;
border-radius:16px 16px 0 0;box-shadow:0 -10px 34px rgba(10,14,22,.16)}
#up .uphead{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--sub);margin-bottom:8px}
#up .uphead b{color:var(--txt);font-weight:500;flex:1;min-width:0;overflow:hidden;
text-overflow:ellipsis;white-space:nowrap}
#up .uphead button{border:1px solid var(--line);background:var(--card);color:var(--sub);
border-radius:999px;padding:5px 11px;font-size:12px;flex:none}
#up .p{height:6px;background:var(--card2);border-radius:999px;overflow:hidden}
#up .p i{display:block;height:100%;width:0;background:var(--accent);border-radius:999px;transition:width .18s ease}
#up .uplist{display:none;margin-top:8px;max-height:min(20vh,180px);overflow:auto}
#up .uplist.on{display:block}
#up.expanded .uplist{max-height:min(46vh,460px)}
.upitem{display:flex;align-items:center;gap:10px;padding:7px 0;border-top:1px solid var(--line)}
.upitem:first-child{border-top:0}
.upitem .t{flex:1;min-width:0}
.upitem .upname{font-size:12.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.upitem .upstate{font-size:11.5px;color:var(--sub);margin-top:2px}
.upitem.done .upstate{color:var(--accent)}
.upitem.fail .upname{color:var(--danger)}
.upitem.fail .upstate{color:var(--danger)}
.upitem .upx{border:0;background:transparent;color:var(--sub);font-size:15px;padding:2px 6px;flex:none}
.wide{grid-column:1/-1}
.wide button{width:100%;padding:12px;border-radius:12px;border:1px dashed var(--line);
background:var(--card);color:var(--sub);font-size:13.5px}
.wide button:active{background:var(--card2)}
.top{display:flex;align-items:center;gap:8px}
body.ondev header .bar{display:none}
.dtitle2{font-size:15px;font-weight:500;color:var(--txt)}
.top .menu{flex:none;border:0;background:transparent;font-size:19px;line-height:1;
color:var(--txt);padding:2px 2px 2px 0}
#dimm{position:fixed;inset:0;background:rgba(10,14,22,.42);display:none;z-index:30}
#dimm.on{display:block}
#drawer{position:fixed;top:0;left:0;bottom:0;width:var(--navw);background:var(--card);z-index:31;
transform:translateX(-102%);transition:transform .18s ease;display:flex;flex-direction:column;
border-right:1px solid var(--line);padding-top:env(safe-area-inset-top)}
#drawer.on{transform:translateX(0)}
#drawer .dtitle{padding:18px 16px 8px;font-size:15px;font-weight:500;color:var(--txt)}
#drawer .nav{display:flex;align-items:center;padding:13px 16px;border:0;background:transparent;
text-align:left;font-size:14px;color:var(--txt);border-left:3px solid transparent;cursor:pointer}
#drawer .nav.minor{font-size:13px;color:var(--sub)}
#drawer .nav.on{background:var(--accent2);border-left-color:var(--accent);color:var(--accent);font-weight:500}
#drawer .dfoot{margin-top:auto;padding:14px 16px calc(14px + env(safe-area-inset-bottom));
font-size:12px;color:var(--sub);border-top:1px solid var(--line)}
#devpage,#sharepage,#aboutpage,#secpage{display:none;padding:12px}
#devpage.on,#sharepage.on,#aboutpage.on,#secpage.on{display:block}
.homeusage{background:var(--card);border:1px solid var(--line);border-radius:14px;
margin:12px 12px 0;padding:11px 14px;font-size:12.5px;color:var(--sub)}
.homeusage .utop{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.homeusage .utop b{color:var(--txt);font-weight:600}
.homeusage .ubar{flex:1;min-width:70px;height:7px;border-radius:999px;background:var(--line);overflow:hidden}
.homeusage .ubar i{display:block;height:100%;background:var(--accent);border-radius:999px}
.homeusage .utoggle{border:0;background:transparent;color:var(--accent);font-size:12.5px;padding:2px 4px}
.homeusage .udetail{border-top:1px dashed var(--line);margin-top:9px;padding-top:7px}
.homeusage .uitem{display:flex;align-items:center;gap:8px;margin:6px 0}
.homeusage .uitem .un{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.homeusage .uitem .ub{flex:2;min-width:60px;height:7px;border-radius:999px;background:var(--line);overflow:hidden}
.homeusage .uitem .ub i{display:block;height:100%;background:var(--accent);border-radius:999px}
.homeusage .uitem .us{width:68px;text-align:right;flex:none}
.sharecard{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:15px 16px;margin-bottom:12px}
.sharecard h3{margin:0 0 4px;font-size:14px;font-weight:600;color:var(--txt)}
.sharecard .sub{font-size:12px;color:var(--sub);line-height:1.7;margin-bottom:12px}
.sharecard .urlbox{display:flex;gap:8px;align-items:stretch}
.sharecard .urlbox input{flex:1;min-width:0;border:1px solid var(--line);background:var(--card2);
color:var(--txt);border-radius:10px;padding:11px 12px;font-size:12.5px;font-family:monospace}
.sharecard .urlbox button{border:0;border-radius:10px;background:var(--accentfill);color:#fff;
padding:0 15px;font-size:13px;font-weight:500;flex:none}
.sharecard .note{font-size:12px;color:var(--sub);line-height:1.8;margin-top:12px;
border-top:1px dashed var(--line);padding-top:11px}
.sharecard .note b{color:var(--txt);font-weight:600}
.sharecard .warn{color:var(--danger)}
.setrow{display:flex;gap:8px;align-items:stretch;margin-bottom:8px}
.setrow input{flex:1;min-width:0;border:1px solid var(--line);background:var(--card2);
color:var(--txt);border-radius:10px;padding:11px 12px;font-size:14px;outline:none}
.setrow input:focus{border-color:var(--accent)}
.setrow button{border:0;border-radius:10px;background:var(--accentfill);color:#fff;
padding:0 15px;font-size:13px;font-weight:500;flex:none}
.setrow button.tool{background:var(--card2);color:var(--txt);border:1px solid var(--line);
padding:0 11px;font-weight:400;font-size:12.5px}
.setrow button.tool:active{background:var(--line)}
#strictrow{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:12px 14px;margin-bottom:10px;display:flex;align-items:center;justify-content:space-between;gap:10px;
font-size:13px;color:var(--txt)}
#strictrow button{border:1px solid var(--line);background:var(--card2);border-radius:999px;
padding:6px 12px;font-size:12.5px;color:var(--accent);flex:none}
.devcard{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:12px 14px;margin-bottom:10px}
.devcard .dn{display:flex;align-items:center;justify-content:space-between;gap:8px}
.devcard .dn b{font-size:14px;font-weight:500;color:var(--txt);word-break:break-all}
.devcard .badge{font-size:11px;padding:2px 8px;border-radius:999px;background:var(--card2);
color:var(--sub);flex:none}
.devcard .badge.ok{background:var(--accent2);color:var(--accent)}
.devcard .badge.no{background:var(--card2);color:var(--danger)}
.devcard .lines{margin-top:8px;font-size:12.5px;color:var(--sub);line-height:1.75;word-break:break-all}
.devcard .lines i{color:var(--txt);font-style:normal}
.devcard .acts{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
.devcard .acts button{border:1px solid var(--line);background:var(--card2);border-radius:8px;
padding:7px 12px;font-size:12.5px;color:var(--txt)}
.devcard .acts button.danger{color:var(--danger);border-color:var(--danger)}
.devcard .acts button.pri{background:var(--accentfill);border-color:var(--accentfill);color:#fff}
.dsec{font-size:12.5px;color:var(--sub);padding:6px 2px 8px}
.dempty{font-size:12.5px;color:var(--sub);padding:14px;text-align:center;
background:var(--card);border:1px solid var(--line);border-radius:12px}
#devmodal{position:fixed;inset:0;z-index:40;background:rgba(10,14,22,.45);display:none;
align-items:center;justify-content:center;padding:16px}
#devmodal.on{display:flex}
.dbox{background:var(--card);border-radius:18px;width:100%;max-width:460px;max-height:82vh;
display:flex;flex-direction:column;overflow:hidden;box-shadow:0 20px 50px rgba(10,14,22,.3)}
.dhead{display:flex;align-items:center;gap:10px;padding:14px 16px;border-bottom:1px solid var(--line)}
.dhead b{flex:1;font-size:15px;font-weight:500;color:var(--txt)}
.dhead button{border:0;background:transparent;color:var(--sub);font-size:13px}
.dbody{overflow:auto;padding:4px 16px 16px}
.drow.strict{display:flex;align-items:center;justify-content:space-between;gap:12px;
padding:13px 0;font-size:13px;color:var(--txt);border-bottom:1px solid var(--line)}
.drow.strict button{border:1px solid var(--line);background:var(--card2);border-radius:999px;
padding:6px 12px;font-size:12.5px;color:var(--accent)}
.dsec{font-size:12px;color:var(--sub);margin:14px 0 6px}
.dempty{font-size:12.5px;color:var(--sub);padding:8px 0}
.ditem{padding:10px 0;border-bottom:1px solid var(--line)}
.dname{font-size:13.5px;color:var(--txt)}
.dmeta{font-size:11.5px;color:var(--sub);margin-top:3px}
.dact{display:flex;gap:8px;margin-top:8px}
.dact button{flex:1;border:1px solid var(--line);background:var(--card);border-radius:9px;
padding:7px 0;font-size:12.5px;color:var(--txt)}
.dact button.danger{color:var(--danger);border-color:var(--danger)}
.ro{margin-left:6px;padding:3px 8px;border-radius:999px;background:var(--accent2);
color:var(--accent);font-size:11px;font-weight:500}
@media (min-width:560px){
.grid{grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:14px}
body{max-width:920px;margin:0 auto}
}
/* v6.21 固定侧边栏：宽屏默认常驻，内容区自动让位；窄屏仍是抽屉 */
#drawer .dtitle{display:flex;align-items:center;justify-content:space-between;gap:6px}
#drawer .dtitle #navmode{border:0;background:var(--card2);color:var(--sub);border-radius:999px;
padding:4px 9px;font-size:11.5px;cursor:pointer;flex:none;white-space:nowrap}
#drawer .dtitle #navmode:active{background:var(--accent2);color:var(--accent)}
@media (min-width:960px){
  body.fixednav{max-width:none;margin:0;padding-left:var(--navw)}
  body.fixednav #drawer{transform:translateX(0);box-shadow:2px 0 16px -10px rgba(16,24,40,.3)}
  body.fixednav #dimm{display:none!important}
  body.fixednav .top .menu{display:none}
  body.fixednav .grid{grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:14px}
}
@media (max-width:959px){
  #drawer .dtitle #navmode{display:none}
}
</style></head><body>
<header>
  <div class="top">
    <button class="menu" onclick="openDrawer()" aria-label="打开菜单">☰</button>
    <div class="crumb" id="crumb"></div>
  </div>
  <div class="bar">
    <button class="pri" onclick="pickMenu()" id="btn-upload">＋ 上传</button>
    <button onclick="mkdir()" id="btn-mkdir">新建文件夹</button>
    <button onclick="showTrash()" id="btn-trash">回收站</button>
    <button onclick="load(cur)">刷新</button>
  </div>
  <div class="bar">
    <div class="search">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16.2 16.2 20 20"/></svg>
      <input id="kw" type="search" placeholder="搜索文件名或内容" onkeydown="if(event.key==='Enter')doSearch()">
    </div>
    <label style="display:inline-flex;align-items:center;gap:5px;white-space:nowrap;font-size:13px;cursor:pointer"><input id="kw-scope" type="checkbox"> 搜内容</label>
    <button class="sq" onclick="doSearch()">搜索</button>
  </div>
  <div class="bar" id="selectbar">
    <button onclick="toggleSelectAll()" id="select-all" disabled>全选</button>
    <button onclick="downloadDirect()" id="download-direct" disabled>直接下载</button>
    <button onclick="downloadSelected()" id="download-selected" disabled>打包下载（0）</button>
  </div>
</header>
<div id="dimm" onclick="closeDrawer()"></div>
<aside id="drawer">
  <div class="dtitle"><span>手机互传</span><button id="navmode" onclick="toggleNavMode()" aria-label="切换侧边栏固定方式">自动隐藏</button></div>
  <button class="nav minor" id="navadm" onclick="goSecurity()">后台设置</button>
  <button class="nav minor" id="navsmb" onclick="showSMB()">SMB 共享</button>
  <button class="nav on" id="navfiles" onclick="goFiles()">文件</button>
  <button class="nav" id="navshare" onclick="goShare()">分享</button>
  <button class="nav" id="navmsg" onclick="goNotice()">通知</button>
  <button class="nav" id="navchat" onclick="goChat()">群聊</button>
  <button class="nav" id="navdev" onclick="goDevices()">设备</button>
  <button class="nav" id="navclip" onclick="goTools('clip')">剪贴板同步</button>
  <button class="nav" id="navhist" onclick="goTools('hist')">传输记录</button>
  <button class="nav" id="navtheme" onclick="cycleTheme()">外观：跟随系统</button>
  <button class="nav minor" id="navabout" onclick="goAbout()">版本更新</button>
  <div class="dfoot" id="drawerfoot"></div>
</aside>
<section id="devpage">
  <div id="devlist"></div>
  <div id="banbox">
    <div class="sharecard">
      <h3>封禁 IP</h3>
      <div class="sub">输错口令被临时封禁的 IP。可手动解封，或把某个 IP 拉黑。</div>
      <div id="banlist"></div>
      <div class="setrow"><input id="ban-ip" type="text" placeholder="输入 IP 地址封禁" inputmode="text" autocomplete="off"><button onclick="banAdd()">封禁</button></div>
    </div>
  </div>
</section>
<section id="secpage">
  <div class="sharecard">
    <h3>私人空间（保险箱）</h3>
    <div class="sub">管理员专用目录，进入需再输一次口令码；离开或 5 分钟没操作自动上锁。</div>
    <div class="setrow"><button onclick="openAdminArea()">进入私人空间</button></div>
  </div>
  <div id="strictrow"></div>
  <div id="setbox">
    <div class="sharecard">
      <h3>口令码（管理员）</h3>
      <div class="sub">登录、保险箱、管理员配置、设备管理全用它，一个通吃。改完旧登录态立即失效。</div>
      <div class="setrow"><input id="set-token" type="password" placeholder="新管理员口令码（建议 12 位以上）" autocomplete="new-password"><button class="tool" onclick="genPwd('set-token')" title="生成强随机口令">生成</button><button class="tool" onclick="copyPwd('set-token')" title="复制口令">复制</button><button onclick="saveSet('口令码')">保存</button></div>
      <div class="setrow"><input id="set-confirm-token" type="password" placeholder="确认：输入当前管理员口令码" autocomplete="current-password"></div>
    </div>
    <div class="sharecard">
      <h3>封禁策略</h3>
      <div class="sub">连续输错几次、封禁多少秒。当前：<span id="set-ban-cur">—</span></div>
      <div class="setrow"><input id="set-ban" type="text" placeholder="次数 秒数，例如 5 1000" inputmode="numeric"><button onclick="saveSet('封禁')">保存</button></div>
    </div>
    <div class="sharecard">
      <h3>注意</h3>
      <div class="note" style="border-top:0;padding-top:0">
        · 修改管理员口令需要<b>再输一遍当前口令码</b>，防止手机被捡走就被改密夺权。<br>
        · 改完立即生效，旧登录态会失效。<br>
        · 给他人使用时，请在「设备与设置」页创建访问账号并分配权限，不要外发管理员口令。
      </div>
    </div>
  </div>
</section>
<section id="msgpage">
  <div class="sharecard" id="delreqcard">
    <h3>删除申请</h3>
    <div class="sub">访客申请删除文件时在这里处理。同意后文件移入回收站，仍可恢复。</div>
    <div id="delreqbox"></div>
  </div>
  <div class="sharecard" id="notecard">
    <h3>系统通知</h3>
    <div class="sub">上传、授权、审批、封禁、删除申请这些系统动态的最近记录（服务重启后清空）。只显示与你有关的通知。</div>
    <div id="note-list"></div>
  </div>
</section>
<section id="chatpage">
  <!--GRPCARD_START-->
  <div id="grpcard">
    <div class="sharecard">
      <h3>访客分组</h3>
      <div class="sub">把已固定并备注过的设备拉进组，每组最多 50 人。管理员可在这里给群组改名；群内图片视频存到「共享文件/群聊」。</div>
      <div class="setrow"><input id="grp-name" type="text" maxlength="24" placeholder="新组名，例如：家人"><button onclick="grpAdd()">新建组</button></div>
      <div id="grp-manage-list"></div>
    </div>
  </div>
  <!--GRPCARD_END-->
  <div class="sharecard" id="msgcenter">
    <h3>群聊</h3>
    <div class="sub" id="msg-sub">直接发给管理员，电脑或手机上的管理员页面会立刻弹出。</div>
    <!-- v6.22：群名做成顶部标签，点标签切换；发消息与消息合并 -->
    <div id="msgtabs" class="msgtabs"></div>
    <div class="msgcompose">
      <select id="msg-to" aria-label="发给谁" onchange="msgTargetChanged()"></select>
      <div class="setrow"><input id="msg-in" type="text" maxlength="1000" placeholder="输入文字，回车或点发送" autocomplete="off" onkeydown="if(event.key==='Enter')msgSend()"><button onclick="msgSend()">发送</button></div>
      <div class="msgtools">
        <button class="msgpick" onclick="msgPickFile()">发文件</button>
        <button class="msgpick" onclick="msgPickMedia()">发图片/视频</button>
        <input type="file" id="msgmedia" accept="image/*,video/*" multiple style="display:none" onchange="msgMediaChanged(this.files)">
        <button id="msg-snd" onclick="toggleSound()">提示音：开</button>
        <button id="msg-sysnb" onclick="sysNbAsk()" style="display:none">开启系统通知</button>
      </div>
    </div>
    <div class="msgorder"><label for="msg-order">排序</label><select id="msg-order" onchange="msgOrderChange()">
      <option value="asc">正序（旧 → 新）</option><option value="desc">倒序（新 → 旧）</option>
    </select></div>
    <!-- 保留三个渲染容器，按当前标签显示其一 -->
    <div id="msg-list" class="msgview"></div>
    <div id="priv-list" class="msgview" style="display:none"></div>
    <div id="grp-list" class="msgview" style="display:none"></div>
    <!-- v6.22 管理员清理工具 -->
    <div id="msgdelbar" class="msgdelbar" style="display:none">
      <button onclick="msgSelAll()">全选本页</button>
      <button class="danger" onclick="msgDelSelected()">删除选中</button>
      <button class="danger" onclick="msgClearScope()">清空当前分组</button>
      <button class="danger" onclick="msgClearAll()">清空全部消息</button>
    </div>
    <div class="sub" style="margin-top:8px">消息只保留最近 100 条、30 天内的文字；删除图片视频消息时，文件会进回收站（可恢复）。</div>
  </div>
</section>
<section id="sharepage">
  <div class="sharecard">
    <h3>把网址发给别人</h3>
    <div class="sub">下面复制的是<b>纯网址</b>,不含任何口令。对方打开后需输入口令,口令请单独告诉对方。</div>
    <div class="urlbox"><input id="share-lan" readonly><button onclick="copyShare('lan')">复制</button></div>
    <div class="note">同一 Wi-Fi / 局域网用这个。</div>
    <div style="display:flex;align-items:center;gap:14px;margin-top:12px">
      <img id="share-qr" alt="局域网二维码" width="132" height="132" style="border-radius:10px;background:#fff;padding:6px;flex:none;display:none">
      <div class="note" id="share-qrnote" style="border:0;padding:0">手机连同一个 Wi-Fi，扫码直达（不含口令，打开后自己输）。</div>
    </div>
  </div>
  <div class="sharecard">
    <h3>公网网址</h3>
    <div class="sub">对方在外面(流量、别的网络)用这个。地址每次重启隧道会变,发之前点「刷新」确认。</div>
    <div class="urlbox"><input id="share-pub" readonly><button onclick="copyShare('pub')">复制</button></div>
    <div class="note" id="share-pubnote"></div>
    <div style="margin-top:10px"><button class="pri" onclick="loadShareInfo()">刷新地址</button></div>
  </div>
  <div class="sharecard">
    <h3>发之前看一眼</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 给外人一律用<b>访客口令</b>,不要把管理员口令码发出去。<br>
      · 口令<b>不要写在网址里</b>,单独发文字;这页复制的网址已经去掉了口令。<br>
      · 对方首次访问会显示「等待管理员授权」,到「设备」页点允许即可。<br>
      · 用完在「设备」页移除对方设备,就能收回访问权。
    </div>
  </div>
</section>
<section id="toolpage">
  <div class="sharecard" id="clipcard">
    <h3>剪贴板同步</h3>
    <div class="sub">在一台设备粘贴文字，另一台打开这里就能复制。最多保留最近 20 条，单条最多 20000 字。</div>
    <div class="setrow"><input id="clip-in" type="text" placeholder="输入或粘贴要同步的文字" autocomplete="off" onkeydown="if(event.key==='Enter')clipSend()"><button onclick="clipSend()">发送到剪贴板</button></div>
    <div class="setrow"><button onclick="clipPasteSend()">读取本机剪贴板并发送</button><button onclick="loadClip()">刷新</button></div>
    <div id="clip-list"></div>
  </div>
  <div class="sharecard" id="histcard">
    <h3>传输记录</h3>
    <div class="sub">最近的上传与下载（账号、文件、大小、时间），仅管理员可见。</div>
    <div class="setrow"><button onclick="loadHist()">刷新记录</button></div>
    <div id="hist-list"></div>
  </div>
</section>
<section id="aboutpage">
  <div class="sharecard">
    <h3>版本更新说明</h3>
    <div class="sub">当前版本：v8.0</div>
  </div>
  <div class="sharecard">
    <h3>v8.0 · 桌面端托盘提醒</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 桌面版收到<b>新设备、新通知、删除申请、上传和新消息</b>时，会在 Windows 右下角弹出系统托盘气泡，不必一直盯着窗口。<br>
      · 群聊消息仍只在群聊页显示，<b>不弹托盘</b>；桌面端刚启动时不补弹历史消息。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.9.1 · 访客群聊发送目标修复</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 修复<b>访客在群聊标签里却只能发给管理员</b>：切换群标签会同步「发给谁」，选择群聊目标也会切到对应群记录。<br>
      · 修复<b>群消息串到通知页</b>：群聊文字与媒体只显示在对应群标签，通知页只保留系统通知与删除申请。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.9 · 统一电脑端与手机端数据</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 修复<b>电脑端看不到手机群聊消息</b>：桌面版检测到本机 8080 服务后直接复用，不再另起 8082/8083 服务，消息、设备、群组只保存一份。<br>
      · 修复<b>桌面版多开</b>：已有服务时只打开一个窗口，托盘和快捷方式不会重复拉起后台服务。<br>
      · 修复<b>手机点下载不动</b>：下载链接改为单段地址，避免手机浏览器把参数里的问号、斜杠再次编码。<br>
      · 访客页面<b>不再显示分组管理与「新建组」</b>：访客只看到自己所在群组的聊天记录。<br>
      · 合并分裂的<b>群聊记录、分组与设备数据</b>：电脑端和手机端读取同一份。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.8 · 手机下载管理器探测修复</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 修复<b>手机上点下载没反应 / 显示「未知、0 B、已暂停」</b>：手机系统下载管理器下载前会先发 HEAD 请求探测文件，旧版未实现 HEAD、返回 501，导致下载器直接判定失败。现在 HEAD 与 GET 返回一致的状态、大小和文件名，探测通过后即可正常下载。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.7 · 公网下载修复</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 修复<b>通过公网地址下载文件时显示「未知 / 0 B / 已暂停」</b>：手机系统「下载管理」是独立下载组件，不带浏览器登录凭证，会被误判成新设备而拒绝（403）。现在下载链接携带的口令验证通过后即可直接下载，无需设备凭证。<br>
      · 安全性不变：<b>口令错误或缺失仍会被拒绝</b>（401），严格设备模式对页面访问仍然生效。
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.6 · 手机下载修复 / 窗口必弹</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 修复<b>手机上下载不下来</b>：下载响应补上兼容老手机浏览器/微信内置浏览器的文件名写法，纯中文文件名不再变成空名或乱码；下载响应去掉会阻止保存的策略头。<br>
      · 修复<b>装完只在后台、打不开窗口</b>：再次点击快捷方式/托盘时，若原窗口已被关闭或卡死，会自己重新把窗口弹出来，不再“只写请求就退出”。<br>
      · 安装时会先结束正在运行的旧版本，避免文件被占用、端口和单实例锁残留导致新版起不来。<br>
      · 窗口切到前台前会跳过卡死的窗口，避免“点了没反应”。
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.5 · 通知与群聊拆分 / 群组改名</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 侧边栏「消息」改为<b>「通知」</b>，里面只放删除申请和系统通知，不再混着聊天内容。<br>
      · 新增加<b>「群聊」</b>入口：文字消息、群消息、发文件/图片视频、消息清理都搬到这里；未读角标也显示在这里。<br>
      · 群组管理移到「群聊」页，管理员在群卡片上点<b>「改名」</b>即可改组名（群标签旁的 ✎ 同样可用），群文件夹路径不变、历史附件不失效。<br>
      · 修复群管理列表与群消息列表 id 重复导致互相覆盖、群聊显示异常的问题。<br>
      · 桌面版改为<b>单窗口</b>：重复点击托盘/快捷方式只会把已打开的窗口切到前面，不会一直弹新窗口。<br>
      · 桌面安装包内部版本号与软件版本统一为 <b>v7.5</b>。
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.3 · 后台窗口隐藏 / 服务自动重启</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · <b>隐藏黑窗口</b>：后台服务改为无控制台运行，不再弹出命令行黑框遮挡界面，日志照常写入 server.log。<br>
      · <b>服务守护</b>：桌面版启动后自动监控后台服务，意外退出会在 2 秒内自动拉起，优先沿用原端口，窗口地址不变；重启记录写入 guard.log。<br>
      · 退出托盘时守护同步停止，不会在关闭软件后还把服务拉起来。
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.2 · 两个窗口同时登录 / 共享目录统一</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · <b>一次登录两边在线</b>：网页版与桌面版共用签名密钥，Cookie 通用，不再互相顶下线、不用等同步。<br>
      · <b>共享文件夹统一</b>：桌面版直接读取网页版的共享目录，两个窗口看到的文件完全一样。<br>
      · 桌面版安装器/启动器重装时也自动同步口令、密钥与共享目录。
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.1 · 口令统一同步</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 网页版与桌面版<b>共用同一份口令配置</b>：管理员口令、访客口令、封禁策略完全一致。<br>
      · 在任一窗口的「后台设置」改口令，另一窗口自动生效，不用改两遍。<br>
      · 桌面登录页增加「桌面版」标识，提示指向正确的共享配置。
    </div>
  </div>
  <div class="sharecard">
    <h3>v7.0 · 桌面独立程序</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 新增<b>电脑桌面版</b>：一键安装包，装到自己电脑只需设置共享文件夹，手机仍用浏览器访问。<br>
      · 独立应用窗口（无地址栏，像单独软件）+ 系统托盘常驻；端口被占用自动顺延。<br>
      · 口令、配置、日志与程序文件分离，卸载不丢数据。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.22 · 消息清理 / 群组标签 / 后台设置 / SMB 修复</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · <b>消息可清理</b>：每条消息可单删、勾选批量删、按分组清空、一键清空全部（仅管理员）。删图片视频时文件一起进回收站。<br>
      · 消息页顶部加<b>分组标签</b>：点标签切换「全部消息 / 管理员私密 / 各群」，管理员点标签旁的 ✎ 可重命名群。<br>
      · <b>发消息与消息列表合并</b>到一张卡片；<b>通知记录</b>移到了「设备」页。<br>
      · 侧边栏「管理员配置」改名为<b>后台设置</b>，原「安全设置」并入其中，私人空间入口也放在后台设置页。<br>
      · 修复 <b>SMB 共享关不掉</b>：临时脚本改放系统临时目录，避开中文路径在提权时乱码，并加实际状态复核。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.21 · 侧边栏固定显示</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 电脑宽屏打开就是固定侧边栏，内容自动往右让位，不用每次点「☰」。<br>
      · 侧边栏顶部的「📌 固定 / 自动隐藏」可以切换，选择记在本机；手机窄屏默认仍是抽屉，避免挤占屏幕。<br>
      · 访客登录后侧边栏固定显示，但「管理员配置 / SMB 共享 / 设备 / 安全设置 / 分享」这些入口依旧看不到。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.20 · 消息分组与私密区</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 「设备」页新增<b>访客分组</b>：管理员可建多个组，每组最多 50 台设备，从已固定并备注过的设备里拉人。<br>
      · 消息页分为三块：普通消息、<b>管理员私密区</b>（访客看不到）、<b>群组消息</b>（只有本组成员看得到）。<br>
      · 发送目标新增「仅管理员可见」和各群组；一条群消息每位成员只收一次。<br>
      · 群里可发<b>图片和视频</b>：文件存到「共享文件\群聊」，气泡里显示缩略图与播放控件。<br>
      · 改口令的确认框已写明要填<b>当前管理员口令码</b>，不再是含糊的「当前口令码」。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.19 · 固定设备识别</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 「设备」页每台设备多了「<b>固定设备</b>」按钮：固定后系统记住这台浏览器的指纹。<br>
      · 换 IP、换入口（局域网 / 公网、IPv4 / IPv6）后，浏览器还能认出原设备，<b>不需要再点允许</b>。<br>
      · 固定时生成 12 位<b>设备码</b>。如果浏览器数据被清掉，可在「等待管理员授权」页面输入设备码恢复。<br>
      · 设备码只给管理员看，别外发；取消固定后，设备码立即失效。<br>
      · 指纹只用于认设备，<b>不是登录凭证</b>；严格模式、口令登录等原有安全机制不变。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.18 · 布局重排</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · <b>存储空间</b>移到首页：进入文件页即可看到总占用和磁盘剩余，点「查看明细」展开各文件夹。<br>
      · <b>设备</b>页只保留设备 IP 与封禁 IP 两块内容。<br>
      · 侧边栏新增<b>安全设置</b>：口令码、访客口令、封禁策略、严格模式移入此页（仅管理员可见）。<br>
      · <b>删除申请</b>改到「消息」页处理，通知弹窗点击后直达相应页面。<br>
      · 存储空间仍仅限管理员查看，访客页面不显示（沿用原有权限）。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.17 · 消息正序 / 倒序</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 「消息」页排序下拉：正序（旧→新）或倒序（新→旧），选择记在本机，刷新后保留。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.16 · 右键复制文字</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 消息气泡和通知记录上点右键 → 「复制文字」；有选中文字就复制选中的，否则复制整条。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.15 · 口令一键生成 / 复制</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 口令设置区（v6.18 起在「安全设置」页）里，管理员口令码和访客口令旁边各加了「<b>生成</b>」「<b>复制</b>」。<br>
      · 生成用浏览器安全随机数，16 位大小写字母+数字+符号，去掉了易混淆字符，比手写强得多。<br>
      · 复制在局域网 http 下也能用；生成后输入框显示明文方便核对，保存后自动打回密文。<br>
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.14 · 实时通知 + 消息</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 页面开着时，有新动态<b>立刻在右下角弹窗</b>，不用再手动刷新：访客上传、自己的另一台设备传来文件、新设备等待授权、访客申请删除、审批结果、有人输错口令或被封禁。<br>
      · 弹窗点一下直达：上传的文件直接打开，授权/删除申请直接进「设备」页处理。<br>
      · 侧边栏新增「<b>消息</b>」页：像文件传输助手那样发文字，管理员可回复某台设备或群发，文字可一键复制；还能发文件（走原来的上传）。<br>
      · 有轻提示音（可关）；页面在后台时可发系统通知（需 https 并点一次授权）。<br>
      · <b>注意</b>：实时通知要求页面开着；手机浏览器把页面完全关掉后收不到，重新打开才会看到角标和记录。通知记录在服务重启后清空，文字消息保留 30 天。<br>
      · <b>修复</b>：同一连接上连续请求时，解锁/改密码/发消息可能提示「请输入口令码」的遗留问题（v6.13 引入）。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.13 · 登录更安全 + 四项新功能</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · <b>修复一个严重问题</b>：以前访客登录后浏览器里被误存了管理员口令，换个标签页再打开就成了管理员。<br>
      · 口令不再出现在网址里；浏览器记住的是一串签名，改口令后旧登录自动作废。<b>升级后所有设备要重新登录一次。</b><br>
      · <b>私人空间自动上锁</b>：从「管理员配置」进入时要输一次口令码，离开或 5 分钟没操作自动上锁。<br>
      · <b>新上传提醒</b>：访客上传了新文件，侧边栏「文件」上显示数量并提示一次。<br>
      · <b>存储空间</b>：显示每个文件夹占多大、磁盘还剩多少（v6.18 起移到首页）。<br>
      · <b>局域网二维码</b>：「分享」页扫码直达（不含口令）。<br>
      · 改配置前自动备份；日志自动转存；同一端口只允许一个服务。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.12 · 设置合并 + 封禁名单</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 根目录不再显示「<b>私人空间</b>」，统一从侧边栏「管理员配置」进入，去掉重复入口。<br>
      · 侧边栏「<b>设置</b>」移入「<b>设备</b>」页（改为「设备与设置」），口令码/访客口令/封禁策略都在这改。<br>
      · 设备页新增「<b>封禁名单</b>」：列出输错口令被封禁的 IP，可一键<b>解封</b>或手动<b>封禁</b>某个 IP。<br>
      · 以上均仅管理员可见、可操作。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.11 · SMB 开关与账号密码</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 侧边栏「<b>SMB 共享</b>」页新增<b>开关按钮</b>：可一键开启/关闭 445 端口的共享。<br>
      · 可在手机上直接<b>修改 SMB 账号密码</b>（账号固定 phoneshare），不用回电脑改文件。<br>
      · 开关与改密码需要在电脑上点一下 <b>UAC 确认框</b>（提权），防止手机被捡走被乱改。<br>
      · 修复文件列表容器丢失导致的「网络错误 + 看不到文件夹」问题。<br>
      · 「版本更新」入口移到侧边栏最底部，所有角色可见。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.10 · 手机上改密码</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 侧边栏新增「<b>设置</b>」页：管理员登录后，可在手机上直接修改<b>口令码</b>、<b>访客口令</b>、<b>封禁策略</b>，不用回电脑改文件。<br>
      · 改口令码 / 访客口令需要<b>再输一遍当前口令码</b>二次确认，防止手机被捡走就被改密夺权。<br>
      · 改完<b>立即生效</b>并自动跳回登录页，正在用的手机 / 访客会被要求重新登录。<br>
      · 读取设置不回传明文口令；访客无此入口。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.9 · 安全清理</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 删除前端残留的旧保险箱密码弹窗，改为「一个口令码通吃全部权限」。<br>
      · 修正封禁策略注释（错 5 次封 1000 秒 ≈ 16.7 分钟）。<br>
      · 清理变更日志中的错乱历史文本。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.8 · 一个口令码统一</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 管理员只需记<b>一个口令码</b>：登录、看保险箱、进管理员配置、审批删除、管设备全用它，不再有单独的保险箱密码。<br>
      · 新增侧边栏「<b>分享</b>」页：复制的网址不含任何口令，可放心发给别人。
    </div>
  </div>
  <div class="sharecard">
    <h3>v6.6 · 访客权限</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · 恢复访客浏览 / 搜索 / 下载权限；访客上传文件只能进「访客上传」目录。
    </div>
  </div>
  <div class="sharecard">
    <h3>更早</h3>
    <div class="note" style="border-top:0;padding-top:0">
      · v6.4：访客上传目录隔离、隧道真实 IP 判定、设备授权严格模式等安全加固。
    </div>
  </div>
</section>
<div id="homeusage" class="homeusage"></div>
<div class="grid" id="grid"></div>
<div class="dim" id="info"><span id="infotxt"></span><button id="sortbtn" onclick="cycleSort()">按名称</button></div>
<div id="viewer" onclick="if(event.target===this)closeViewer()">
  <div class="vbar"><b id="vname"></b><div class="vnav">
    <button id="vprev" onclick="viewerStep(-1)" aria-label="上一个">‹ 上一个</button>
    <span id="vcount"></span>
    <button id="vnext" onclick="viewerStep(1)" aria-label="下一个">下一个 ›</button>
    <button onclick="closeViewer()">关闭</button>
  </div></div>
  <div class="vbody" id="vbody"></div>
</div>
<div id="devmodal" onclick="if(event.target===this)closeDev()">
  <div class="dbox">
    <div class="dhead"><b>管理与审批</b><button onclick="closeDev()">关闭</button></div>
    <div class="dbody" id="devbody"></div>
  </div>
</div>
<div id="mask" onclick="closeSheet()"></div>
<div id="sheet"></div>
<div id="toast"></div>
<div id="ctxmenu"><button onclick="ctxCopy()">复制文字</button></div>
<div id="notify" aria-live="polite"></div>
<div id="up">
  <div class="uphead">
    <b id="uptitle">准备上传</b>
    <span id="uppct">0%</span>
    <button id="upexpand" onclick="upToggle()" style="display:none">展开</button>
    <button id="upretry" onclick="upRetryFailed()" style="display:none">重试失败</button>
    <button onclick="upClose()">关闭</button>
  </div>
  <div class="p"><i id="upbar"></i></div>
  <div class="uplist" id="uplist"></div>
</div>
<input type="file" id="file" multiple style="display:none" onchange="doUpload(this.files)">
<input type="file" id="dir" webkitdirectory directory multiple style="display:none" onchange="doUploadTree(this.files)">
<input type="file" id="cam" accept="image/*" capture="environment" style="display:none" onchange="doUpload(this.files)">
<input type="file" id="album" accept="image/*,video/*" multiple style="display:none" onchange="doAlbumBackup(this.files);this.value=''">

<script>
var cur = '';
var entries = [];
var selected = Object.create(null);
var downloading = false;
var rawList = [];
var sortKey = 'name';
var lastKw = '';
var K = __K__;
var INJECTED_K = K;
var START_HASH = location.hash;
// 服务端已按当前登录角色注入口令；它必须优先于旧的 sessionStorage，
// 否则不带 ?k= 的页面会把注入口令覆盖成空串，下载链接会变成 /dl//...
try { K = new URLSearchParams(location.search).get('k') || INJECTED_K || sessionStorage.getItem('psK') || ''; } catch (e) { K = INJECTED_K || '' }
if (K) {
  try { sessionStorage.setItem('psK', K); } catch (e) {}
  try { localStorage.removeItem('psK'); } catch (e) {}
  try { history.replaceState({}, '', '/'); } catch (e) {}
}
var IS_LOCAL = __IS_LOCAL__;
var ROLE = '__ROLE__';
var PERMS = '__PERMS__';
function can(perm){ return ROLE !== 'guest' || (Array.isArray(PERMS) && PERMS.indexOf(perm) >= 0) }
var LOCKDIR = '__LOCKDIR__';
var GUESTUP = '__GUESTUP__';
function u(x){
  var sep = x.indexOf('?') >= 0 ? '&' : '?';
  return x + sep + 'k=' + encodeURIComponent(K);
}
function b64u(s){
  return btoa(unescape(encodeURIComponent(s))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
}
function downloadUrl(path){
  // 单段地址：除开头的 / 外，整个 URL 不再含 /、?、&、=。
  // 实测手机会把 /dl//... 里的双斜杠再编码成 /dl%2F%2F...，
  // 因此把口令与路径一起编进一个 URL-safe Base64 段。
  return location.origin + '/dl_' + b64u((K || '') + '\n' + path);
}
function $(id){return document.getElementById(id)}
function toast(t,ms){var e=$('toast');e.textContent=t;e.style.display='block';clearTimeout(e._t);e._t=setTimeout(function(){e.style.display='none'},ms||2200)}
function esc(s){return (s+'').replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function q(p){return encodeURIComponent(p)}
function selectedPaths(){ return Object.keys(selected).filter(function(p){ return selected[p] }) }
function updateSelectionUI(){
  var files = entries.filter(function(e){ return e.type === 'file' });
  var paths = selectedPaths();
  var all = files.length > 0 && files.every(function(e){ return selected[e.path] });
  $('select-all').textContent = all ? '取消全选' : '全选';
  $('select-all').disabled = files.length === 0 || downloading;
  $('download-direct').disabled = paths.length === 0 || downloading;
  $('download-selected').textContent = '打包下载（' + paths.length + '）';
  $('download-selected').disabled = paths.length === 0 || downloading;
  $('selectbar').style.display = paths.length ? 'flex' : 'none';
}
function toggleSelectAll(){
  if(downloading) return;
  var files = entries.filter(function(e){ return e.type === 'file' });
  var choose = files.some(function(e){ return !selected[e.path] });
  files.forEach(function(e){ selected[e.path] = choose });
  var boxes = document.querySelectorAll('#grid .pick');
  boxes.forEach(function(box){ box.checked = choose; box.parentNode.classList.toggle('selected', choose) });
  updateSelectionUI();
}
function typeConfirm(msg){
  var w = prompt(msg + '\n\n请输入「删除」两个字确认：', '');
  if(w === null) return false;
  return w.trim() === '删除';
}
function DEL(x){ return x + '&confirm=' + encodeURIComponent('删除') }
function go(url,what,after){
  fetch(u(url),{method:'POST'}).then(function(r){
    if(r.status===401||r.status===429){ location.href='/'; return null }
    return r.json()
  }).then(function(d){
    if(!d){return}
    toast(d.ok ? (what+'成功') : (what+'失败：'+d.error));
    if(after) after();
  }).catch(function(){ toast('网络错误') });
}

var PAGE_LIMIT = 120;
var viewList = [];
var shown = 0;

var SVG_DIR='<svg viewBox="0 0 24 24" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M3 7.5A2.5 2.5 0 0 1 5.5 5h3.3l1.7 1.9h6.5A2.5 2.5 0 0 1 19.5 9.4v7.1A2.5 2.5 0 0 1 17 19h-11A2.5 2.5 0 0 1 3 16.5z"/></svg>';
var SVG_LOCK='<svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><rect x="4.5" y="10.5" width="15" height="9.5" rx="2.4"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/><circle cx="12" cy="15.2" r="1.1"/></svg>';
var SVG_TRASH='<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"><path d="M4 7h16M9.5 7V5.2c0-.7.5-1.2 1.2-1.2h2.6c.7 0 1.2.5 1.2 1.2V7M6.5 7l.9 11.2c.1 1.2 1 2.1 2.2 2.1h5.8c1.2 0 2.1-.9 2.2-2.1L18.5 7"/></svg>';

function extLabel(name){
  var i=name.lastIndexOf('.');
  var x=(i>0) ? name.slice(i+1).toUpperCase() : '';
  return (x||'FILE').slice(0,4);
}

function kindOf(name){
  var i=name.lastIndexOf('.');
  var x=(i>0) ? name.slice(i+1).toLowerCase() : '';
  if('mp4 mov mkv webm avi m4v 3gp ts flv wmv'.indexOf(x)>=0) return 'vid';
  if('mp3 flac wav aac m4a ogg opus ape wma'.indexOf(x)>=0) return 'aud';
  if('zip rar 7z apk gz bz2 xz zst exe msi dmg'.indexOf(x)>=0) return 'zip';
  if('jpg jpeg png gif webp bmp heic heif svg'.indexOf(x)>=0) return 'img';
  if('pdf doc docx xls xlsx ppt pptx txt md lrc html css js json py ini'.indexOf(x)>=0) return 'doc';
  return 'other';
}

function shortDate(ts){
  var d=new Date((ts||0)*1000), n=new Date();
  var m=('0'+(d.getMonth()+1)).slice(-2), day=('0'+d.getDate()).slice(-2);
  return d.getFullYear()===n.getFullYear() ? (m+'-'+day) : (d.getFullYear()+'-'+m+'-'+day);
}

function hlName(name, kw){
  var low=name.toLowerCase(), k=(kw||'').toLowerCase();
  if(!k) return esc(name);
  var i=0, out='';
  while(true){
    var p=low.indexOf(k, i);
    if(p<0){ out += esc(name.slice(i)); break }
    out += esc(name.slice(i,p)) + '<mark>' + esc(name.slice(p, p+k.length)) + '</mark>';
    i = p + k.length;
  }
  return out;
}

// v8.1：连续浏览序列——当前目录内的图片与视频，按列表顺序排列
var viewerSeq = [];
var viewerIdx = -1;

function mediaSeq(e){
  var out = [];
  for(var i=0;i<viewList.length;i++){
    var it=viewList[i];
    if(it.type==='dir') continue;
    var kd=kindOf(it.name||'');
    if(kd==='vid' || (kd==='img' && it.image)) out.push(it);
  }
  // 群聊附件等不在当前列表里的条目，单独成序列，不混入文件夹
  if(e && !out.some(function(x){ return x.path===e.path })) out=[e];
  return out;
}

function preview(e){
  viewerSeq = mediaSeq(e);
  viewerIdx = 0;
  for(var i=0;i<viewerSeq.length;i++){
    if(viewerSeq[i].path===e.path){ viewerIdx=i; break }
  }
  renderViewer();
  $('viewer').classList.add('on');
}

function renderViewer(){
  var e=viewerSeq[viewerIdx];
  if(!e) return;
  var v=$('viewer'), b=$('vbody'), kind=kindOf(e.name);
  var src=u('/file?path='+q(e.path));
  $('vname').textContent=e.name;
  b.innerHTML='';
  if(kind==='img' && e.image){
    var im=document.createElement('img');
    im.src=u('/thumb?path='+q(e.path)+'&s=1400');
    im.onerror=function(){ this.src=src };
    b.appendChild(im);
  } else if(kind==='vid'){
    var vd=document.createElement('video');
    vd.controls=true; vd.setAttribute('playsinline',''); vd.src=src;
    b.appendChild(vd);
  } else if(kind==='aud'){
    var au=document.createElement('audio');
    au.controls=true; au.src=src;
    b.appendChild(au);
  } else if(/\.pdf$/i.test(e.name)){
    var fr=document.createElement('iframe');
    fr.src=src; b.appendChild(fr);
  } else if(/\.(txt|md|lrc|json|log|ini|css|js|py|csv)$/i.test(e.name)){
    var pre=document.createElement('pre');
    pre.textContent='加载中…'; b.appendChild(pre);
    fetch(src).then(function(r){ if(!r.ok) throw 0; return r.text() })
      .then(function(t){ pre.textContent=t })
      .catch(function(){ pre.textContent='无法预览这个文件，请下载后查看' });
  } else if(kind==='img'){
    var tip=document.createElement('pre');
    tip.textContent='这个图片格式（如 HEIC/HEIF）浏览器无法直接显示，请点“下载”后用图片查看器打开。';
    b.appendChild(tip);
  } else {
    downloadFileDirect(e.path);
    return;
  }
  // 导航按钮：仅图片/视频序列多于一项时可用
  var many = viewerSeq.length > 1;
  $('vprev').style.display = many ? '' : 'none';
  $('vnext').style.display = many ? '' : 'none';
  $('vcount').textContent = many ? (viewerIdx+1) + ' / ' + viewerSeq.length : '';
  $('vprev').disabled = viewerIdx <= 0;
  $('vnext').disabled = viewerIdx >= viewerSeq.length - 1;
}

function viewerStep(d){
  var n = viewerIdx + d;
  if(n < 0 || n >= viewerSeq.length) return;
  viewerIdx = n;
  renderViewer();
}

function closeViewer(){
  var v=$('viewer');
  v.classList.remove('on');
  $('vbody').innerHTML='';
  viewerSeq = [];
  viewerIdx = -1;
}

function tileOf(e){
  var t=document.createElement('div'); t.className='tile';
  var thumb='';
  if(e.type==='dir'){
    thumb=e.locked
      ? '<div class="thumb lock">'+SVG_LOCK+'</div>'
      : '<div class="thumb dir">'+SVG_DIR+'</div>';
  } else if(e.image){
    thumb='<div class="thumb"><img loading="lazy" src="'+u('/thumb?path='+q(e.path)+'&s=240')+'" alt=""></div>';
  } else {
    thumb='<div class="thumb"><span class="ext k-'+kindOf(e.name)+'">'+esc(extLabel(e.name))+'</span></div>';
  }
  var inner=thumb;
  if(e.type==='file') inner += '<input class="pick" type="checkbox" aria-label="选择 '+esc(e.name)+'">';
  inner += '<div class="nm">'+(lastKw ? hlName(e.name, lastKw) : esc(e.name))+'</div>';
  if(e.type==='file') inner += '<div class="sz">'+e.size_h+(e.mtime?(' · '+shortDate(e.mtime)):'')+'</div>';
  t.innerHTML = inner + '<button class="more" aria-label="更多操作">⋯</button>';
  var im = t.querySelector('.thumb img');
  if(im){
    im.onerror = function(){
      this.parentNode.innerHTML = '<span class="ext k-'+kindOf(e.name)+'">'+esc(extLabel(e.name))+'</span>';
    };
  }
  if(e.type==='file'){
    var pick = t.querySelector('.pick');
    pick.onclick = function(ev){
      ev.stopPropagation();
      selected[e.path] = pick.checked;
      t.classList.toggle('selected', pick.checked);
      updateSelectionUI();
    };
  }
  t.onclick=function(){ if(e.type==='dir'){ load(e.path) } else { preview(e) } };
  t.querySelector('.more').onclick=function(ev){ ev.stopPropagation(); sheet(e) };
  return t;
}

function appendMore(){
  var g=$('grid');
  var old=document.getElementById('morebox'); if(old){ old.remove() }
  var end=Math.min(shown+PAGE_LIMIT, viewList.length);
  for(var i=shown;i<end;i++){ g.appendChild(tileOf(viewList[i])) }
  shown=end;
  if(shown<viewList.length){
    var w=document.createElement('div'); w.className='wide'; w.id='morebox';
    w.innerHTML='<button>显示更多（'+shown+'/'+viewList.length+'）</button>';
    w.firstChild.onclick=appendMore;
    g.appendChild(w);
  }
}

function sortEntries(list){
  var arr = list.slice();
  arr.sort(function(a,b){
    if(a.type !== b.type) return a.type === 'dir' ? -1 : 1;
    if(sortKey === 'time') return (b.mtime||0) - (a.mtime||0);
    if(sortKey === 'size') return (b.size||0) - (a.size||0);
    return (a.name||'').localeCompare(b.name||'', 'zh');
  });
  return arr;
}

function cycleSort(){
  sortKey = sortKey==='name' ? 'time' : (sortKey==='time' ? 'size' : 'name');
  $('sortbtn').textContent = sortKey==='name' ? '按名称' : (sortKey==='time' ? '按时间' : '按大小');
  renderList(rawList);
}

function renderList(list, tip){
  rawList = list || [];
  viewList = sortEntries(rawList);
  shown = 0;
  entries = viewList;
  $('grid').innerHTML='';
  if(!viewList.length){
    $('grid').innerHTML='<div class="empty" style="grid-column:1/-1">'
      + (tip||'这个目录还是空的<br>把手机里的照片、文件传进来，或新建一个文件夹整理一下')
      + '<div class="ebtns"><button class="pri" onclick="pickMenu()">＋ 上传文件</button>'
      + '<button onclick="mkdir()">新建文件夹</button>'
      + '<button onclick="load(cur)">刷新</button></div></div>';
  } else {
    appendMore();
  }
  $('infotxt').textContent = viewList.length + ' 项';
  updateSelectionUI();
}

function setCrumb(items){
  var c=$('crumb'); c.innerHTML='';
  items.forEach(function(it){
    if(it.sep){ var s=document.createElement('span'); s.textContent='›'; c.appendChild(s); return }
    var a=document.createElement('a'); a.textContent=it.text; a.href='#'; a.onclick=it.fn; c.appendChild(a);
  });
}

function load(path){
  fetch(u('/api/list?path='+q(path||''))).then(function(r){
    if(r.status===401||r.status===429){ location.href='/'; return null }
    return r.json()
  }).then(function(d){
    if(!d){return}
    if(!d.ok){
      // v6.13 自动上锁：闲置超时后再操作会拿到 locked，补输一次口令码后重做
      if(d.locked){ enterLock(function(){ load(path) }) } else { toast('打不开：'+d.error) }
      return
    }
    // 离开私人空间 = 立即上锁
    if(inLock(cur) && !inLock(d.path)){ postJson('/api/lock', {}, function(){}) }
    // 打开访客上传目录 = 新上传提醒已读
    if(d.path === GUESTUP){ postJson('/api/badge_seen', {which:'up'}, function(){ loadBadge() }) }
    cur = d.path;
    selected = Object.create(null);
    lastKw = '';
    // 选中栏由 updateSelectionUI 控制显隐
    var items=[{text:'根目录',fn:function(){load('');return false}}];
    var acc='';
    d.path.split('/').filter(Boolean).forEach(function(seg){
      acc = acc ? acc+'/'+seg : seg;
      items.push({sep:true});
      items.push({text:seg,fn:(function(p){return function(){load(p);return false}})(acc)});
    });
    setCrumb(items);
    renderList(d.entries);
  }).catch(function(){ toast('网络错误') });
}

function doSearch(){
  var kw=($('kw').value||'').trim();
  if(!kw){ toast('请输入关键词'); return }
  var scope=($('kw-scope')&&$('kw-scope').checked)?'content':'name';
  toast(scope==='content'?'正在检索文件内容…':'搜索中…');
  fetch(u('/api/search?q='+q(kw)+'&scope='+scope)).then(function(r){
    if(r.status===401||r.status===429){ location.href='/'; return null }
    return r.json()
  }).then(function(d){
    if(!d){return}
    if(!d.ok){ toast(d.error||'搜索失败'); return }
    selected = Object.create(null);
    lastKw = d.q || '';
    // 选中栏由 updateSelectionUI 控制显隐
    setCrumb([{text:'← 返回目录',fn:function(){load(cur);return false}},
              {sep:true},
              {text:'搜索「'+d.q+'」'+(d.scope==='content'?'（含内容）':''),fn:function(){return false}}]);
    renderList(d.entries, '没有找到'+(d.scope==='content'?'文件名或内容':'文件名')+'包含「'+d.q+'」的文件');
    $('infotxt').textContent = d.entries.length + ' 项结果'
      + (d.truncated ? '（已达上限 '+d.limit+' 条，请换更具体的词）' : '');
  }).catch(function(){ toast('网络错误') });
}

function downloadDirect(){
  if(downloading) return;
  var paths = selectedPaths();
  if(!paths.length){ toast('请先选择要下载的文件'); return }
  if(!confirm('将逐个直接下载 '+paths.length+' 个文件，不打包。\n手机浏览器可能询问是否允许下载多个文件；若不支持，可能只下载第一个。\n\n确定继续？')) return;
  if(paths.length === 1){ downloadFileDirect(paths[0]); return }
  downloading = true;
  updateSelectionUI();
  var i = 0;
  function finish(){
    downloading = false;
    updateSelectionUI();
    toast('已发起 '+paths.length+' 个直接下载，请在下载记录中确认');
  }
  function next(){
    if(i >= paths.length){ finish(); return }
    var path = paths[i++];
    var a = document.createElement('a');
    a.href = u('/file?path='+q(path));
    a.download = path.split('/').pop();
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    toast('直接下载 '+i+'/'+paths.length+'：'+a.download,1800);
    setTimeout(i < paths.length ? next : finish, i < paths.length ? 500 : 800);
  }
  next();
}

function startDownload(url){
  var a = document.createElement('a');
  a.href = u(url);
  a.rel = 'noopener';
  a.style.display = 'none';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}
// 单文件下载：改用无查询串的 /dl/ 路径，避免手机浏览器把 ? & = 再编码一次。
// 日志证据：网页按钮会发出 /file%3Fpath%3D...%26k%3D 这种错误地址；
// 扫码地址栏直开同一文件却正常。URL-safe Base64 只含字母、数字、-、_，
// 因此不会被下载管理器当作查询串重新编码。
function downloadFileDirect(path){
  location.href = downloadUrl(path);
}

function downloadSelected(){
  if(downloading) return;
  var paths = selectedPaths();
  if(!paths.length){ toast('请先选择要下载的文件'); return }
  var tip = paths.length === 1
    ? '将下载这 1 个文件（不打包）\n\n确定继续？'
    : '将把 ' + paths.length + ' 个文件打包成一个 ZIP 下载。\n文件较大时打包需要一些时间。\n\n确定继续？';
  if(!confirm(tip)) return;
  downloading = true;
  updateSelectionUI();
  toast(paths.length === 1 ? '正在准备下载…' : '正在打包，请稍候…', 30000);
  fetch(u('/api/download'),{
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({paths:paths})
  }).then(function(r){
    if(r.status===401||r.status===429){ location.href='/'; return null }
    return r.json().then(function(d){
      if(!r.ok || !d.ok) throw new Error(d.error || '下载失败');
      return d;
    });
  }).then(function(d){
    if(!d){return}
    startDownload(d.url);
    toast(d.single ? ('已开始下载：'+d.name)
                   : ('打包完成（'+(d.size_h||'')+'）：'+d.name), 4000);
  }).catch(function(err){ toast('下载失败：'+err.message) })
    .finally(function(){ downloading=false; updateSelectionUI() });
}

function sheet(e){
  var s=$('sheet'); s.innerHTML='';
  function add(label,fn,cls){ var b=document.createElement('button'); b.textContent=label; if(cls)b.className=cls; b.onclick=function(){closeSheet();fn()}; s.appendChild(b) }
  function addLink(label,href,cls){ var a=document.createElement('a'); a.textContent=label; a.href=href; if(cls)a.className=cls; a.onclick=function(){closeSheet();return true}; s.appendChild(a); return a }
  add(e.name,function(){},'');
  s.firstChild.style.color='#8a9099'; s.firstChild.style.fontSize='14px';
  if(e.type==='file') add('预览',function(){ preview(e) });
  if(e.type==='file') addLink('下载', downloadUrl(e.path));
  if(e.type==='file') add('分享二维码（扫码免登录下载）',function(){ shareQr(e) });
  if(e.type==='file') add('校验完整性（SHA256）',function(){
    toast('正在计算校验值…', 30000);
    fetch(u('/api/file_hash?path='+q(e.path))).then(function(r){ return r.json() })
    .then(function(d){
      if(d && d.ok) prompt('SHA256（'+d.size_h+'）复制后可与另一端比对：', d.sha256);
      else toast('校验失败：'+((d&&d.error)||'未知错误'));
    }).catch(function(){ toast('校验失败：网络错误') });
  });
  if(e.type==='dir') add('打开',function(){ load(e.path) });
  if(lastKw) add('打开所在文件夹',function(){ var d=e.path.split('/'); d.pop(); load(d.join('/')) });
  if(ROLE === 'guest'){
    add('申请删除（需管理员同意）', function(){
      var msg = e.type==='dir'
        ? '申请删除文件夹「'+e.name+'」及里面全部内容？'
        : '申请删除「'+e.name+'」？';
      if(!confirm(msg+'\n\n提交后要等管理员在电脑或手机上点「同意」，才会真正删除。')) return;
      fetch(u('/api/del_req?path='+q(e.path)+'&confirm='+q('删除')), {method:'POST'})
        .then(function(r){ return r.json() })
        .then(function(d){ toast(d&&d.ok ? (d.msg||'已提交申请') : ((d&&d.error)||'提交失败')) })
        .catch(function(){ toast('网络错误') });
    },'danger');
    add('访客：可上传与下载，删除需管理员同意', function(){}, '');
    s.lastChild.style.color='#8a9099';
    s.lastChild.style.fontSize='13px';
  } else {
  add('移动到…',function(){
    var to=prompt('移动到哪个目录？\n请填相对共享根目录的路径，例如：音乐/临时\n留空表示移到根目录','');
    if(to===null) return;
    go('/api/move?path='+q(e.path)+'&to='+q(to.trim()),'移动',function(){load(cur)});
  });
  add('重命名',function(){ var n=prompt('新名称',e.name); if(n&&n!==e.name) go('/api/rename?path='+q(e.path)+'&to='+q(n),'重命名',function(){load(cur)}) });
  add('删除（移到回收站）',function(){
    var msg = e.type==='dir' ? '把文件夹「'+e.name+'」及里面所有内容移到回收站？' : '把「'+e.name+'」移到回收站？';
    if(typeConfirm(msg)) go(DEL('/api/delete?path='+q(e.path)),'删除',function(){load(cur)});
  },'danger');
  }
  s.style.display='block'; $('mask').style.display='block';
}
function closeSheet(){ $('sheet').style.display='none'; $('mask').style.display='none' }

function mkdir(){ var n=prompt('新文件夹名称'); if(n) go('/api/mkdir?path='+q(cur)+'&name='+q(n),'新建',function(){load(cur)}) }
function pick(){ $('file').click() }

function showTrash(){
  entries = [];
  selected = Object.create(null);
  $('selectbar').style.display = 'none';
  updateSelectionUI();
  fetch(u('/api/deleted')).then(function(r){
    if(r.status===401||r.status===429){ location.href='/'; return null }
    return r.json()
  }).then(function(d){
    if(!d){return}
    var c=$('crumb'); c.innerHTML='';
    var back=document.createElement('a'); back.textContent='← 返回文件'; back.href='#'; back.onclick=function(){load(cur);return false}; c.appendChild(back);
    var s=document.createElement('span'); s.textContent='·'; c.appendChild(s);
    var b=document.createElement('b'); b.textContent='回收站'; c.appendChild(b);

    var g=$('grid'); g.innerHTML='';
    if(!d.entries.length){
      g.innerHTML='<div class="empty" style="grid-column:1/-1">回收站是空的</div>';
    } else {
      var w=document.createElement('div'); w.className='wide';
      w.innerHTML='<button>清空回收站（彻底删除 '+d.entries.length+' 项）</button>';
      w.firstChild.onclick=function(){ if(typeConfirm('清空回收站：彻底删除 '+d.entries.length+' 项，不可恢复！')) go(DEL('/api/purge?id=all'),'清空',showTrash) };
      g.appendChild(w);
    }
    d.entries.forEach(function(e){
      var t=document.createElement('div'); t.className='tile';
      t.innerHTML='<div class="thumb">'+SVG_TRASH+'</div><div class="nm">'+esc(e.name)+'</div><div class="sz">'+e.size_h+'</div>';
      var b1=document.createElement('button'); b1.className='mini'; b1.textContent='恢复';
      b1.onclick=function(ev){ ev.stopPropagation(); go('/api/restore?id='+q(e.id),'恢复',showTrash) };
      var b2=document.createElement('button'); b2.className='mini danger'; b2.textContent='彻底删';
      b2.onclick=function(ev){ ev.stopPropagation(); if(typeConfirm('彻底删除「'+e.name+'」，不可恢复！')) go(DEL('/api/purge?id='+q(e.id)),'彻底删除',showTrash) };
      t.appendChild(b1); t.appendChild(b2);
      g.appendChild(t);
    });
    $('infotxt').textContent = d.entries.length + ' 项 · 共 ' + (d.total_h || '0 B')
      + ' · 超过 ' + (d.retain_days || 30) + ' 天自动清理';
  }).catch(function(){ toast('网络错误') });
}

function fmtSpeed(bps){
  if(!isFinite(bps) || bps<=0) return '—';
  if(bps>=1048576) return (bps/1048576).toFixed(1)+' MB/s';
  if(bps>=1024) return (bps/1024).toFixed(0)+' KB/s';
  return Math.round(bps)+' B/s';
}
function fmtLeft(sec){
  if(!isFinite(sec) || sec<=0) return '';
  if(sec<60) return '剩 '+Math.ceil(sec)+' 秒';
  if(sec<3600) return '剩 '+Math.ceil(sec/60)+' 分钟';
  return '剩 '+(sec/3600).toFixed(1)+' 小时';
}

var CHUNK = 4 * 1024 * 1024;
var upTasks = [], upSeq = 0, upRunning = 0, upTotalCount = 0;

function upKeyOf(f){ return 'psup:'+f.name+'|'+f.size+'|'+(f.lastModified||0) }
function upKeySet(f, uid){
  try{ localStorage.setItem(upKeyOf(f), JSON.stringify({uid:uid, ts:Date.now()})) }catch(e){}
}
function upKeyGet(f){
  try{
    var s=localStorage.getItem(upKeyOf(f));
    if(!s) return '';
    var o=JSON.parse(s);
    if(!o || !o.uid) return '';
    if(Date.now()-(o.ts||0) > 86400000){ localStorage.removeItem(upKeyOf(f)); return '' }
    return o.uid;
  }catch(e){ return '' }
}
function upKeyDrop(f){ try{ localStorage.removeItem(upKeyOf(f)) }catch(e){} }

function upPanel(show){
  $('up').style.display = show ? 'block' : 'none';
  document.body.classList.toggle('upopen', !!show);
}

function upToggle(){
  var on=$('up').classList.toggle('expanded');
  $('upexpand').textContent = on ? '收起' : '展开';
}

function upRow(t){
  var row=document.createElement('div');
  row.className='upitem'; row.id='upt'+t.id;
  row.innerHTML='<div class="t"><div class="upname">'+esc(t.name)+'</div>'
    +'<div class="upstate">等待中</div><div class="upprog"><i></i></div></div>'
    +'<button class="upx" aria-label="取消">✕</button>';
  row.querySelector('.upx').onclick=function(){ upCancel(t) };
  return row;
}

function upSet(t, text, cls){
  var r=document.getElementById('upt'+t.id);
  if(!r) return;
  r.className='upitem'+(cls?(' '+cls):'');
  r.querySelector('.upstate').textContent=text;
  var bar=r.querySelector('.upprog i');
  if(bar) bar.style.width=(t.size?Math.min(100,(t.off||0)/t.size*100):0).toFixed(1)+'%';
}
function upEta(t, sp){
  if(!sp || sp<=0 || !t.size) return '';
  var left=fmtLeft((t.size-(t.off||0))/sp);
  return left ? (' · '+left) : '';
}

function upOverall(){
  var tot=0, got=0, done=0;
  for(var i=0;i<upTasks.length;i++){
    var t=upTasks[i];
    tot+=t.size;
    got+=Math.min(t.off||0, t.size);
    if(t.state==='done') done++;
  }
  var pct = tot ? (got/tot*100) : 0;
  $('upbar').style.width=pct.toFixed(1)+'%';
  $('uppct').textContent=Math.round(pct)+'%';
  if(upRunning>0 || done<upTotalCount){
    $('uptitle').textContent='上传 '+done+'/'+upTotalCount;
  }
}

function upCancel(t){
  if(t.state==='done' || t.state==='cancel') return;
  t.cancel=true; t.state='cancel';
  if(t.xhr){ try{ t.xhr.abort() }catch(e){} t.xhr=null }
  upSet(t,'已取消');
}

function upCancelAll(){
  for(var i=0;i<upTasks.length;i++) upCancel(upTasks[i]);
}

function upRetryFailed(){
  var n=0;
  for(var i=0;i<upTasks.length;i++){
    var t=upTasks[i];
    if(t.state==='fail'){ t.state='wait'; t.cancel=false; t.off=0; t.uid=''; upSet(t,'等待中'); n++ }
  }
  if(!n) return;
  $('upretry').style.display='none';
  upOverall(); upLaunch();
}

function upClose(){
  if(upRunning>0){
    if(!confirm('还有文件在上传，确定关闭面板吗？')) return;
    upCancelAll();
  }
  upPanel(false);
  $('up').classList.remove('expanded');
  $('upexpand').textContent='展开';
  $('upexpand').style.display='none';
  $('file').value=''; $('dir').value=''; $('cam').value='';
  load(cur);
}

function upFinishAll(){
  var ok=0, fail=0;
  for(var i=0;i<upTasks.length;i++){
    if(upTasks[i].state==='done') ok++;
    if(upTasks[i].state==='fail') fail++;
  }
  $('uptitle').textContent = fail ? ('完成 '+ok+'，失败 '+fail) : ('全部完成 '+ok);
  var mdelay = 0;
  for(var j=0;j<upTasks.length;j++){
    var mt = upTasks[j];
    if(mt.media && mt.state==='done' && !mt.msgSent){
      mt.msgSent = true;
      (function(task){
        setTimeout(function(){
          msgSendWith('', {path:(task.dir ? task.dir+'/':'')+task.name,
                           name:task.name, kind:task.mediaKind}, task.mediaScope);
        }, mdelay);
      })(mt);
      mdelay += 900;
    }
  }
  $('upretry').style.display = fail ? 'inline-block' : 'none';
  if(fail){
    $('up').classList.add('expanded');
    $('upexpand').textContent='收起';
  }
  load(cur);
  if(!fail){
    var gen=upTasks.length + ':' + ok;
    setTimeout(function(){
      if(upRunning===0 && $('up').style.display==='block'
         && (upTasks.length+':'+upTasks.filter(function(t){return t.state==='done'}).length)===gen){
        upPanel(false);
      }
    }, 6000);
  }
}

function upLaunch(){
  while(upRunning<2){
    var t=null;
    for(var i=0;i<upTasks.length;i++){ if(upTasks[i].state==='wait'){ t=upTasks[i]; break } }
    if(!t) break;
    t.state='run'; upRunning++;
    runTask(t);
  }
  upOverall();
  if(upRunning===0) upFinishAll();
}

function runTask(t){
  uploadTask(t, function(err){
    upRunning--;
    var row=document.getElementById('upt'+t.id);
    if(t.state==='run'){
      if(err){ t.state='fail'; upSet(t,'失败：'+err,'fail') }
      else {
        t.state='done'; t.off=t.size; upSet(t,'已完成','done');
        var x=row && row.querySelector('.upx');
        if(x) x.style.display='none';
      }
    }
    upOverall();
    setTimeout(upLaunch, 40);
  });
}

function uploadTask(t, cb){
  if(t.cancel) return cb(null);
  if(t.file.size > CHUNK) return upBig(t, cb);
  upSmall(t, cb);
}

function upSmall(t, cb){
  var f=t.file, destDir=t.dir||cur;
  var url=u('/api/upload?path='+q(destDir)+'&name='+q(f.name)+(t.mk?'&mkdir=1':''));
  var tries=0;
  function attempt(){
    if(t.cancel) return cb(null);
    tries++;
    var lastT=Date.now(), lastB=0;
    var x=new XMLHttpRequest(); t.xhr=x;
    x.open('POST', url);
    x.upload.onprogress=function(ev){
      if(!ev.lengthComputable) return;
      t.off=ev.loaded;
      var dt=(Date.now()-lastT)/1000, sp=0;
      if(dt>0.6){ sp=(ev.loaded-lastB)/dt; lastT=Date.now(); lastB=ev.loaded }
      upSet(t,'上传中 '+Math.round(ev.loaded/ev.total*100)+'%'+(sp>0?(' · '+fmtSpeed(sp)+upEta(t,sp)):''),'');
      upOverall();
    };
    x.onload=function(){
      t.xhr=null;
      if(x.status===401||x.status===429){ location.href='/'; return }
      var ok=false, msg='';
      try{ var d=JSON.parse(x.responseText||'{}'); ok=!!d.ok; msg=d.error||'' }catch(e){ msg='服务器返回异常' }
      if(ok) return cb(null);
      if(tries<3 && x.status>=500){ return setTimeout(attempt, 800) }
      cb(msg || ('失败 '+x.status));
    };
    x.onerror=function(){
      t.xhr=null;
      if(t.cancel) return cb(null);
      if(tries<3){ return setTimeout(attempt, 1000) }
      cb('网络中断');
    };
    x.send(f);
  }
  attempt();
}

function upBig(t, cb){
  var f=t.file, destDir=t.dir||cur;
  var startedAt=Date.now(), startedOff=t.off||0;

  function view(){
    var sec=Math.max(0.2,(Date.now()-startedAt)/1000);
    var moved=(t.off||0)-startedOff, sp=moved>0? moved/sec : 0;
    upSet(t,'分片 '+Math.round((t.off||0)/(f.size||1)*100)+'%'+(sp>0?(' · '+fmtSpeed(sp)+upEta(t,sp)):''),'');
    upOverall();
  }

  function req(path, body, dcb){
    if(t.cancel) return dcb(-2, null);
    var x=new XMLHttpRequest(); t.xhr=x; x.timeout=300000;
    x.open('POST', u(path));
    x.onload=function(){
      t.xhr=null;
      if(x.status===401||x.status===429){ location.href='/'; return }
      var d=null; try{ d=JSON.parse(x.responseText||'{}') }catch(e){}
      dcb(x.status, d);
    };
    x.onerror=function(){ t.xhr=null; dcb(t.cancel?-2:0, null) };
    x.ontimeout=function(){ t.xhr=null; dcb(-1, null) };
    x.send(body);
  }

  function initNew(done){
    req('/api/upload_init?path='+q(destDir)+'&name='+q(f.name)+'&size='+f.size
        +(t.mk?'&mkdir=1':''), null, function(code, d){
      if(t.cancel) return done(false, '已取消');
      if(d && d.ok){
        t.uid=d.upload_id; t.off=d.offset||0;
        upKeySet(f, t.uid);
        startedOff=t.off; startedAt=Date.now();
        done(true);
      } else {
        done(false, (d&&d.error)||('初始化失败('+code+')'));
      }
    });
  }

  function init(done){
    if(t.uid) return done(true);
    var old=upKeyGet(f);
    if(!old) return initNew(done);
    fetch(u('/api/upload_status?upload_id='+old)).then(function(r){ return r.json() })
      .then(function(d){
        if(d && d.ok && d.offset>0){
          t.uid=old; t.off=d.offset; startedOff=t.off; startedAt=Date.now(); done(true);
        } else { upKeyDrop(f); initNew(done) }
      }).catch(function(){ upKeyDrop(f); initNew(done) });
  }

  var retried=0;

  function step(){
    if(t.cancel) return cb(null);
    if(t.off >= f.size){ upKeyDrop(f); return cb(null) }
    var end=Math.min(t.off+CHUNK, f.size);
    var blob=f.slice(t.off, end);
    req('/api/upload_chunk?upload_id='+t.uid+'&offset='+t.off, blob, function(code, d){
      if(t.cancel) return cb(null);
      if(d && d.ok){
        if(typeof d.offset==='number') t.off=d.offset;
        retried=0; view();
        if(d.done){ upKeyDrop(f); return cb(null) }
        return step();
      }
      if(code===404){
        upKeyDrop(f); t.uid=''; t.off=0;
        return init(function(ok, err){ if(!ok){ return cb(err||'初始化失败') } step() });
      }
      if(d && typeof d.offset==='number' && d.offset>=0 && d.offset<f.size) t.off=d.offset;
      retried++;
      if(retried<=5){ setTimeout(step, 800); return }
      cb((d&&d.error)||'分片上传失败');
    });
  }

  init(function(ok, err){
    if(!ok) return cb(err || '初始化失败');
    view();
    step();
  });
}

function startUpload(items){
  if(!items.length) return;
  upTasks=[]; upRunning=0; upTotalCount=items.length;
  $('uplist').innerHTML=''; $('uplist').classList.add('on');
  $('upretry').style.display='none';
  for(var i=0;i<items.length;i++){
    var it=items[i];
    var t={id:++upSeq, name:it.file.name, file:it.file, dir:it.dir, mk:it.mk,
           size:it.file.size, off:0, state:'wait', xhr:null, cancel:false, uid:'',
           media:!!it.media, mediaKind:it.mediaKind||'', mediaScope:it.mediaScope||'', msgSent:false};
    upTasks.push(t);
    $('uplist').appendChild(upRow(t));
  }
  upPanel(true);
  $('up').classList.remove('expanded');
  $('upexpand').textContent='展开';
  $('upexpand').style.display = items.length>2 ? 'inline-block' : 'none';
  $('uptitle').textContent='上传 0/'+upTotalCount;
  upOverall();
  upLaunch();
  var big=false;
  for(var k=0;k<items.length;k++){ if(items[k].file.size > 200*1024*1024){ big=true; break } }
  if(big) toast('含大文件，建议在 Wi-Fi 下进行', 4000);
}

function doUpload(files){
  if(!files || !files.length) return;
  var base = (ROLE === 'guest') ? GUESTUP : cur;
  var items=[];
  for(var i=0;i<files.length;i++) items.push({file:files[i], dir:base, mk:(ROLE === 'guest')});
  startUpload(items);
}

function pickMenu(){
  var s=$('sheet'); s.innerHTML='';
  function add(label, cls, fn){
    var b=document.createElement('button'); b.textContent=label;
    if(cls) b.className=cls;
    b.onclick=function(){ closeSheet(); fn() };
    s.appendChild(b);
  }
  var head=document.createElement('button');
  var tgt = (ROLE === 'guest')
    ? ('共享文件/'+GUESTUP+'（访客专用）')
    : (cur ? ('共享文件/'+cur) : '共享文件');
  head.textContent='上传到：'+tgt;
  head.style.color='#8a9099';
  head.style.fontSize='13px';
  head.onclick=function(){ closeSheet() };
  s.appendChild(head);
  add('选择文件（可多选）','',function(){ $('file').click() });
  add('拍照上传','',function(){ $('cam').click() });
  add('上传文件夹','',function(){ $('dir').click() });
  add('相册增量备份（跳过已传）','',function(){ $('album').click() });
  s.style.display='block'; $('mask').style.display='block';
}

function pickDir(){ $('dir').click() }

function doUploadTree(files){
  var base = (ROLE === 'guest') ? GUESTUP : cur;
  var items=[];
  for(var i=0;i<files.length;i++){
    var f=files[i];
    var parts=(f.webkitRelativePath||f.name).replace(/\\/g,'/').split('/');
    parts.pop();
    var sub=parts.join('/');
    var dir=sub ? (base ? base+'/'+sub : sub) : base;
    items.push({file:f, dir:dir, mk:true});
  }
  startUpload(items);
}

function applyRole(){
  // v6.14：挂上实时通知长连接，顺便读一次未读消息
  evtConnect();
  syncMsgTools();
  loadMsgs();
  loadGroups();
  if(ROLE !== 'guest'){
    loadBadge();
    setInterval(loadBadge, 20000);
    loadUsage();
    setInterval(loadUsage, 60000);
  } else {
    var hu=$('homeusage'); if(hu) hu.style.display='none';
  }
  var f=$('drawerfoot');
  if(f) f.textContent = (ROLE==='guest') ? ('访问账号 · ' + (can('upload')?'可上传':'') + (can('download')?' · 可下载':'')) : '管理员 · 可上传与审批';
  if(ROLE === 'guest'){
    ['navdev','navsec','navadm','navset','navshare','navsmb'].forEach(function(id){ var el=document.getElementById(id); if(el) el.style.display='none' });
    if(!can('upload')){ ['btn-upload','file'].forEach(function(id){ var el=document.getElementById(id); if(el) el.style.display='none' }) }
    if(!can('download')){ ['download-direct','download-selected'].forEach(function(id){ var el=document.getElementById(id); if(el) el.style.display='none' }) }
    if(!can('message')){ var nc=$('navchat'); if(nc) nc.style.display='none' }
    // 访客只看自己所在组的聊天记录，不显示分组管理卡片
    var gc=$('grpcard'); if(gc) gc.style.display='none';
    var dc=$('delreqcard'); if(dc) dc.style.display='none';
    ['btn-mkdir','btn-trash'].forEach(function(id){
      var el=document.getElementById(id); if(el) el.style.display='none';
    });
    var bar=document.querySelector('header .bar');
    if(bar && !document.getElementById('rogue')){
      var sp=document.createElement('span'); sp.id='rogue'; sp.className='ro';
      sp.textContent='访客模式'; bar.appendChild(sp);
    }
  }
}
function fmtTs(t){
  if(!t) return '—';
  var d=new Date(t*1000);
  return (d.getMonth()+1)+'-'+('0'+d.getDate()).slice(-2)+' '
    + ('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2);
}
function stateText(s){
  return s==='approved'?'已允许':(s==='denied'?'已拒绝':(s==='pending'?'待批准':'已记录'));
}
var view = 'files';
var devData = [];
var crumbCache = '';
function openDrawer(){ $('drawer').classList.add('on'); $('dimm').classList.add('on') }
function closeDrawer(){ $('drawer').classList.remove('on'); $('dimm').classList.remove('on') }
// v6.21 固定侧边栏：默认「固定」= 宽屏常驻、窄屏抽屉；用户可手动切到「自动隐藏」
// 保存到本机：'fixed' 固定优先 / 'auto' 始终抽屉 / 未设置 = 跟随屏宽默认
function navMode(){ return lsGet('psnavmode', 'fixed') }
var _navLastFixed = null;
function applyNavMode(){
  var mode = navMode();
  var wide = window.innerWidth >= 960;
  var fixed = (mode === 'fixed' && wide);
  document.body.classList.toggle('fixednav', fixed);
  if(_navLastFixed === true && !fixed) closeDrawer();  // 仅宽→窄切换时收起，避免手机地址栏收起误关
  _navLastFixed = fixed;
  var b = $('navmode');
  if(b) b.textContent = (mode === 'fixed') ? '📌 固定' : '自动隐藏';
}
function toggleNavMode(){
  var next = (navMode() === 'fixed') ? 'auto' : 'fixed';
  lsSet('psnavmode', next);
  applyNavMode();
  toast(next === 'fixed' ? '侧边栏：宽屏固定显示' : '侧边栏：自动隐藏');
}
function setNav(v){
  view = v;
  $('navfiles').classList.toggle('on', v==='files');
  $('navdev').classList.toggle('on', v==='devices');
  var na=$('navadm'); if(na) na.classList.toggle('on', v==='security');  // v6.22 后台设置=原安全设置
  $('navshare').classList.toggle('on', v==='share');
  $('navmsg').classList.toggle('on', v==='notice');
  var nc=$('navchat'); if(nc) nc.classList.toggle('on', v==='chat');
  $('navabout').classList.toggle('on', v==='about');
}

function cycleTheme(){
  var cur='system';
  try{ cur=localStorage.getItem('ps-theme')||'system' }catch(e){}
  var next=cur==='system'?'dark':(cur==='dark'?'light':'system');
  try{
    if(next==='system'){ localStorage.removeItem('ps-theme');
      document.documentElement.removeAttribute('data-theme'); }
    else{ localStorage.setItem('ps-theme',next);
      document.documentElement.dataset.theme=next; }
  }catch(e){}
  themeLabel(); toast('外观：'+themeName(next));
}
function themeName(t){ return t==='dark'?'深色':(t==='light'?'浅色':'跟随系统') }
function themeLabel(){
  var t='system'; try{ t=localStorage.getItem('ps-theme')||'system' }catch(e){}
  var el=$('navtheme'); if(el) el.textContent='外观：'+themeName(t);
}
function goTools(which){
  closeDrawer(); homeUsageShow(false);
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  $('crumb').innerHTML = '<span class="dtitle2">'+(which==='hist'?'传输记录':'剪贴板同步')+'</span>';
  $('grid').style.display='none'; $('info').style.display='none';
  $('devpage').classList.remove('on'); document.body.classList.remove('ondev');
  $('aboutpage').classList.remove('on'); $('secpage').classList.remove('on');
  $('msgpage').classList.remove('on'); $('chatpage').classList.remove('on');
  $('sharepage').classList.remove('on');
  $('toolpage').classList.add('on');
  $('clipcard').style.display = which==='hist' ? 'none' : '';
  $('histcard').style.display = which==='hist' ? '' : 'none';
  if(which==='hist') loadHist(); else loadClip();
}
function fmtTime(t){
  var d=new Date(t*1000);
  function p(n){ return (n<10?'0':'')+n }
  return (d.getMonth()+1)+'-'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes());
}
function loadClip(){
  fetch(u('/api/clipboard?quiet=1')).then(function(r){ return r.json() }).then(function(d){
    var box=$('clip-list');
    if(!d || !d.ok){ box.innerHTML='<div class="note">'+esc((d&&d.error)||'读取失败')+'</div>'; return }
    if(!d.items.length){ box.innerHTML='<div class="note">还没有同步过文字，在上面粘贴一条试试。</div>'; return }
    box.innerHTML='';
    d.items.forEach(function(it){
      var div=document.createElement('div'); div.className='clipitem';
      div.innerHTML='<div class="ct"></div><div class="cm"><span></span><button>复制</button></div>';
      div.querySelector('.ct').textContent=it.text;
      div.querySelector('.cm span').textContent=fmtTime(it.t)+' · '+it.actor;
      div.querySelector('button').onclick=function(){
        if(navigator.clipboard && navigator.clipboard.writeText){
          navigator.clipboard.writeText(it.text).then(function(){ toast('已复制') },
            function(){ toast('复制失败，请长按文字手动复制') });
        } else toast('请长按文字手动复制');
      };
      box.appendChild(div);
    });
  }).catch(function(){ toast('网络错误') });
}
function clipSend(){
  var v=$('clip-in').value;
  if(!v.trim()){ toast('先输入或粘贴文字'); return }
  postJson('/api/clipboard', {text:v}, function(d){
    if(d && d.ok){ $('clip-in').value=''; toast('已同步'); loadClip(); }
    else toast((d&&d.error)||'发送失败');
  });
}
function clipPasteSend(){
  if(!navigator.clipboard || !navigator.clipboard.readText){
    toast('此浏览器不允许读取剪贴板，请手动粘贴到输入框'); return;
  }
  navigator.clipboard.readText().then(function(v){
    $('clip-in').value=v; clipSend();
  }, function(){ toast('读取剪贴板被拒绝，请手动粘贴') });
}
function loadHist(){
  fetch(u('/api/transfer_history?quiet=1&limit=100')).then(function(r){ return r.json() })
  .then(function(d){
    var box=$('hist-list');
    if(!d || !d.ok){ box.innerHTML='<div class="note">'+esc((d&&d.error)||'读取失败')+'</div>'; return }
    if(!d.items.length){ box.innerHTML='<div class="note">还没有传输记录，传个文件就会出现在这里。</div>'; return }
    box.innerHTML='';
    d.items.forEach(function(it){
      var div=document.createElement('div'); div.className='clipitem';
      div.innerHTML='<div class="ct"></div><div class="cm"><span></span></div>';
      div.querySelector('.ct').textContent=(it.kind==='upload'?'⬆ 上传 ':'⬇ 下载 ')+it.path;
      div.querySelector('.cm span').textContent=fmtTime(it.t)+' · '+it.actor+' · '+fmtSize(it.size);
      box.appendChild(div);
    });
  }).catch(function(){ toast('网络错误') });
}
function fmtSize(n){
  if(n>=1073741824) return (n/1073741824).toFixed(2)+' GB';
  if(n>=1048576) return (n/1048576).toFixed(1)+' MB';
  if(n>=1024) return (n/1024).toFixed(0)+' KB';
  return n+' B';
}
function shareQr(e){
  var hours=prompt('分享链接有效几小时？（1-720，扫码免登录下载这个文件）','24');
  if(hours===null) return;
  postJson('/api/share_link', {path:e.path, hours:hours}, function(d){
    if(!d || !d.ok){ toast((d&&d.error)||'生成失败'); return }
    var s=$('sheet'); s.innerHTML='';
    var head=document.createElement('button');
    head.textContent='扫码下载：'+d.name+'（'+d.hours+' 小时内有效）';
    head.style.color='#8a9099'; head.style.fontSize='13px';
    head.onclick=function(){ closeSheet() };
    s.appendChild(head);
    if(d.qr){
      var img=document.createElement('img');
      img.src=d.qr; img.alt='分享二维码';
      img.style.cssText='width:220px;height:220px;display:block;margin:10px auto;background:#fff;padding:8px;border-radius:12px';
      s.appendChild(img);
    }
    var cp=document.createElement('button'); cp.textContent='复制分享链接';
    cp.onclick=function(){
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(d.url).then(function(){ toast('链接已复制') });
      } else prompt('复制这个链接：', d.url);
    };
    s.appendChild(cp);
    var cl=document.createElement('button'); cl.textContent='关闭';
    cl.onclick=function(){ closeSheet() };
    s.appendChild(cl);
    s.style.display='block'; $('mask').style.display='block';
  });
}
function doAlbumBackup(files){
  if(!files || !files.length) return;
  var base=(ROLE==='guest') ? GUESTUP : cur;
  var list=Array.prototype.slice.call(files);
  toast('正在比对已备份的 '+list.length+' 个文件…', 30000);
  var meta=list.map(function(f){ return {name:f.name, size:f.size} });
  postJson('/api/exists', {dir:base, items:meta}, function(d){
    if(!d || !d.ok){ toast((d&&d.error)||'比对失败'); return }
    var items=[], skipped=0;
    list.forEach(function(f,i){
      if(d.exists[i]) skipped++;
      else items.push({file:f, dir:base, mk:(ROLE==='guest')});
    });
    if(!items.length){ toast('全部已备份，无需重复上传（'+skipped+' 个）'); return }
    toast('跳过已传 '+skipped+' 个，开始备份 '+items.length+' 个');
    startUpload(items);
  });
}
themeLabel();
function goShare(){
  if(ROLE === 'guest'){ toast('只有管理员可以分享'); closeDrawer(); return }
  closeDrawer(); setNav('share'); homeUsageShow(false);
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  $('crumb').innerHTML = '<span class="dtitle2">分享网址</span>';
  $('grid').style.display='none'; $('info').style.display='none';
  $('devpage').classList.remove('on'); document.body.classList.remove('ondev');
  $('aboutpage').classList.remove('on');
  $('secpage').classList.remove('on');
  $('msgpage').classList.remove('on'); $('chatpage').classList.remove('on');
  $('sharepage').classList.add('on');
  // 用 origin 构造，绝不带 ?k= 口令
  $('share-lan').value = location.origin + '/';
  var qr = $('share-qr');
  if(qr && !qr.dataset.done){
    qr.dataset.done = '1';
    qr.onerror = function(){ qr.style.display='none'; $('share-qrnote').textContent = '二维码生成不了（缺少 segno 组件，在电脑上执行 python\\python.exe -m pip install segno）。' };
    qr.src = u('/api/qr?quiet=1&text=' + encodeURIComponent(location.origin + '/'));
    qr.style.display = 'block';
  }
  $('share-pub').value = '';
  $('share-pubnote').textContent = '正在读取…';
  loadShareInfo();
}
function loadShareInfo(){
  fetch(u('/api/share_info?quiet=1')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ $('share-pubnote').textContent = (d&&d.error)||'读取失败'; return }
    var inp=$('share-pub');
    inp.value = d.public ? (d.public + '/') : '';
    $('share-pubnote').innerHTML = d.public
      ? '当前公网入口，复制前确认地址是最新的。'
      : '<span class="warn">公网隧道未开启</span>，双击 程序\\启动公网访问.cmd 后再刷新。';
  }).catch(function(){ $('share-pubnote').textContent = '网络错误' });
}
function copyShare(which){
  var el = $(which==='pub' ? 'share-pub' : 'share-lan');
  var val = el.value;
  if(!val){ toast('还没有可复制的地址'); return }
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(val).then(function(){ toast('网址已复制（不含口令）') },
      function(){ fallbackCopy(el, val) });
  } else fallbackCopy(el, val);
}
function fallbackCopy(el, val){
  try{ el.select(); el.setSelectionRange(0, val.length); document.execCommand('copy'); toast('网址已复制（不含口令）') }
  catch(e){ toast('请长按输入框手动复制') }
}
function homeUsageShow(on){ var h=$('homeusage'); if(h) h.style.display=on?'':'none' }
function goFiles(){
  closeDrawer(); setNav('files'); homeUsageShow(true);
  $('devpage').classList.remove('on');
  $('secpage').classList.remove('on');
  $('sharepage').classList.remove('on'); $('toolpage').classList.remove('on');
  $('aboutpage').classList.remove('on');
  $('msgpage').classList.remove('on'); $('chatpage').classList.remove('on');
  document.body.classList.remove('ondev');
  $('grid').style.display='';
  $('info').style.display='';
  if(crumbCache){ $('crumb').innerHTML = crumbCache }
}
function goDevices(){
  if(ROLE === 'guest'){ toast('访客没有管理权限'); closeDrawer(); return }
  closeDrawer(); setNav('devices'); homeUsageShow(false);
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  $('crumb').innerHTML = '<span class="dtitle2">设备</span>';
  $('grid').style.display='none';
  $('info').style.display='none';
  $('sharepage').classList.remove('on'); $('toolpage').classList.remove('on');
  $('aboutpage').classList.remove('on');
  $('secpage').classList.remove('on');
  $('msgpage').classList.remove('on'); $('chatpage').classList.remove('on');
  $('devpage').classList.add('on');
  document.body.classList.add('ondev');
  loadDevs(); loadBans(); loadGroups(); loadNotes();
}
function goSecurity(){
  if(ROLE === 'guest'){ toast('访客没有管理权限'); closeDrawer(); return }
  closeDrawer(); setNav('security'); homeUsageShow(false);
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  $('crumb').innerHTML = '<span class="dtitle2">后台设置</span>';
  $('grid').style.display='none';
  $('info').style.display='none';
  $('devpage').classList.remove('on');
  $('sharepage').classList.remove('on'); $('toolpage').classList.remove('on');
  $('aboutpage').classList.remove('on');
  $('msgpage').classList.remove('on'); $('chatpage').classList.remove('on');
  $('secpage').classList.add('on');
  document.body.classList.add('ondev');
  loadStrict(); loadSettings();
}
function loadUsage(){
  var box=document.getElementById('homeusage'); if(!box || ROLE==='guest') return;
  fetch(u('/api/usage?quiet=1')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ box.innerHTML=''; return }
    var pct = d.disk ? Math.round((d.disk - d.free) / d.disk * 100) : 0;
    if(pct < 0) pct = 0; if(pct > 100) pct = 100;
    var open = box.dataset.open === '1';
    var h='<div class="utop"><span>存储空间</span><b>'+esc(d.total_h)+'</b>'
      + '<span class="ubar"><i style="width:'+pct+'%"></i></span>'
      + '<span>磁盘剩余 '+esc(d.free_h)+' · 已用 '+pct+'%</span>'
      + '<button class="utoggle" onclick="toggleUsageDetail()">'+(open?'收起明细':'查看明细')+'</button></div>';
    if(open){
      h+='<div class="udetail">';
      if(!d.items.length) h+='<div>共享目录是空的</div>';
      else {
        var max=1;
        d.items.forEach(function(x){ if(x.size > max) max=x.size });
        d.items.forEach(function(x){
          var w=Math.max(2, Math.round(x.size/max*100));
          h+='<div class="uitem"><span class="un" title="'+esc(x.name)+'">'+esc(x.name)+'</span>'
            + '<span class="ub"><i style="width:'+w+'%"></i></span>'
            + '<span class="us">'+esc(x.size_h)+'</span></div>';
        });
      }
      h+='</div>';
    }
    box.innerHTML=h;
  }).catch(function(){ box.innerHTML='' });
}
function toggleUsageDetail(){
  var b=$('homeusage'); if(!b) return;
  b.dataset.open = b.dataset.open==='1' ? '0' : '1';
  loadUsage();
}
// v6.13：口令类参数走 JSON 请求体，不再拼进网址
function postJson(url, obj, cb, errcb){
  fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(obj||{})})
    .then(function(r){ if(r.status===401||r.status===429){ location.href='/'; return null } return r.json() })
    .then(function(d){ if(d) cb(d) })
    .catch(errcb || function(){ toast('网络错误') });
}
function inLock(p){ return !!LOCKDIR && (p === LOCKDIR || p.indexOf(LOCKDIR + '/') === 0) }
function enterLock(after){
  var pw = prompt('私人空间已上锁，请输入口令码：', '');
  if(pw === null || pw === '') return;
  postJson('/api/unlock', {pw: pw}, function(x){
    if(x.ok){ toast('已解锁，闲置 ' + Math.round((x.idle_sec||300)/60) + ' 分钟或离开后自动上锁'); if(after) after() }
    else { toast((x && x.error) || '口令码不对') }
  });
}
function openAdminArea(){
  closeDrawer();
  if(ROLE === 'guest'){ toast('只有管理员可以进入'); return }
  if(!LOCKDIR){ toast('保险箱未启用（缺少 lock.json）'); return }
  fetch(u('/api/list?path='+q(LOCKDIR))).then(function(r){ return r.json() }).then(function(d){
    if(d && d.ok){ goFiles(); load(LOCKDIR); return }
    if(d && d.locked){ enterLock(function(){ goFiles(); load(LOCKDIR) }); return }
    toast((d && d.error) || '打不开管理员配置');
  }).catch(function(){ toast('网络错误') });
}
function showDevices(){ goDevices() }
function showSMB(){
  if(ROLE === 'guest'){ toast('只有管理员可以查看'); return }
  closeDrawer();
  var body = $('devbody');
  document.querySelector('#devmodal .dhead b').textContent = 'SMB 共享';
  body.innerHTML = '<div class="sharecard" style="margin:12px 0;border:0;padding:0">'
    + '<h3>SMB 共享（445 端口）</h3>'
    + '<div class="sub">手机文件管理器通过「服务器消息块」协议访问共享目录。开关与改密码都需要在电脑上点一下 UAC 确认框。</div>'
    + '<div class="note" style="border-top:0;padding-top:0">'
    + '<div id="smb-switch-box" style="display:flex;align-items:center;justify-content:space-between;margin:8px 0">'
    +   '<span>共享状态：<b id="smb-state">检测中…</b></span>'
    +   '<button id="smb-toggle" class="pri" onclick="smbToggle()" disabled>…</button>'
    + '</div>'
    + '<div id="smb-detail" style="color:var(--sub);font-size:12px;margin-bottom:10px"></div>'
    + '<hr style="border:0;border-top:1px solid var(--line);margin:10px 0">'
    + '<div style="font-weight:500;margin-bottom:6px">账号密码</div>'
    + '<div style="color:var(--sub);font-size:12px;margin-bottom:8px">账号固定为 <b id="smb-acct">'+'</b>，下面改的是它的登录密码（手机文件管理器填这个账号 + 密码）。</div>'
    + '<div class="setrow"><input id="smb-pw" type="password" placeholder="新密码（建议 8 位以上）" autocomplete="new-password"><button onclick="smbSetPw()">改密码</button></div>'
    + '<div id="smb-tip" style="color:var(--sub);font-size:12px;margin-top:8px"></div>'
    + '</div></div>';
  $('devmodal').classList.add('on');
  smbLoad();
}
function smbLoad(){
  fetch(u('/api/smb_status?quiet=1')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ $('smb-state').textContent = '读取失败'; $('smb-detail').textContent = (d&&d.error)||''; return }
    $('smb-acct').textContent = d.account_name || '';
    $('smb-state').textContent = d.share ? '已开启' : '已关闭';
    $('smb-state').style.color = d.share ? 'var(--accent)' : 'var(--danger)';
    $('smb-detail').textContent = d.share ? ('共享名「'+d.name+'」 → '+(d.path||'')) : '当前未开启 SMB 共享。';
    var b = $('smb-toggle');
    b.textContent = d.share ? '关闭共享' : '开启共享';
    b.disabled = false;
  }).catch(function(){ $('smb-state').textContent = '网络错误'; });
}
function smbToggle(){
  var cur = $('smb-state').textContent;
  var turnOff = (cur === '已开启');
  if(!confirm(turnOff ? '确定要关闭 SMB 共享吗？关闭后手机文件管理器将无法访问。' : '确定要开启 SMB 共享吗？')) return;
  toast('请在电脑上弹出的确认框点「是」…', 3000);
  var b = $('smb-toggle'); b.disabled = true;
  fetch(u('/api/smb_set?action='+(turnOff?'off':'on')), {method:'POST'}).then(function(r){ return r.json() }).then(function(d){
    if(!d){ return }
    if(d.ok){ toast(turnOff ? 'SMB 共享已关闭' : 'SMB 共享已开启（仅 '+($('smb-acct').textContent||'专用账号')+' 可访问）'); }
    else { toast('没有成功：'+(d.error||'未知错误'), 4000); }
  }).catch(function(){ toast('网络错误') }).then(function(){ smbLoad() });
}
function smbSetPw(){
  var pw = ($('smb-pw').value||'').trim();
  if(!pw){ toast('请输入新密码'); return }
  if(pw.length < 6){ toast('密码太短，建议 8 位以上'); return }
  if(!confirm('确定要把 SMB 账号的密码改成新密码吗？')) return;
  toast('请在电脑上弹出的确认框点「是」…', 3000);
  postJson('/api/smb_set', {action: 'setpw', password: pw}, function(d){
    if(!d){ return }
    if(d.ok){ toast('SMB 账号密码已改，手机文件管理器请用新密码登录'); $('smb-pw').value=''; }
    else { toast('没有成功：'+(d.error||'未知错误'), 4000); }
  });
}
function closeDev(){ $('devmodal').classList.remove('on') }
function goAbout(){
  closeDrawer(); setNav('about'); homeUsageShow(false);
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  $('crumb').innerHTML = '<span class="dtitle2">版本更新</span>';
  $('grid').style.display='none'; $('info').style.display='none';
  $('devpage').classList.remove('on'); document.body.classList.remove('ondev');
  $('sharepage').classList.remove('on'); $('toolpage').classList.remove('on');
  $('secpage').classList.remove('on');
  $('msgpage').classList.remove('on'); $('chatpage').classList.remove('on');
  $('aboutpage').classList.add('on');
}
function loadSettings(){
  fetch(u('/api/settings?quiet=1')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ toast((d&&d.error)||'读取设置失败'); return }
    $('set-ban-cur').textContent = d.maxfails + ' 次 / ' + d.locksec + ' 秒';
    $('set-ban').placeholder = '次数 秒数（当前 ' + d.maxfails + ' ' + d.locksec + '）';
  }).catch(function(){ toast('网络错误') });
}
// v6.15：强随机口令生成 + 一键复制（局域网 http 下 clipboard API 不可用时自动回退）
function genPwd(id){
  var el=$(id); if(!el) return;
  // 去掉易混淆的 O/0、I/1/l；符号只保留对网址和配置文件都安全的
  var chars='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789-_.@*~';
  var n=16, out='', buf=new Uint32Array(n);
  if(window.crypto && crypto.getRandomValues) crypto.getRandomValues(buf);
  else for(var i=0;i<n;i++) buf[i]=Math.floor(Math.random()*0xffffffff);
  for(var i=0;i<n;i++) out += chars.charAt(buf[i] % chars.length);
  el.value=out; el.type='text';   // 生成后明文显示，方便核对/复制
  try{ el.focus(); el.select() }catch(e){}
  toast('已生成 16 位随机口令，记得复制或保存');
}
function copyPwd(id){
  var el=$(id); if(!el) return;
  var v=el.value;
  if(!v){ toast('输入框是空的，先生成或输入口令'); return }
  var done=false;
  function ok(){ if(done) return; done=true; toast('已复制到剪贴板') }
  function bad(){ if(done) return; done=true; fallbackCopyPwd(v) }
  // 局域网 http 下 clipboard API 可能一直挂着不回调，给它 800ms，超时就走兼容方案
  if(window.isSecureContext && navigator.clipboard && navigator.clipboard.writeText){
    try{ navigator.clipboard.writeText(v).then(ok, bad) }catch(e){ bad() }
    setTimeout(bad, 800);
  } else bad();
}
function fallbackCopyPwd(v){
  try{
    var ta=document.createElement('textarea');
    ta.value=v; ta.style.position='fixed'; ta.style.left='-9999px';
    document.body.appendChild(ta); ta.focus(); ta.select();
    var ok=document.execCommand('copy');
    document.body.removeChild(ta);
    toast(ok ? '已复制到剪贴板' : '复制失败，请长按选中手动复制');
  }catch(e){ toast('复制失败，请长按选中手动复制') }
}
function saveSet(field){
  var val, confirm='';
  if(field==='口令码'){ val=$('set-token').value; confirm=$('set-confirm-token').value }
  else if(field==='封禁'){ val=$('set-ban').value }
  if(field!=='封禁' && !val){ toast('请输入新内容'); return }
  if(field==='封禁' && !val){ toast('请输入 次数 秒数，例如 5 1000'); return }
  if(field==='口令码' && !confirm){ toast('请输入当前管理员口令码确认'); return }
  postJson('/api/settings_set', {field: field, value: val, confirm: confirm}, function(d){
    if(d && d.ok){
      toast(d.changed==='封禁' ? '封禁策略已更新' : '口令码已更新，请重新登录');
      $('set-token').value=''; $('set-token').type='password'; $('set-confirm-token').value='';
      $('set-ban').value='';
      loadSettings();
      if(d.changed==='口令码'){ location.href='/' }
    } else { toast((d&&d.error)||'修改失败') }
  });
}
function loadBans(){
  if(ROLE === 'guest') return;
  var box=document.getElementById('banlist'); if(!box) return;
  fetch(u('/api/ban_list')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ box.innerHTML='<div class="dempty">读取失败</div>'; return }
    var list = d.bans || [];
    if(!list.length){ box.innerHTML='<div class="dempty">当前没有被封禁的 IP</div>'; return }
    var h='';
    list.forEach(function(x){
      var remain = x.remain > 0 ? ('还剩 '+x.remain+' 秒') : '已过期';
      h+='<div class="devcard"><div class="dn"><b>'+esc(x.ip)+'</b><span class="badge no">封禁中</span></div>'
       + '<div class="lines">输错 '+x.n+' 次 · '+remain+'</div>'
       + '<div class="acts"><button class="pri" onclick="banSet(\''+esc(x.ip)+'\',\'unban\')">解封</button></div></div>';
    });
    box.innerHTML=h;
  }).catch(function(){ box.innerHTML='<div class="dempty">网络错误</div>' });
}
function banAdd(){
  var ip = ($('ban-ip').value||'').trim();
  if(!ip){ toast('请输入要封禁的 IP 地址'); return }
  if(!/^[0-9a-fA-F.:]+$/.test(ip)){ toast('IP 格式不对'); return }
  fetch(u('/api/ban_set?action=ban&ip='+encodeURIComponent(ip)), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){
      toast(d&&d.ok ? '已封禁 '+ip : ((d&&d.error)||'操作失败'));
      if(d && d.ok){ $('ban-ip').value=''; loadBans(); }
    }).catch(function(){ toast('网络错误') });
}
function banSet(ip, act){
  fetch(u('/api/ban_set?action='+act+'&ip='+encodeURIComponent(ip)), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){
      toast(d&&d.ok ? (act==='unban'?'已解封':'操作完成') : ((d&&d.error)||'操作失败'));
      loadBans();
    }).catch(function(){ toast('网络错误') });
}
// v6.14：每 20 秒看一次有没有新的删除申请 / 访客新上传，更新侧边栏角标
// （弹窗提示已由实时通知负责；只有长连接断了才退回用 toast 提醒）
var lastDelBadge = -1, lastUpBadge = -1;
function loadBadge(){
  if(ROLE === 'guest') return;
  fetch(u('/api/badge?quiet=1')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok) return;
    var del = d.del || 0, up = d.up || 0;
    var el = $('navmsg');
    if(el) el.textContent = del ? ('通知 · '+del) : '通知';
    var f = $('navfiles');
    if(f) f.textContent = up ? ('文件 · 新上传 '+up) : '文件';
    if(!evtOnline){
      if(lastDelBadge === 0 && del > 0) toast('有新的删除申请待审批', 3500);
      if(lastUpBadge === 0 && up > 0) toast('访客上传了 '+up+' 个新文件，在「'+GUESTUP+'」里', 3500);
    }
    lastDelBadge = del; lastUpBadge = up;
  }).catch(function(){});
}
function loadDelReqs(){
  if(ROLE === 'guest') return;
  var box=document.getElementById('delreqbox'); if(!box) return;
  fetch(u('/api/del_req_list')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ box.innerHTML=''; return }
    if(!d.pending.length){ box.innerHTML='<div class="dempty">当前没有待处理的删除申请</div>'; return }
    var h='<div class="dsec">删除申请（'+d.pending.length+'）</div>';
    d.pending.forEach(function(x){
      h+='<div class="devcard"><div class="dn"><b>'+esc(x.name)+'</b><span class="badge">待同意</span></div>'
       + '<div class="lines">'+esc(x.path)+'<br>来自 <i>'+esc(x.dev||'')+'</i>（'+esc(x.ip||'')+'） · '+fmtTs(x.time)+'</div>'
       + '<div class="acts"><button class="pri" onclick="delReqSet(\''+x.id+'\',\'approve\')">同意删除</button>'
       + '<button class="danger" onclick="delReqSet(\''+x.id+'\',\'reject\')">拒绝</button></div></div>';
    });
    box.innerHTML=h;
  }).catch(function(){});
}
function delReqSet(id, act){
  if(act==='approve' && !confirm('同意后这个文件会移到回收站（还能恢复），是否继续？')) return;
  fetch(u('/api/del_req_set?id='+id+'&action='+act), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){
      toast(d&&d.ok ? (act==='approve'?'已删除，可在回收站恢复':'已拒绝') : ((d&&d.error)||'操作失败'));
      loadDelReqs(); loadBadge(); load(cur);
    }).catch(function(){ toast('网络错误') });
}
function stateBadge(s){
  if(s==='approved') return '<span class="badge ok">已允许</span>';
  if(s==='denied') return '<span class="badge no">已拒绝</span>';
  if(s==='pending') return '<span class="badge">待批准</span>';
  return '<span class="badge">已记录</span>';
}
function devCard(x){
  var title = x.note ? x.note : x.name;
  var parts=[];
  if(x.model) parts.push('机型 <i>'+esc(x.model)+'</i>');
  if(x.os) parts.push('系统 <i>'+esc(x.os)+'</i>');
  if(x.browser) parts.push('浏览器 <i>'+esc(x.browser)+'</i>');
  var route = x.via==='tunnel' ? '公网隧道' : '局域网';
  var h='<div class="devcard"><div class="dn"><b>'+esc(title)+'</b>'+stateBadge(x.state)
    +(x.pinned?'<span class="badge ok">已固定</span>':'')+'</div>';
  h+='<div class="lines">IP <i>'+esc(x.ip||'—')+'</i>（'+route+'）<br>';
  if(parts.length) h+=parts.join(' · ')+'<br>';
  if(x.pinned && x.code) h+='设备码 <i>'+esc(x.code)+'</i>（换网络后可在等待页输入）<br>';
  h+='最近 <i>'+fmtTs(x.last)+'</i></div>';
  h+='<div class="acts"><button onclick="devNote(\''+x.id+'\')">备注</button>';
  h+='<button onclick="devPin(\''+x.id+'\','+(x.pinned?0:1)+')">'+(x.pinned?'取消固定':'固定设备')+'</button>';
  if(x.state!=='approved') h+='<button class="pri" onclick="devSet(\''+x.id+'\',\'approve\')">允许</button>';
  if(x.state!=='denied') h+='<button onclick="devSet(\''+x.id+'\',\'deny\')">拒绝</button>';
  h+='<button class="danger" onclick="devSet(\''+x.id+'\',\'remove\')">移除</button></div></div>';
  return h;
}
function devNote(id){
  var x = devData.filter(function(v){ return v.id===id })[0] || {};
  var n = prompt('给这台设备起个备注（便于分辨谁是谁），留空表示清除：', x.note||'');
  if(n===null) return;
  fetch(u('/api/dev_set?id='+id+'&action=note&note='+encodeURIComponent(n.trim())), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){ toast(d&&d.ok?'备注已保存':((d&&d.error)||'保存失败')); loadDevs() })
    .catch(function(){ toast('网络错误') });
}
function devPin(id,on){
  var tip = on ? '固定后，这台设备换 IP / 换入口也能自动认出，不用再批准。继续？'
               : '取消固定后，这台设备换 IP 需要重新批准。继续？';
  if(!confirm(tip)) return;
  fetch(u('/api/dev_pin?id='+id+'&action='+(on?'pin':'unpin')), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){
      if(d && d.ok && d.code) toast('已固定，设备码 '+d.code+'，请记下来给这台设备用',4000);
      else toast(d&&d.ok?'已取消固定':((d&&d.error)||'操作失败'));
      loadDevs();
    }).catch(function(){ toast('网络错误') });
}
function loadStrict(){
  var sr=document.getElementById('strictrow'); if(!sr || ROLE==='guest') return;
  fetch(u('/api/dev_list')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok) return;
    sr.innerHTML='<span>严格模式：新设备必须经你批准（仅电脑本机可切换）</span>'
      + '<button onclick="setStrict('+(d.strict?0:1)+')">'
      + (d.strict?'已开启 · 点此关闭':'已关闭 · 点此开启')+'</button>';
  }).catch(function(){});
}
function setStrict(on){
  fetch(u('/api/dev_strict?on='+(on?1:0)), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){
      toast(d&&d.ok ? (d.strict?'已开启严格模式':'已关闭严格模式') : ((d&&d.error)||'操作失败'));
      loadStrict();
    }).catch(function(){ toast('网络错误') });
}
function loadDevs(){
  if(ROLE === 'guest') return;
  fetch(u('/api/dev_list')).then(function(r){ return r.json() }).then(function(d){
    if(!d || !d.ok){ toast((d&&d.error)||'读取失败'); return }
    devData = d.devs || [];
    var pend=devData.filter(function(x){ return x.state==='pending' });
    var rest=devData.filter(function(x){ return x.state!=='pending' });
    var box=document.getElementById('devlist'); if(!box) return;
    var h='<div class="dsec">待批准（'+pend.length+'）</div>';
    h+= pend.length ? pend.map(devCard).join('') : '<div class="dempty">没有待批准的设备</div>';
    h+='<div class="dsec">设备记录（'+rest.length+'）</div>';
    h+= rest.length ? rest.map(devCard).join('') : '<div class="dempty">还没有其他设备访问过</div>';
    box.innerHTML=h;
    renderGrpManage();
  }).catch(function(){ toast('网络错误') });
}
function devSet(id, act){
  fetch(u('/api/dev_set?id='+id+'&action='+act), {method:'POST'})
    .then(function(r){ return r.json() })
    .then(function(d){
      var m={approve:'已允许', deny:'已拒绝', remove:'已移除'};
      toast(d&&d.ok ? m[act] : ((d&&d.error)||'操作失败'));
      loadDevs(); loadBadge();
    }).catch(function(){ toast('网络错误') });
}
// ================= v6.14 实时通知 + 消息 =================
// 页面开着时挂一条长连接（/api/events），服务端有动态就推过来：右下角弹窗 + 可选提示音；
// 页面切到后台且授权过系统通知时，再发一条系统通知。断线自动重连并补发漏掉的。
var evtSrc = null, evtOnline = false, lastSeq = 0, noteList = [], noteSrv = [];
var msgData = [], msgUnread = 0, myMsgIds = [], devRefreshT = null, myDev = '', groupData = [];
try { myMsgIds = JSON.parse(sessionStorage.getItem('psmymsg') || '[]') || [] } catch (e) {}
var AC = null;
function lsGet(k, d){ try { var v = localStorage.getItem(k); return v === null ? d : v } catch (e) { return d } }
function lsSet(k, v){ try { localStorage.setItem(k, v) } catch (e) {} }
function soundOn(){ return lsGet('pssound', '1') !== '0' }
function getJson(url, cb, errcb){
  fetch(u(url)).then(function(r){ return r.json() }).then(cb).catch(errcb || function(){});
}

function evtConnect(){
  if(!window.EventSource) return;
  var first = true;
  try { evtSrc = new EventSource(u('/api/events?quiet=1&since=now')) } catch (e) { return }
  evtSrc.onopen = function(){ evtOnline = true };
  evtSrc.onerror = function(){ evtOnline = false };
  evtSrc.addEventListener('hello', function(e){
    evtOnline = true;
    var hi; try { hi = JSON.parse(e.data).hi } catch (x) { return }
    if(first){ first = false; lastSeq = hi; return }
    if(hi < lastSeq){ lastSeq = hi; return }          // 服务重启过，序号从头开始
    if(hi > lastSeq){                                 // 断线期间漏掉的：补取一次（重连补发与这里二选一命中，按序号去重）
      getJson('/api/notify_log?quiet=1&since=' + lastSeq, function(d){
        (d && d.items || []).reverse().forEach(handleEvt);
      });
    }
  });
  evtSrc.onmessage = function(e){ try { handleEvt(JSON.parse(e.data)) } catch (err) {} };
}

function handleEvt(d){
  if(!d || !d.seq || d.seq <= lastSeq) return;
  lastSeq = d.seq;
  var groupChat = isGroupChatEvent(d);
  if(!groupChat){                                  // 群聊消息不进通知记录
    noteList.unshift(d);
    if(noteList.length > 60) noteList.pop();
  }
  var live = (Date.now() / 1000 - (d.t || 0)) < 90;    // 补取回来的旧动态只记账，不再吵人
  if(d.k === 'msg'){
    if(msgData.filter(function(m){ return m.id === d.data.id })[0] === undefined) msgData.push(d.data);
    if(view === 'chat' && !document.hidden){
      lsSet('psmsgread', String((d.data.t || 0) + 1)); msgUnread = 0;
      renderMsgs();
    } else {
      msgUnread++;
    }
    updateMsgBadge();
    if(groupChat) return;                           // 只在群聊里显示，不弹窗不响铃
  }
  if(d.k === 'gup' || d.k === 'delreq' || d.k === 'devreq' || d.k === 'devnew') loadBadge();
  if(d.k === 'gup' && view === 'files' && cur === GUESTUP && !lastKw) load(cur);
  if(view === 'devices' && (d.k === 'devreq' || d.k === 'devnew')){
    clearTimeout(devRefreshT);
    devRefreshT = setTimeout(function(){ loadDelReqs(); loadDevs() }, 600);
  }
  if(view === 'notice'){ renderNotes(); loadDelReqs(); }
  if(d.k === 'msgdel'){
    if(view === 'chat') reloadAfterDel();
    return;  // 清理事件不弹窗、不提示音
  }
  if(d.k === 'devrm' || d.k === 'devno'){ location.href = '/'; return }
  if(d.k === 'delok' && view === 'files' && !lastKw) load(cur);
  if(!live) return;
  popup(d);
  beep(d.lv);
  sysNotify(d);
}

var NOTE_SRC = {gup:'访客上传', oup:'我的设备', devreq:'设备授权', devnew:'新设备', delreq:'删除申请',
                delok:'审批结果', delno:'审批结果', devok:'设备授权', devrm:'设备授权', devno:'设备授权',
                devmatch:'固定设备', ban:'封禁', pwfail:'口令', msg:'消息'};
function popup(d){
  var box = $('notify'); if(!box) return;
  if(d.k === 'gup' || d.k === 'oup'){
    // 连着传好几个文件：合并到同一个弹窗里，不刷屏
    var old = box.querySelector('.note[data-k="' + d.k + '"]:not(.out)');
    if(old){
      old._n = (old._n || 1) + 1; old._d = d;
      old.querySelector('.nb').textContent = '共 ' + old._n + ' 个，最新：' + (d.body || '');
      noteArm(old, d.k);
      return;
    }
  }
  var el = document.createElement('div');
  el.className = 'note lv-' + (d.lv || 'info');
  el.dataset.k = d.k;
  el.innerHTML = '<b class="nt"></b><span class="nb"></span><span class="nm"></span><button class="nx" aria-label="关闭">✕</button>';
  el.querySelector('.nt').textContent = d.title || '';
  el.querySelector('.nb').textContent = d.body || '';
  var src = NOTE_SRC[d.k] || '通知';
  if(d.k === 'msg'){
    src = (d.data && d.data.frm === 'guest') ? '访客' : (ROLE === 'guest' ? '管理员' : (d.data && d.data.to ? '回复' : '群发'));
  }
  el.querySelector('.nm').textContent = src + ' · ' + hm();
  el._d = d;
  el.onclick = function(ev){ if(ev.target.classList.contains('nx')) return; noteDone(el); noteAct(el._d) };
  el.querySelector('.nx').onclick = function(ev){ ev.stopPropagation(); noteDone(el) };
  box.appendChild(el);
  while(box.children.length > 4) box.removeChild(box.firstChild);
  noteArm(el, d.k);
}
function noteArm(el, k){
  clearTimeout(el._to);
  el._to = setTimeout(noteDone, k === 'msg' ? 9000 : 6000, el);
}
function noteDone(el){
  clearTimeout(el._to);
  el.classList.add('out');
  setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el) }, 260);
}
function hm(t){
  var d = new Date((t || Date.now() / 1000) * 1000);
  return ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
}
function noteAct(d){
  var x = d.data || {};
  try{
    if(d.k === 'delreq'){ if(ROLE !== 'guest') goNotice(); return }
    if(d.k === 'devreq' || d.k === 'ban' || d.k === 'pwfail' || d.k === 'devnew' || d.k === 'devmatch'){ if(ROLE !== 'guest') goDevices(); return }
    if(d.k === 'gup'){ goFiles(); load(GUESTUP); return }
    if(d.k === 'oup'){ openSent(x); return }
    if(d.k === 'msg'){ goChat(x.dev || '', x.id); return }
    if(d.k === 'devok'){ location.href = '/'; return }
    if(d.k === 'delok' || d.k === 'delno'){ goFiles(); load(cur); return }
  }catch(e){}
}
// 「我的另一台设备传来了文件」：点弹窗直接打开这个文件（在私人空间里则先进管理员配置）
function openSent(x){
  if(!x || !x.path){ goFiles(); return }
  if(inLock(x.dir || x.path)){ openAdminArea(); return }
  goFiles();
  getJson('/api/list?path=' + q(x.dir || ''), function(d){
    if(d && d.ok){
      var e = d.entries.filter(function(v){ return v.path === x.path })[0];
      if(e){ preview(e); return }
    }
    load(x.dir || '');
  }, function(){ load(x.dir || '') });
}

// 提示音（很轻的两声；在「消息」页可关）
function initAC(){
  try{
    if(!AC){ AC = new (window.AudioContext || window.webkitAudioContext)() }
    if(AC.state === 'suspended') AC.resume();
  }catch(e){}
}
document.addEventListener('pointerdown', initAC, {once:true});
function beep(lv){
  if(!soundOn()) return;
  try{
    initAC();
    if(!AC || AC.state !== 'running') return;
    var t = AC.currentTime, f = (lv === 'danger') ? 620 : 880;
    [[f, 0], [f * 1.25, 0.13]].forEach(function(p){
      var o = AC.createOscillator(), g = AC.createGain();
      o.type = 'sine'; o.frequency.value = p[0];
      g.gain.setValueAtTime(0.0001, t + p[1]);
      g.gain.exponentialRampToValueAtTime(0.14, t + p[1] + 0.015);
      g.gain.exponentialRampToValueAtTime(0.0001, t + p[1] + 0.24);
      o.connect(g); g.connect(AC.destination);
      o.start(t + p[1]); o.stop(t + p[1] + 0.26);
    });
  }catch(e){}
}
// 页面在后台时发系统通知（需要 https + 用户点过「开启系统通知」）
function sysNotify(d){
  try{
    if(!document.hidden || !window.isSecureContext || !('Notification' in window)) return;
    if(Notification.permission !== 'granted') return;
    var n = new Notification(d.title || '手机互传', {body: d.body || '', tag: 'ps-' + d.k, renotify: true});
    n.onclick = function(){ window.focus(); n.close(); noteAct(d) };
  }catch(e){}
}

// ---------- v7.4：「通知」只放系统消息；「群聊」放文字/群消息 ----------
function isMyMsg(m){ return myMsgIds.indexOf(m.id) >= 0 }
function updateMsgBadge(){
  var el = $('navchat'); if(el) el.textContent = msgUnread ? ('群聊 · ' + msgUnread) : '群聊';
}
function goNotice(){
  closeDrawer();
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  setNav('notice'); homeUsageShow(false);
  $('crumb').innerHTML = '<span class="dtitle2">通知</span>';
  $('grid').style.display='none'; $('info').style.display='none';
  $('devpage').classList.remove('on'); $('sharepage').classList.remove('on'); $('toolpage').classList.remove('on'); $('aboutpage').classList.remove('on');
  $('secpage').classList.remove('on'); $('chatpage').classList.remove('on');
  $('msgpage').classList.add('on');
  document.body.classList.add('ondev');
  loadDelReqs(); loadNotes(); renderNotes();
}
function goChat(dev, hl){
  closeDrawer();
  if(view === 'files') crumbCache = $('crumb').innerHTML;
  setNav('chat'); homeUsageShow(false);
  $('crumb').innerHTML = '<span class="dtitle2">群聊</span>';
  $('grid').style.display='none'; $('info').style.display='none';
  $('devpage').classList.remove('on'); $('sharepage').classList.remove('on'); $('toolpage').classList.remove('on'); $('aboutpage').classList.remove('on');
  $('secpage').classList.remove('on'); $('msgpage').classList.remove('on');
  $('chatpage').classList.add('on');
  document.body.classList.add('ondev');
  var sel = $('msg-to');
  if(sel) sel.style.display = '';
  loadMsgs(function(){
    if(ROLE !== 'guest' && dev && sel){ sel.value = dev; msgTargetTip() }
    renderMsgs(hl);
    msgMarkRead();
    syncMsgTools();
    if(hl){ var e = $('m' + hl); if(e && e.scrollIntoView) e.scrollIntoView({block:'center'}) }
  });
  if(ROLE !== 'guest') loadDevs();   // 群成员候选来自「已固定并备注」的设备
  loadGroups();
}
function goMsg(dev, hl){ goChat(dev, hl) }  // 兼容旧链接和旧调用
function grpName(gid){ for(var i=0;i<groupData.length;i++) if(groupData[i].id===gid) return groupData[i].name; return '群组' }
function grpDir(gid){ for(var i=0;i<groupData.length;i++) if(groupData[i].id===gid) return groupData[i].dir; return '' }
function myGroups(){
  return groupData.filter(function(g){
    return ROLE !== 'guest' || (g.members||[]).some(function(m){ return m.id === myDev })
  });
}
function loadGroups(cb){
  getJson('/api/group_list?quiet=1', function(d){
    if(!d || !d.ok){ if(cb) cb(); return }
    groupData = d.groups || [];
    if(d.mydev) myDev = d.mydev;
    if(window._msgTab === undefined) window._msgTab = lsGet('psmsgtab', '');
    renderGrpManage(); renderGrpPick(); syncMsgAreas(); msgTargets();
    if(view === 'chat') renderMsgs();
    if(cb) cb();
  }, cb);
}
function syncMsgAreas(){
  // v6.22：消息区已合并且用顶部标签切换，这里只保证当前标签有效
  var t = msgTab(), ok = (t==='' || (t==='me' && ROLE!=='guest') || (t.charAt(0)==='g' && myGroups().some(function(g){ return 'g'+g.id===t })));
  if(!ok) window._msgTab = '';
}
function grpRename(gid){
  if(ROLE === 'guest') return;
  var g = groupData.filter(function(x){ return x.id===gid })[0]; if(!g) return;
  var n = prompt('给群组改名：', g.name);
  if(n === null) return;
  n = (n||'').trim().slice(0,24);
  if(!n){ toast('组名不能为空'); return }
  postJson('/api/group_rename', {id:gid, name:n}, function(d){
    if(!d||!d.ok){ toast((d&&d.error)||'改名失败'); return }
    toast('已改名为「'+n+'」'); loadGroups(function(){ renderMsgs() });
  });
}
function renderGrpManage(){
  var box=$('grp-manage-list'); if(!box || ROLE==='guest') return;
  var cand=(window.devData||[]).filter(function(x){ return x.pinned && x.note });
  var h='';
  if(!groupData.length) h='<div class="dempty">还没有分组</div>';
  groupData.forEach(function(g){
    h+='<div class="gcard"><div class="gt"><span>'+esc(g.name)+'（'+g.count+'/'+g.max+'）</span>'
      +'<button onclick="grpRename(\''+g.id+'\')">改名</button>'
      +'<button class="danger" onclick="grpDel(\''+g.id+'\')">解散</button></div>';
    var chips=(g.members||[]).length ? g.members.map(function(m){
      return '<span>'+esc(m.note||m.name||m.id.slice(0,8))
        +'<button onclick="grpMember(\''+g.id+'\',\''+m.id+'\',\'remove\')">×</button></span>'
    }).join('') : '还没有成员（先把设备固定并备注）';
    h+='<div class="gm">'+chips+'</div>';
    var opts='<option value="">＋ 加入一台已固定并备注的设备…</option>';
    cand.forEach(function(d){
      if(!(g.members||[]).some(function(x){ return x.id===d.id }))
        opts+='<option value="'+esc(d.id)+'">'+esc(d.note||d.name)+'</option>';
    });
    h+='<select onchange="grpMember(\''+g.id+'\',this.value,\'add\');this.value=\'\'">'+opts+'</select></div>';
  });
  box.innerHTML=h;
}
function renderGrpPick(){
  var sel=$('grp-pick'); if(!sel) return;
  var list=myGroups();
  sel.innerHTML=list.length
    ? list.map(function(g){ return '<option value="'+g.id+'">'+esc(g.name)+'（'+g.count+' 人）</option>' }).join('')
    : '<option value="">没有可查看的群组</option>';
}
function grpAdd(){
  var n=($('grp-name').value||'').trim();
  if(!n){ toast('请填组名'); return }
  postJson('/api/group_add',{name:n},function(d){
    if(!d||!d.ok){ toast((d&&d.error)||'建群失败'); return }
    $('grp-name').value=''; toast('已建群'); loadGroups();
  });
}
function grpMember(gid,devid,act){
  if(!devid) return;
  postJson('/api/group_member',{id:gid,dev:devid,action:act},function(d){
    if(!d||!d.ok){ toast((d&&d.error)||'操作失败'); return }
    toast(act==='add'?'已加入群组':'已移出群组'); loadGroups();
  });
}
function grpDel(gid){
  if(!confirm('解散这个群？群文件不会被删除。')) return;
  postJson('/api/group_del',{id:gid},function(d){
    toast(d&&d.ok?'已解散':((d&&d.error)||'操作失败')); loadGroups();
  });
}
function msgTargets(){
  var sel = $('msg-to'); if(!sel) return;
  var keep = sel.value;
  if(ROLE === 'guest'){
    var gopts='<option value="">发给管理员</option>';
    myGroups().forEach(function(g){ gopts+='<option value="g'+g.id+'">群 · '+esc(g.name)+'</option>' });
    sel.innerHTML = gopts;
  } else {
    var now = Date.now() / 1000, seen = {}, opts = '<option value="">发给大家（我的其他设备 + 所有访客）</option>'
      + '<option value="me">仅管理员可见（私密区）</option>';
    groupData.forEach(function(g){ opts+='<option value="g'+g.id+'">群 · '+esc(g.name)+'（'+g.count+' 人）</option>' });
    for(var i = msgData.length - 1; i >= 0; i--){
      var m = msgData[i];
      if(!m.dev || m.dev === myDev || seen[m.dev] || now - m.t > 86400 * 3) continue;
      seen[m.dev] = 1;
      opts += '<option value="' + esc(m.dev) + '">' + (m.frm === 'guest' ? '回复访客' : '发给我的另一台设备') + ' · ' + esc(m.name || '') + '</option>';
    }
    sel.innerHTML = opts;
  }
  if(keep && sel.querySelector('option[value="'+keep+'"]')) sel.value = keep;
  syncMsgTargetToTab();
}
function syncMsgTargetToTab(force){
  var sel = $('msg-to'); if(!sel) return;
  var t = msgTab(), v = '';
  if(t === 'me' && ROLE !== 'guest') v = 'me';
  else if(t.charAt(0) === 'g') v = t;
  if((force || v) && sel.querySelector('option[value="'+v+'"]')) sel.value = v;
  msgTargetTip();
}
function msgTargetChanged(){
  var sel = $('msg-to'); if(!sel) return;
  var v = sel.value || '', t = '';
  if(v === 'me') t = 'me';
  else if(v.charAt(0) === 'g') t = v;
  if(t !== msgTab()) msgTabSetOnly(t);
  else msgTargetTip();
}
function isGroupChatEvent(d){
  return !!(d && d.k === 'msg' && d.data && typeof d.data.scope === 'string' && d.data.scope.charAt(0) === 'g');
}
function msgTargetTip(){
  var v = $('msg-to').value;
  if(v === 'me') $('msg-sub').textContent = '只有管理员看得到，访客看不到；内容单独放在「管理员私密区」。';
  else if(v && v.charAt(0)==='g') $('msg-sub').textContent = '只发给这个群的成员，一条消息每人只收一次；图片视频会存到群文件夹。';
  else $('msg-sub').textContent = v
    ? '只发给这一台设备（对方页面开着会立刻弹出）。'
    : '发给所有正在用的人（我的其他设备 + 访客），他们的页面会立刻弹出。';
}
function loadMsgs(cb){
  getJson('/api/msgs?quiet=1', function(d){
    if(!d || !d.ok) return;
    msgData = d.msgs || [];
    var read = parseFloat(lsGet('psmsgread', '0')) || 0;
    msgUnread = msgData.filter(function(m){ return m.t > read && !isMyMsg(m) }).length;
    msgTargets();
    updateMsgBadge();
    if(cb) cb();
  }, function(){ if(cb) cb() });
}
function msgMarkRead(){
  lsSet('psmsgread', String(Math.floor(Date.now() / 1000) + 1));
  msgUnread = 0;
  updateMsgBadge();
}
// v6.17：消息排序，asc=正序（旧→新，默认），desc=倒序（新→旧）；记在本机
function msgOrder(){ return lsGet('psmsgorder', 'asc') === 'desc' ? 'desc' : 'asc' }
function msgOrderChange(){
  lsSet('psmsgorder', $('msg-order').value);
  renderMsgs();
}
function msgAttach(m){
  var file = m.file || {};
  if(!file.path) return null;
  var f = document.createElement('div'); f.className = 'mfile';
  if(file.kind === 'image'){
    var im = document.createElement('img'); im.loading = 'lazy';
    im.src = u('/thumb?path=' + q(file.path) + '&s=600');
    im.onerror = function(){ this.src = u('/file?path=' + q(file.path)) };
    im.onclick = function(){ preview({name:file.name, path:file.path, image:true}) };
    f.appendChild(im);
  } else if(file.kind === 'video'){
    var vd = document.createElement('video'); vd.controls = true; vd.preload = 'metadata';
    vd.setAttribute('playsinline',''); vd.src = u('/file?path=' + q(file.path));
    f.appendChild(vd);
  }
  if(file.name){
    var a = document.createElement('a'); a.href = downloadUrl(file.path);
    a.textContent = file.name; f.appendChild(a);
  }
  return f;
}
function renderMsgInto(boxId, list, hl){
  var box = $(boxId); if(!box) return;
  box.innerHTML = '';
  if(!list.length){ box.innerHTML = '<div class="dempty">这里还没有消息</div>'; return }
  var ordered = list.slice();
  if(msgOrder() === 'desc') ordered.reverse();
  ordered.forEach(function(m){
    var mine = (m.frm === ROLE);
    var row = document.createElement('div');
    row.className = 'mrow' + (mine ? ' me' : ''); row.id = 'm' + m.id;
    if(ROLE !== 'guest'){
      var pk = document.createElement('input'); pk.type='checkbox'; pk.className='pickbox';
      pk.dataset.mid = m.id; row.appendChild(pk);
    }
    var who = document.createElement('span'); who.className = 'who';
    if(m.scope === 'me') who.textContent = '管理员私密 · ' + (isMyMsg(m) ? '我' : '另一台管理员设备');
    else if(m.scope && m.scope.charAt(0) === 'g')
      who.textContent = '群 · ' + grpName(m.scope.slice(1)) + ' · ' + (m.frm === 'guest' ? (m.name || '访客') : (isMyMsg(m) ? '我' : '管理员'));
    else if(ROLE === 'guest') who.textContent = mine ? '我' : '管理员';
    else if(m.frm === 'guest') who.textContent = '访客 · ' + (m.name || '');
    else who.textContent = (m.to ? '我 → 某台设备' : '我 → 大家') + (isMyMsg(m) ? '' : '（我的另一台设备发的）');
    var bub = document.createElement('div'); bub.className = 'bub'; bub.textContent = m.text;
    var att = msgAttach(m); if(att) bub.appendChild(att);
    var bts = document.createElement('div'); bts.className = 'bts';
    var tm = document.createElement('span'); tm.textContent = fmtTs(m.t);
    bts.appendChild(tm);
    if(ROLE !== 'guest' && m.dev && !isMyMsg(m) && m.dev !== myDev){
      var rp = document.createElement('button'); rp.textContent = '回复';
      rp.onclick = function(){ msgReply(m.dev) };
      bts.appendChild(rp);
    }
    var cp = document.createElement('button'); cp.textContent = '复制';
    cp.onclick = function(){ msgCopy(m.id) };
    bts.appendChild(cp);
    if(ROLE !== 'guest'){
      var dl = document.createElement('button'); dl.textContent = '删除'; dl.className = 'danger';
      dl.onclick = function(){ msgDelIds([m.id]) };
      bts.appendChild(dl);
    }
    row.appendChild(who); row.appendChild(bub); row.appendChild(bts);
    if(hl && m.id === hl){ row.style.outline = '2px solid var(--accent)'; row.style.outlineOffset = '3px'; row.style.borderRadius = '10px' }
    box.appendChild(row);
  });
  var e = hl ? $('m' + hl) : null;
  if(e && e.scrollIntoView) e.scrollIntoView({block:'center'});
  else box.scrollTop = (msgOrder() === 'desc') ? 0 : box.scrollHeight;
}
// v6.22：顶部群标签。msgTab='' 普通消息 / 'me' 私密 / 'g<gid>' 某群
function msgTab(){ return window._msgTab || '' }
function msgTabSet(t){
  window._msgTab = t;
  try { lsSet('psmsgtab', t) } catch(e){}
  syncMsgTargetToTab(true);
  renderMsgs();
}
function msgTabSetOnly(t){
  window._msgTab = t;
  try { lsSet('psmsgtab', t) } catch(e){}
  renderMsgs();
}
function renderMsgTabs(){
  var box = $('msgtabs'); if(!box) return;
  var cur = msgTab(), h = '';
  function tab(v, label, rn){
    h += '<button class="'+(cur===v?'on':'')+'" onclick="msgTabSet(\''+v+'\')">'+esc(label)
      + (rn ? '<span class="rn">✎</span>' : '') + '</button>';
  }
  tab('', '全部消息');
  if(ROLE !== 'guest') tab('me', '管理员私密');
  myGroups().forEach(function(g){ tab('g'+g.id, g.name, ROLE !== 'guest') });
  box.innerHTML = h;
  // 标签的 ✎ 单独绑定重命名，避免与切换冲突
  var btns = box.querySelectorAll('button');
  for(var i=0;i<btns.length;i++){
    (function(b){
      var rn = b.querySelector('.rn');
      if(rn) rn.onclick = function(e){ e.stopPropagation(); var v=b.getAttribute('onclick').match(/'([^']*)'/)[1]; grpRename(v.slice(1)) };
    })(btns[i]);
  }
}
function renderMsgs(hl){
  var sel = $('msg-order'); if(sel) sel.value = msgOrder();
  renderMsgTabs();
  var t = msgTab();
  // 每个容器只渲染当前标签对应的消息，避免群消息串到「全部消息」或通知里
  renderMsgInto('msg-list', msgData.filter(function(m){ return !m.scope }), t==='' ? hl : null);
  if(ROLE !== 'guest') renderMsgInto('priv-list', msgData.filter(function(m){ return m.scope === 'me' }), t==='me' ? hl : null);
  if(t.charAt(0)==='g'){
    var gid = t.slice(1);
    renderMsgInto('grp-list', msgData.filter(function(m){ return m.scope === 'g'+gid }), hl);
  } else {
    $('grp-list').innerHTML = '';
  }
  $('msg-list').style.display = (t==='') ? '' : 'none';
  var pv = $('priv-list'); if(pv) pv.style.display = (t==='me') ? '' : 'none';
  var gl = $('grp-list'); if(gl) gl.style.display = (t.charAt(0)==='g') ? '' : 'none';
  var db = $('msgdelbar'); if(db) db.style.display = (ROLE!=='guest') ? 'flex' : 'none';
}
// ---- v6.22 消息清理（管理员） ----
function msgScopeNow(){ return msgTab() }  // ''=普通 / 'me' / 'g<gid>'
function msgSelAll(){
  var box = activeViewBox(); if(!box) return;
  var boxes = box.querySelectorAll('.pickbox');
  var all = true;
  for(var i=0;i<boxes.length;i++) if(!boxes[i].checked){ all=false; break }
  for(var i=0;i<boxes.length;i++) boxes[i].checked = all;
}
function activeViewBox(){
  var t = msgTab();
  return $(t==='' ? 'msg-list' : t==='me' ? 'priv-list' : 'grp-list');
}
function msgDelIds(ids){
  if(!ids || !ids.length){ toast('先勾选要删的消息'); return }
  if(!confirm('删除这 '+ids.length+' 条消息？带图片视频的会把文件一起移入回收站。')) return;
  postJson('/api/msg_delete', {mode:'ids', ids:ids, confirm:'删除'}, function(d){
    if(!d||!d.ok){ toast((d&&d.error)||'删除失败'); return }
    toast('已删除 '+d.deleted+' 条'+(d.files?('，'+d.files+' 个文件进回收站'):''));
    reloadAfterDel();
  });
}
function msgDelSelected(){
  var box = activeViewBox(); if(!box) return;
  var ids = [];
  box.querySelectorAll('.pickbox:checked').forEach(function(b){ ids.push(b.dataset.mid) });
  msgDelIds(ids);
}
function msgClearScope(){
  var t = msgScopeNow();
  var label = t==='' ? '全部普通消息' : t==='me' ? '管理员私密区' : ('群「'+grpName(t.slice(1))+'」');
  if(!confirm('清空【'+label+'】的所有消息？带图片视频的会把文件一起移入回收站。')) return;
  postJson('/api/msg_delete', {mode:'scope', scope:t, confirm:'删除'}, function(d){
    if(!d||!d.ok){ toast((d&&d.error)||'清空失败'); return }
    toast('已清空'+label); reloadAfterDel();
  });
}
function msgClearAll(){
  if(!confirm('清空【全部消息】？这会删除普通、私密、所有群的消息，图片视频文件进回收站。')) return;
  postJson('/api/msg_delete', {mode:'all', confirm:'删除'}, function(d){
    if(!d||!d.ok){ toast((d&&d.error)||'清空失败'); return }
    toast('已清空全部消息'); reloadAfterDel();
  });
}
function reloadAfterDel(){
  loadMsgs(function(){ renderMsgs(); msgMarkRead() });
}
function msgReply(dev){
  var sel = $('msg-to'); if(!sel || ROLE === 'guest' || !dev) return;
  if(!sel.querySelector('option[value="' + dev + '"]')){
    var o = document.createElement('option'); o.value = dev; o.textContent = '回复设备 ' + dev.slice(0, 8) + '…';
    sel.appendChild(o);
  }
  sel.value = dev; msgTargetTip();
  $('msg-in').focus();
  try { $('msg-in').scrollIntoView({block:'center'}) } catch (e) {}
}
function msgCopy(id){
  var m = msgData.filter(function(x){ return x.id === id })[0];
  if(!m) return;
  var ok = function(){ toast('已复制') };
  if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(m.text).then(ok, function(){ fallbackCopyText(m.text) }) }
  else fallbackCopyText(m.text);
}
function fallbackCopyText(text){
  try{
    var ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta); ok1();
  }catch(e){ toast('复制失败，请长按文字手动复制') }
}
function ok1(){ toast('已复制') }
// v6.16：电脑端右键复制。消息气泡 / 通知记录上右键弹出菜单；
// 有选中文字就复制选中的，否则复制整条（通知记录拼上标题+正文+时间）。
var ctxText = '';
function ctxCopy(){
  hideCtxMenu();
  if(!ctxText) return;
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(ctxText).then(function(){ toast('已复制') },
      function(){ fallbackCopyText(ctxText) });
  } else fallbackCopyText(ctxText);
}
function hideCtxMenu(){ var m = $('ctxmenu'); if(m) m.style.display = 'none' }
document.addEventListener('contextmenu', function(e){
  var t = e.target;
  if(!t || !t.closest) return;
  var bub = t.closest('.bub'), nrow = t.closest('.nrow');
  if(!bub && !nrow) return;          // 只接管消息和通知记录，别的地方保留浏览器原生菜单
  e.preventDefault();
  // 优先复制用户手选的文字
  var sel = '';
  try{ sel = (window.getSelection() || '').toString().trim() }catch(err){}
  if(sel){
    ctxText = sel;
  } else if(bub){
    ctxText = bub.textContent || '';
  } else {
    var nt = nrow.querySelector('.nt'), nb = nrow.querySelector('.nb'), tm = nrow.querySelector('time');
    ctxText = (nt ? nt.textContent : '') + (nb ? ' ' + nb.textContent.trim() : '')
      + (tm ? '  ' + tm.textContent : '');
    ctxText = ctxText.trim();
  }
  var m = $('ctxmenu'); if(!m) return;
  m.style.display = 'block';
  var x = e.clientX, y = e.clientY;
  var w = m.offsetWidth, h = m.offsetHeight;
  if(x + w > window.innerWidth - 8) x = window.innerWidth - w - 8;
  if(y + h > window.innerHeight - 8) y = window.innerHeight - h - 8;
  m.style.left = Math.max(8, x) + 'px';
  m.style.top = Math.max(8, y) + 'px';
});
document.addEventListener('click', function(e){
  if(!e.target.closest || !e.target.closest('#ctxmenu')) hideCtxMenu();
});
document.addEventListener('keydown', function(e){
  if(e.key === 'Escape'){ hideCtxMenu(); if($('viewer').classList.contains('on')) closeViewer(); return }
  // v8.1：预览层内左右键切换上一张/下一张
  if($('viewer').classList.contains('on') && viewerSeq.length > 1){
    if(e.key === 'ArrowLeft'){ e.preventDefault(); viewerStep(-1) }
    else if(e.key === 'ArrowRight'){ e.preventDefault(); viewerStep(1) }
  }
});
window.addEventListener('resize', hideCtxMenu);
window.addEventListener('scroll', hideCtxMenu, true);
function msgSend(){
  var inp = $('msg-in');
  var text = (inp.value || '').trim();
  msgSendWith(text, null, null, function(ok){ if(ok) inp.value = '' });
}
function msgSendWith(text, fileObj, targetOverride, cb){
  if((!text || !text.trim()) && !fileObj){ toast('先输入内容'); return }
  var target = (typeof targetOverride === 'string') ? targetOverride
             : ($('msg-to') ? $('msg-to').value : '');
  var to = target, scope = '';
  if(target === 'me' && ROLE !== 'guest'){ scope = 'me'; to = '' }
  else if(target && target.charAt(0) === 'g'){ scope = target; to = '' }
  var payload = {text:(text || '').trim(), to:to, scope:scope};
  if(fileObj) payload.file = JSON.stringify(fileObj);
  postJson('/api/msg_send', payload, function(d){
    if(!d || !d.ok){ toast((d && d.error) || '发送失败'); if(cb) cb(false); return }
    myMsgIds.push(d.id);
    try { sessionStorage.setItem('psmymsg', JSON.stringify(myMsgIds.slice(-200))) } catch (e) {}
    if(d.dev) myDev = d.dev;
    if(!msgData.filter(function(m){ return m.id === d.id }).length) msgData.push(d);
    if(view === 'chat'){
      var keep = $('msg-to').value;
      msgTargets(); $('msg-to').value = keep;
      msgTargetTip(); renderMsgs(); msgMarkRead();
    }
    if(cb) cb(true);
  });
}
// 发文件：走原来的上传菜单（目标目录与顶部「＋ 上传」一致，访客进「访客上传」）
function msgPickFile(){ closeDrawer(); $('file').value = ''; pickMenu() }
// v6.20：群内图片视频。先选群，再选文件；上传到群目录后自动发一条带预览的消息。
function msgPickMedia(){
  var t = $('msg-to') ? $('msg-to').value : '';
  if(!t || t.charAt(0) !== 'g'){ toast('请先在「发给谁」里选一个群'); return }
  $('msgmedia').value = ''; $('msgmedia').click();
}
function msgMediaChanged(files){
  if(!files || !files.length) return;
  var target = $('msg-to') ? $('msg-to').value : '';
  if(!target || target.charAt(0) !== 'g'){ toast('请先在「发给谁」里选一个群'); return }
  var dir = grpDir(target.slice(1));
  if(!dir){ toast('群文件夹不存在，请刷新页面'); return }
  var items = [];
  for(var i=0;i<files.length;i++){
    var f = files[i];
    var kind = /^image\//.test(f.type) ? 'image' : (/^video\//.test(f.type) ? 'video' : '');
    if(!kind){ toast('只能发图片和视频：'+f.name); continue }
    items.push({file:f, dir:dir, mk:true, media:true, mediaKind:kind, mediaScope:target});
  }
  if(items.length) startUpload(items);
}
function toggleSound(){
  lsSet('pssound', soundOn() ? '0' : '1');
  syncMsgTools();
  if(soundOn()) beep('info');
}
function sysNbAsk(){
  try{ Notification.requestPermission().then(syncMsgTools) }
  catch(e){ try{ Notification.requestPermission(syncMsgTools) }catch(x){} }
}
function syncMsgTools(){
  var s = $('msg-snd'); if(s) s.textContent = '提示音：' + (soundOn() ? '开' : '关');
  var b = $('msg-sysnb'); if(!b) return;
  var can = window.isSecureContext && ('Notification' in window);
  b.style.display = (can && Notification.permission === 'default') ? '' : 'none';
}
function loadNotes(){
  getJson('/api/notify_log?quiet=1', function(d){ noteSrv = (d && d.items) || []; renderNotes() });
}
function renderNotes(){
  var box = $('note-list'); if(!box) return;
  var seen = {}, items = [];
  noteList.concat(noteSrv).forEach(function(d){
    if(isGroupChatEvent(d)) return;                 // 通知页不显示群聊消息
    if(d && d.seq && !seen[d.seq]){ seen[d.seq] = 1; items.push(d) }
  });
  items.sort(function(a, b){ return b.seq - a.seq });
  if(!items.length){ box.innerHTML = '<div class="dempty">还没有通知</div>'; return }
  box.innerHTML = items.slice(0, 60).map(function(d){
    return '<div class="nrow lv-' + (d.lv || 'info') + '"><span class="dot"></span><div><span class="nt"></span>'
      + (d.body ? '<span class="nb"></span>' : '') + '<br><time>' + fmtTs(d.t) + '</time></div></div>';
  }).join('');
  var rows = box.querySelectorAll('.nrow');
  for(var i = 0; i < rows.length && i < items.length; i++){
    rows[i].querySelector('.nt').textContent = items[i].title || '';
    var b = rows[i].querySelector('.nb'); if(b) b.textContent = '· ' + (items[i].body || '');
  }
}
document.addEventListener('visibilitychange', function(){ if(!document.hidden && view === 'chat') msgMarkRead() });
// v6.21：初始应用侧边栏模式，窗口尺寸变化时重新判定（宽屏固定 / 窄屏抽屉）
applyNavMode();
var _navModeT = null;
window.addEventListener('resize', function(){
  clearTimeout(_navModeT);
  _navModeT = setTimeout(applyNavMode, 150);
});

applyRole();
load('');
// 带 #msg / #chat 打开时直接进「群聊」页，#notice 进「通知」页（口令会被清掉，标记要提前记下）
if(START_HASH === '#msg' || START_HASH === '#chat'){ goChat() }
else if(START_HASH === '#notice'){ goNotice() }
</script></body></html>
"""


# ================= 实时通知（v6.14） =================
# 每个开着的页面通过 /api/events 长连接挂在这里；事件产生时推给「该看到的人」：
#   aud='owner'    只推给管理员（访客永远收不到，避免泄露别人的上传/授权情况）
#   aud='dev:<id>' 只推给指定设备（管理员回复消息、审批结果回给申请的那台设备）
#   aud='all'      所有已登录用户（管理员群发）
# 同时留最近 EVT_MAX 条在内存里：断线重连按 seq 补发，「消息」页的「通知记录」也从这里读。
EVT_MAX = 200
MSG_FILE = os.path.join(BASE, 'messages.json')
GROUP_FILE = os.path.join(BASE, 'groups.json')   # v6.20：访客分组
GROUP_MAX = 50                 # 每组最多 50 台设备
GROUP_DIR = '群聊'              # 群内媒体在共享目录下的父文件夹
MSG_MAX = 200                  # 文字消息最多保留条数
MSG_KEEP_SEC = 30 * 86400      # 文字消息保留 30 天
MSG_TEXT_MAX = 1000
SSE_MAX_LIFE = 3600             # 单条长连接最多挂 1 小时，到点断开让页面重连
SSE_MAX_PER_IP = 8
SSE_MAX_ALL = 80

_evt_lock = threading.Lock()
_evt_seq = 0
_evt_ring = []                  # 最近的事件（按 seq 升序）
_evt_subs = {}                  # 订阅者：{sid: {'q','role','dev','ip'}}
_msg_lock = threading.Lock()
_msg_cache = None
_msg_rate = {}                  # 发消息限速：{devid: [上次时间, [近 10 分钟的时间戳]]}
_devreq_seen = {}               # 设备授权提醒：{devid: 上次通知时间}
_claim_try = {}                 # v6.19 设备码恢复：{ip: 上次尝试时间}，防止被暴力试码
_group_lock = threading.Lock()


def group_load():
    """读分组：{groups: {gid: {name, members:[devid], dir, created}}}"""
    try:
        with open(GROUP_FILE, encoding='utf-8-sig') as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get('groups'), dict):
            return d
    except (OSError, ValueError):
        pass
    return {'groups': {}}


def group_save(d):
    try:
        if os.path.isfile(GROUP_FILE):
            backup_cfg(GROUP_FILE)
        with open(GROUP_FILE, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except OSError:
        pass


def group_dir(gid, name):
    """群文件夹：共享文件/群聊/<安全组名>-<组号前6位>，避免组名重名或含非法字符"""
    safe = re.sub(r'[\\/:*?"<>|]', '_', (name or '').strip())[:24] or '群'
    return GROUP_DIR + '/' + safe + '-' + gid[:6]


def group_name(gid):
    return ((group_load()['groups'].get(gid) or {}).get('name') or '群组')


def is_under(rel, base):
    """相对路径 rel 是否位于 base 目录内（含自身）"""
    rel, base = (rel or '').strip('/'), (base or '').strip('/')
    return bool(base) and (rel == base or rel.startswith(base + '/'))


def _devreq_note(devid):
    """同一台设备等待授权时，5 分钟内只通知一次"""
    now = time.time()
    with _evt_lock:
        last = _devreq_seen.get(devid, 0)
        if now - last < 300:
            return False
        _devreq_seen[devid] = now
        if len(_devreq_seen) > 500:
            for k in [k for k, v in _devreq_seen.items() if now - v > 86400]:
                _devreq_seen.pop(k, None)
    return True


def _evt_wants(e, role, dev):
    """某个订阅者是否该收到这条事件"""
    aud = e.get('aud') or 'owner'
    if aud == 'owner':
        ok = (role == 'owner')
    elif aud == 'all':
        ok = True
    elif aud.startswith('grp:'):
        # v6.20：群消息只推给组内设备；管理员在任意设备上都能看到
        gid = aud[4:]
        grp = (group_load()['groups'].get(gid) or {})
        ok = (role == 'owner') or bool(dev and dev in (grp.get('members') or []))
    else:
        ok = (aud == 'dev:' + dev)
    if ok and e.get('skip') and aud != 'dev:' + dev and dev == e['skip']:
        return False            # 不推给发出者自己（自己的动作不用提醒自己）
    return ok


def _evt_pack(e, role):
    """下发给页面前整理字段：访客不拿得到别人的设备号"""
    out = {k: e[k] for k in ('seq', 't', 'k', 'title', 'body', 'lv', 'data') if k in e}
    if role != 'owner':
        out['data'] = {k: v for k, v in (e.get('data') or {}).items() if k != 'dev'}
    return out


def emit(kind, title, body='', aud='owner', lv='info', data=None, skip=''):
    """产生一条通知并立即推给在线页面。kind 见文件头说明；lv: info/ok/warn/danger"""
    global _evt_seq
    e = {'t': int(time.time()), 'k': kind, 'title': (title or '')[:80],
         'body': str(body or '')[:300], 'aud': aud or 'owner', 'lv': lv or 'info',
         'data': data if isinstance(data, dict) else {}, 'skip': skip or ''}
    if e['aud'].startswith('dev:'):
        e['skip'] = ''
    with _evt_lock:
        _evt_seq += 1
        e['seq'] = _evt_seq
        _evt_ring.append(e)
        del _evt_ring[:-EVT_MAX]
        dead = []
        for sid, s in _evt_subs.items():
            if not _evt_wants(e, s['role'], s['dev']):
                continue
            try:
                s['q'].put_nowait(e)
            except queue.Full:
                dead.append(sid)  # 一直读不走，视为掉线
        for sid in dead:
            _evt_subs.pop(sid, None)
    log('  -> 通知 %s：%s %s' % (kind, title, ('→ ' + e['aud']) if e['aud'] != 'owner' else ''))
    return e


def evt_recent(role, dev, since=0, limit=60):
    """「通知记录」/断线补发：取 seq > since 且该身份可见的事件（新→旧）"""
    with _evt_lock:
        items = [_evt_pack(e, role) for e in _evt_ring
                 if e['seq'] > since and _evt_wants(e, role, dev)]
    items.reverse()
    return items[:limit]


def _msg_load():
    """读文字消息（时间升序）。损坏就当空的。"""
    try:
        with open(MSG_FILE, encoding='utf-8-sig') as f:
            lst = json.load(f)
        if not isinstance(lst, list):
            return []
        out = []
        for x in lst:
            if isinstance(x, dict) and isinstance(x.get('text'), str):
                out.append(x)
        return out
    except (OSError, ValueError):
        return []


def _msg_save(lst):
    try:
        if os.path.isfile(MSG_FILE):
            backup_cfg(MSG_FILE)
        with open(MSG_FILE, 'w', encoding='utf-8') as f:
            json.dump(lst[-MSG_MAX:], f, ensure_ascii=False)
    except OSError:
        pass


def msg_add(frm, dev, name, text, to, scope='', attachment=None):
    """存一条消息并推给接收方。to='' 表示：访客→管理员；管理员→所有在线用户。
       v6.20：scope='me' 仅管理员可见；scope='g<gid>' 只推给该组成员；attachment 为图片/视频附件。"""
    global _msg_cache
    now = time.time()
    m = {'id': '%d%03d' % (int(now * 1000), os.getpid() % 1000), 't': int(now), 'frm': frm,
         'dev': dev, 'name': (name or '')[:40], 'text': text, 'to': to or '',
         'scope': scope or ''}
    if isinstance(attachment, dict):
        m['file'] = attachment
    with _msg_lock:
        lst = _msg_cache
        if lst is None:
            lst = _msg_cache = _msg_load()
        lst.append(m)
        keep = now - MSG_KEEP_SEC
        lst[:] = [x for x in lst if float(x.get('t') or 0) >= keep][-MSG_MAX:]
        _msg_save(lst)
    if scope == 'me':
        emit('msg', '管理员私密留言', text, aud='owner', lv='msg', data=dict(m, m=1), skip=dev)
    elif scope.startswith('g') and len(scope) > 1:
        gid = scope[1:]
        emit('msg', '群消息 · ' + group_name(gid), text, aud='grp:' + gid, lv='msg',
             data=dict(m, m=1), skip=dev)
    elif frm == 'guest':
        emit('msg', '访客留言 · ' + (m['name'] or '访客'), text, aud='owner', lv='msg',
             data=dict(m, m=1))
    elif to:
        emit('msg', '管理员回复', text, aud='dev:' + to, skip='', lv='msg', data=dict(m, m=1))
    else:
        emit('msg', '管理员通知', text, aud='all', lv='msg', data=dict(m, m=1), skip=dev)
    return m


def msg_all():
    """全部文字消息的副本（首次调用时从文件读入）"""
    global _msg_cache
    with _msg_lock:
        if _msg_cache is None:
            _msg_cache = _msg_load()
        return list(_msg_cache)


def msg_visible(role, dev, m):
    """这条消息当前身份能不能看：管理员全看；访客只看自己发的、发给自己的、管理员群发的
       v6.20：scope='me' 只有管理员可见；scope='g<gid>' 只有该组成员可见"""
    scope = m.get('scope') or ''
    if scope == 'me':
        return role != 'guest'
    if scope.startswith('g') and len(scope) > 1:
        if role != 'guest':
            return True
        grp = (group_load()['groups'].get(scope[1:]) or {})
        return bool(dev and dev in (grp.get('members') or []))
    if role != 'guest':
        return True
    return (m.get('to') == '' and m.get('frm') == 'owner') or (dev and m.get('dev') == dev) \
        or (dev and m.get('to') == dev)


def msg_delete(ids=None, scope=None, clear_all=False):
    """v6.22 管理员清理消息。
       ids: 要删的消息 id 列表；scope: 清空某分区（'' 普通消息 / 'me' 私密 / 'g<gid>' 群）；
       clear_all: 清空全部。返回 (删除条数, 进回收站的附件数)。
       带附件的消息，附件文件一并移入回收站（同路径被多条消息引用时只移一次）。"""
    global _msg_cache
    ids = set(str(x) for x in (ids or []))
    removed_files = []
    with _msg_lock:
        lst = _msg_cache
        if lst is None:
            lst = _msg_cache = _msg_load()
        keep = []
        for m in lst:
            hit = clear_all or (m.get('id') in ids) or (scope is not None and (m.get('scope') or '') == scope)
            if hit:
                f = m.get('file') or {}
                fp = safe_path(f.get('path') or '') if isinstance(f, dict) else None
                if fp and os.path.isfile(fp):
                    removed_files.append(fp)
            else:
                keep.append(m)
        n = len(lst) - len(keep)
        if n:
            _msg_cache = keep
            _msg_save(keep)
    moved = 0
    seen = set()
    for fp in removed_files:
        key = os.path.normcase(os.path.abspath(fp))
        if key in seen or not os.path.isfile(fp):
            continue
        seen.add(key)
        try:
            move_to_deleted(fp)
            moved += 1
            log('  -> 消息附件移入回收站 %s' % rel_of(fp))
        except OSError as e:
            log('  -> 消息附件回收失败 %s：%s' % (rel_of(fp), e))
    return n, moved


def msg_rate_ok(dev):
    """同一设备 0.8 秒一条、10 分钟最多 30 条，防止刷屏"""
    now = time.time()
    with _msg_lock:
        st = _msg_rate.setdefault(dev, [0.0, []])
        st[1] = [x for x in st[1] if now - x < 600]
        if now - st[0] < 0.8 or len(st[1]) >= 30:
            return False
        st[0] = now
        st[1].append(now)
        if len(_msg_rate) > 500:
            for k in [k for k, v in _msg_rate.items() if v[1] and now - v[1][-1] > 620]:
                _msg_rate.pop(k, None)
        return True


def make_thumb(src, size):
    if not HAS_PIL:
        return None
    key = hashlib.md5(('%s|%s|%s' % (src, os.path.getmtime(src), size)).encode('utf-8')).hexdigest()
    out_path = os.path.join(CACHE, key + '.jpg')
    if os.path.exists(out_path):
        with open(out_path, 'rb') as f:
            return f.read()
    im = Image.open(src)
    try:
        im.draft('RGB', (size * 2, size * 2))
    except Exception:
        pass
    im.thumbnail((size, size))
    if im.mode not in ('RGB', 'L'):
        im = im.convert('RGB')
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=80)
    data = buf.getvalue()
    try:
        with open(out_path, 'wb') as f:
            f.write(data)
    except OSError:
        pass
    return data


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = 'PhoneShare/' + VERSION
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        if 'quiet=1' in (self.path or ''):
            return
        log('%s %s %s' % (self.client_address[0], self.command, redact(self.path)))

    def handle_one_request(self):
        # v6.14 修复：同一个连接上连续来多个请求（浏览器默认这样）时，上一个请求留下的
        # 「已读过的 JSON 请求体」「登录 Cookie」会被下一个请求误用，表现为改密码/解锁时提示「请输入」。
        # 每个请求开始前都清掉。v6.13 引入，影响所有走 JSON 请求体的接口。
        self._jbody = None
        self.extra_cookie = None
        self.new_dev = ''
        self.role = 'owner'
        self.account_name = ''
        self.account = None
        BaseHTTPRequestHandler.handle_one_request(self)

    def actor_name(self):
        return '管理员' if getattr(self, 'role', 'owner') == 'owner' else \
            (getattr(self, 'account_name', '') or '访客')

    def audit(self, action, detail=''):
        actor = '管理员' if getattr(self, 'role', 'owner') == 'owner' else (getattr(self, 'account_name', '') or '访客')
        audit_add(action, detail, actor=actor, account_id=(getattr(self, 'account', None) or {}).get('id', ''),
                  ip=self.auth_ip(), devid=self.ensure_dev_id())

    def can(self, perm):
        if getattr(self, 'role', 'owner') == 'owner':
            return True
        acc = getattr(self, 'account', None)
        return bool(acc and perm in account_perms(acc))

    def need_perm(self, perm):
        if self.can(perm):
            return False
        self.send_json({'ok': False, 'error': '当前账号没有「%s」权限' % PERM_LABELS.get(perm, perm)}, 403)
        return True

    # ---------- 口令与封禁 ----------
    def given_token(self):
        """当前请求出示的口令：网址里的 k=（旧式，仍兼容）优先，其次看 Cookie。
           v6.13 起 Cookie 里是签名凭证而不是口令本身；旧式的明文口令 Cookie 不再接受，
           必须重新登录一次。"""
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        k = (qs.get('k') or [''])[0]
        if k:
            return k
        cred = ''
        for part in (self.headers.get('Cookie') or '').split(';'):
            part = part.strip()
            if part.startswith(COOKIE + '='):
                cred = urllib.parse.unquote(part[len(COOKIE) + 1:])
                break
        if not cred:
            return ''
        token, _, _ = load_auth()
        if token and member_matches(cred, token):
            return token
        for acc in accounts_load():
            if acc.get('enabled', True) and member_matches(cred, account_secret(acc)):
                return account_secret(acc)
        return ''

    def refuse(self, remain, is_page):
        if is_page:
            self.need_login('尝试次数过多，已临时封禁，请 %d 秒后再试' % remain)
        else:
            self.send_bytes(429, json.dumps({'ok': False, 'error': '已临时封禁，请稍后再试'}, ensure_ascii=False),
                            'application/json; charset=utf-8', {'Retry-After': str(remain)})

    def real_ip(self):
        """真实来源地址：仅当连接来自本机回环（隧道进程）时采信 CF-Connecting-IP。
           外部直连伪造该头一律无效，避免冒充本机绕过设备授权与封禁。"""
        if is_loopback(self.client_address[0]):
            v = (self.headers.get('CF-Connecting-IP') or '').strip()
            if v and re.fullmatch(r'[0-9A-Fa-f:.]{7,45}', v) and ',' not in v:
                if v.lower().startswith('::ffff:'):
                    v = v[7:]
                return v
        return self.client_address[0]

    def auth_ip(self):
        """权限判定用 IP：隧道下为真实公网 IP，避免所有人共用 127.0.0.1 一个封禁槽"""
        return self.real_ip()

    def dev_id(self):
        for part in (self.headers.get('Cookie') or '').split(';'):
            part = part.strip()
            if part.startswith('psdev='):
                v = urllib.parse.unquote(part[6:]).strip().lower()
                if re.match(r'^[0-9a-f]{16,64}$', v):
                    return v
        return ''

    def dev_fp(self):
        """v6.19：读取浏览器写入的指纹 Cookie。它不是授权凭证，只用于认出固定设备。"""
        for part in (self.headers.get('Cookie') or '').split(';'):
            part = part.strip()
            if part.startswith('psfp='):
                v = urllib.parse.unquote(part[5:]).strip().lower()
                if re.match(r'^[0-9a-f]{16,64}$', v):
                    return v
        return ''

    def ensure_dev_id(self):
        """没有设备 Cookie 就现场发一个，保证首次访问也能被识别"""
        devid = self.dev_id()
        if devid:
            return devid
        devid = hashlib.sha256((str(time.time()) + os.urandom(16).hex()
                                + str(self.client_address[0])).encode('utf-8')).hexdigest()[:32]
        self.new_dev = devid
        return devid

    def lock_dir(self):
        cfg = lock_load()
        return (cfg.get('dir') or '').strip('/') if cfg else ''

    def under_lock(self, rel):
        d = self.lock_dir()
        if not d:
            return False
        rel = (rel or '').strip('/')
        return rel == d or rel.startswith(d + '/')

    def unlocked(self):
        cfg = lock_load()
        if not cfg:
            return True
        if getattr(self, 'role', 'owner') != 'owner':
            for part in (self.headers.get('Cookie') or '').split(';'):
                part = part.strip()
                if part.startswith('pslock='):
                    return eq(part[7:], cfg.get('token', ''))
            return False
        # v6.13 自动上锁：管理员进入私人空间要输一次口令码，之后每次访问刷新计时，
        #   离开私人空间或闲置超过 UNLOCK_IDLE_SEC 秒就重新上锁。
        return unlock_fresh(self.ensure_dev_id())

    def guard_lock(self, rels):
        """锁目录检查：返回 True 表示已拦截并已回应"""
        if not any(self.under_lock(r) for r in rels):
            return False
        if getattr(self, 'role', 'owner') != 'owner':
            self.send_json({'ok': False, 'error': '这个文件夹只允许管理员打开'}, 403)
            return True
        if not self.unlocked():
            self.send_json({'ok': False, 'error': '私人空间已上锁', 'locked': True}, 403)
            return True
        return False

    def api_unlock(self):
        """解锁私人空间：pw 可放网址参数，也可放 JSON 请求体（v6.13 起前端用后者）"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以打开私人空间'}, 403)
        cfg = lock_load()
        if not cfg:
            return self.send_json({'ok': True, 'locked': False})
        pw = self.query().get('pw', '')
        if not pw:
            return self.send_json({'ok': False, 'error': '请输入口令码'}, 400)
        if not eq(lock_hash(cfg, pw), cfg.get('hash', '')):
            log('  !! 私人空间解锁口令错误：%s' % self.client_address[0])
            return self.send_json({'ok': False, 'error': '口令码不对'}, 403)
        unlock_mark(self.ensure_dev_id())
        log('  -> 私人空间已解锁：%s' % self.client_address[0])
        return self.send_json({'ok': True, 'locked': False, 'idle_sec': UNLOCK_IDLE_SEC})

    def api_lock(self):
        """立即上锁私人空间（管理员离开时前端调用）"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以操作'}, 403)
        unlock_drop(self.ensure_dev_id())
        return self.send_json({'ok': True, 'locked': True})

    def gate(self, is_page=False):
        ip = self.auth_ip()
        self.role = 'owner'
        remain = FAILS.banned(ip)
        if remain > 0:
            log('  !! 封禁中，拒绝 %s（剩余 %d 秒）' % (ip, remain))
            self.refuse(remain, is_page)
            return False
        token, maxfails, locksec = load_auth()
        if not token:
            if is_page:
                self.send_bytes(200, SETUP)
            else:
                self.send_json({'ok': False, 'error': '尚未设置管理员，请先完成首次设置', 'setup_required': True}, 403)
            return False
        got = self.given_token()
        role = ''
        secret = ''
        acc_name = ''
        acc_obj = None
        if got:
            if token and eq(got, token):
                role, secret = 'owner', token
            elif got.startswith('acc:'):
                acc_obj = accounts_find_by_secret(got)
                if acc_obj:
                    role, secret, acc_name = 'guest', got, acc_obj.get('name', '')
        if role:
            FAILS.clear(ip)
            self.role = role
            self._session_secret = secret
            self.account_name = acc_name
            self.account = acc_obj
            if is_page:
                # 已验明身份，页面响应顺带签发登录凭证（设备待授权页也带上，批准后刷新即可进入）
                self.extra_cookie = self.set_cookie_header()
            # 下载/查看文件端点：口令已通过验证，就不再要求设备 Cookie。
            # 手机「下载管理」是独立下载组件，不带浏览器 Cookie，若在这里拦
            # 会被当成新设备返回 403，导致下载 0 字节、显示「未知/已暂停」。
            try:
                _p = urllib.parse.urlparse(self.path).path
            except Exception:
                _p = ''
            if _p in ('/file', '/zip'):
                return True
            return self.device_gate(ip, is_page)
        if got:
            n, banned, left = FAILS.fail(ip, maxfails, locksec)
            if banned:
                log('  !! 口令连续输错 %d 次，封禁 %s 共 %d 秒' % (maxfails, ip, locksec))
                emit('ban', '有人被封禁了', '%s 连续输错 %d 次口令，已封禁 %d 秒'
                     % (ip, maxfails, locksec), lv='danger', data={'ip': ip, 'sec': locksec})
                self.refuse(locksec, is_page)
            else:
                log('  !! 口令错误（%d/%d），来源 %s' % (n, maxfails, ip))
                emit('pwfail', '有人输错了口令', '%s 已输错 %d 次（满 %d 次封禁）'
                     % (ip, n, maxfails), lv='warn', data={'ip': ip, 'n': n})
                if is_page:
                    self.need_login('口令不正确，还可以尝试 %d 次' % max(0, maxfails - n))
                else:
                    self.deny()
            return False
        if is_page:
            self.need_login('')
        else:
            self.deny()
        return False

    def device_gate(self, ip, is_page):
        """设备授权闸门：本机放行；未授权设备按严格模式进入待批准"""
        devid = self.ensure_dev_id()
        oldid = devid
        ua = self.headers.get('User-Agent')
        rip = self.real_ip()
        fp = self.dev_fp()
        if is_local_ip(ip):
            return True
        d = dev_load()
        # v6.19：设备 Cookie 丢了，但浏览器指纹命中一台「已固定」的设备 → 认回原身份
        matched = ''
        if fp:
            for k, v in d['devs'].items():
                if k != devid and v.get('pinned') and v.get('state') in ('approved', 'auto') \
                        and fp in (v.get('fps') or []):
                    matched = k
                    break
        if matched:
            with _dev_lock:
                dd = dev_load()
                if oldid and oldid != matched and (dd['devs'].get(oldid) or {}).get('state') == 'pending':
                    dd['devs'].pop(oldid, None)
                    dev_save(dd)
            devid = matched
            self.new_dev = devid          # 把认回来的设备号重新写进本机 Cookie
            dev_touch(devid, ip, ua, rip=rip, fp=fp)
            log('  -> 固定设备自动识别：%s（%s）' % (dev_label(ua), ip))
            emit('devmatch', '固定设备已自动识别',
                 '%s 换了网络地址，已按固定标记认回原来的设备' % dev_label(ua),
                 lv='ok', data={'id': devid, 'ip': ip})
            return True
        rec = d['devs'].get(devid) if devid else None
        if rec and rec.get('state') in ('approved', 'auto'):
            dev_touch(devid, ip, ua, rip=rip, fp=fp)
            return True
        if not d.get('strict'):
            if devid:
                if not d['devs'].get(devid):
                    # v6.14：非严格模式下新设备第一次来，也提醒一声（每台设备只提醒一次）
                    info = ua_info(ua)
                    emit('devnew', '新设备来访', '%s（%s）首次访问，已自动放行'
                         % (dev_label(ua), ip), lv='info',
                         data={'id': devid, 'ip': ip, 'os': info['os'], 'model': info['model'],
                               'via': 'tunnel' if is_loopback(self.client_address[0]) else 'lan'})
                dev_touch(devid, ip, ua, 'auto', rip=rip, fp=fp)
            return True
        if not d['devs'] and devid:
            # 首次开启严格模式、名单为空时，把第一台设备视为可信，避免把自己锁在外面
            dev_touch(devid, ip, ua, 'approved', rip=rip, fp=fp)
            log('  -> 首台设备自动加入：%s（%s）' % (dev_label(ua), ip))
            return True
        if rec and rec.get('state') == 'denied':
            self.send_pending('denied', ip, is_page)
            return False
        if devid:
            # v6.14：新设备等待授权时通知管理员；同一台设备 5 分钟内不重复提醒
            if _devreq_note(devid):
                info = ua_info(ua)
                emit('devreq', '新设备等待授权', '%s（%s）想访问，请在「设备」页处理'
                     % (dev_label(ua), ip), lv='warn',
                     data={'id': devid, 'ip': ip, 'os': info['os'], 'model': info['model'],
                           'via': 'tunnel' if is_loopback(self.client_address[0]) else 'lan'})
            dev_touch(devid, ip, ua, 'pending', rip=rip, fp=fp)
        self.send_pending('pending' if devid else 'missing', ip, is_page)
        return False

    def send_pending(self, status, ip, is_page):
        name = dev_label(self.headers.get('User-Agent'))
        if status == 'denied':
            title, tip, color = '这台设备已被拒绝', '如需访问，请让管理员在电脑上重新允许这台设备。', '#dd4747'
        elif status == 'missing':
            title, tip, color = '无法识别这台设备', '浏览器可能禁用了本地存储。请换用普通浏览模式后再试。', '#c2760a'
        else:
            title, tip, color = '等待管理员授权', '管理员需要在电脑上打开 http://127.0.0.1:8080 ，在“设备”里批准这台设备。', '#3568f0'
        if not is_page:
            log('  !! 设备未授权（%s），拒绝 %s' % (status, ip))
            return self.send_json({'ok': False, 'error': '设备待授权'}, 403)
        html = (PENDING.replace('{{FPJS}}', FP_JS)
                       .replace('{{TITLE}}', title)
                       .replace('{{TIP}}', tip)
                       .replace('{{NAME}}', name)
                       .replace('{{IP}}', ip)
                       .replace('{{COLOR}}', color)
                       .replace('{{NEXT}}', '/?fpchk=1'))
        return self.send_bytes(403, html)

    def need_login(self, msg=''):
        html = LOGIN.replace('{hint}', LOGIN_HINT).replace('{edition}', LOGIN_EDITION)
        html = html.replace('{msg}', ('<div class="tip">%s</div>' % msg) if msg else '')
        self.send_bytes(200, html)

    def deny(self):
        self.send_bytes(401, json.dumps({'ok': False, 'error': '需要口令'}, ensure_ascii=False),
                        'application/json; charset=utf-8')

    def set_cookie_header(self):
        """给当前已验明的身份签发登录凭证。
           v6.13 修复：以前这里不分身份一律写管理员口令，访客的浏览器里因此存着管理员口令，
           换个标签页再访问就成了管理员。现在按各自的身份签发，且 Cookie 里不含口令。
           v10 起：访问账号用自己的账号材料签名，改密或删除后旧凭证失效。"""
        secret = getattr(self, '_session_secret', '')
        if not secret:
            token, _, _ = load_auth()
            role = getattr(self, 'role', 'owner')
            secret = token if role == 'owner' else ''
        if not secret:
            return {}
        return {'Set-Cookie': '%s=%s; Path=/; Max-Age=%d; SameSite=Lax; HttpOnly'
                % (COOKIE, urllib.parse.quote(make_member(secret)), 30 * 86400)}

    def login_post(self):
        """登录页表单提交（POST）：口令放在请求体里，不再出现在网址、浏览器历史和日志里。
           成功后发签名 Cookie 并跳转首页。"""
        ip = self.auth_ip()
        self.role = 'owner'
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 4096:
            self.close_connection = True
            self.drain()
            return self.need_login('提交内容不对，请重新输入')
        try:
            form = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(length).decode('utf-8')).items()}
        except (UnicodeDecodeError, ValueError):
            return self.need_login('提交内容不对，请重新输入')
        k = (form.get('k') or '').strip()
        uname = (form.get('u') or '').strip()
        remain = FAILS.banned(ip)
        if remain > 0:
            log('  !! 封禁中，拒绝登录 %s（剩余 %d 秒）' % (ip, remain))
            return self.need_login('尝试次数过多，已临时封禁，请 %d 秒后再试' % remain)
        token, maxfails, locksec = load_auth()
        if not token:
            return self.send_bytes(200, SETUP)
        role = ''
        secret = ''
        acc_name = ''
        acc_obj = None
        if k:
            if not uname:
                if token and eq(k, token):
                    role, secret = 'owner', token
            else:
                acc = accounts_find_by_name(uname)
                if acc and acc.get('enabled', True):
                    salt = str(acc.get('salt', ''))
                    ok, legacy = verify_account_hash(salt, k, acc.get('hash', ''))
                    if ok:
                        if legacy:
                            # 历史 SHA-256 账号在首次登录成功后升级为 PBKDF2，再按新哈希签发凭证
                            accs = accounts_load()
                            target = next((a for a in accs if a.get('id') == acc.get('id')), None)
                            if target is not None:
                                target['salt'] = salt or os.urandom(16).hex()
                                target['hash'] = account_hash(target['salt'], k)
                                accounts_save(accs)
                                acc = target
                        role, secret = 'guest', account_secret(acc)
                        acc_name = acc.get('name', '')
                        acc_obj = acc
        if not role:
            msg = '请输入口令码'
            if k:
                n, banned, _left = FAILS.fail(ip, maxfails, locksec)
                if banned:
                    log('  !! 口令连续输错 %d 次，封禁 %s 共 %d 秒' % (maxfails, ip, locksec))
                    emit('ban', '有人被封禁了', '%s 连续输错 %d 次口令，已封禁 %d 秒'
                         % (ip, maxfails, locksec), lv='danger', data={'ip': ip, 'sec': locksec})
                    msg = '口令连续输错 %d 次，已封禁 %d 秒' % (maxfails, locksec)
                else:
                    log('  !! 口令错误（%d/%d），来源 %s' % (n, maxfails, ip))
                    emit('pwfail', '有人输错了口令', '%s 已输错 %d 次（满 %d 次封禁）'
                         % (ip, n, maxfails), lv='warn', data={'ip': ip, 'n': n})
                    msg = '口令不正确，还可以尝试 %d 次' % max(0, maxfails - n)
            login_add(uname or '管理员', False, ip=ip, devid=self.ensure_dev_id(),
                      ua=self.headers.get('User-Agent'), detail='账号或密码错误')
            return self.need_login(msg)
        FAILS.clear(ip)
        self.role = role
        self._session_secret = secret
        self.account_name = acc_name
        self.account = acc_obj
        login_add(acc_name or '管理员', True, ip=ip, devid=self.ensure_dev_id(),
                  ua=self.headers.get('User-Agent'), account_id=(acc_obj or {}).get('id', ''))
        if acc_name:
            try:
                all_acc = accounts_load()
                for a in all_acc:
                    if a.get('name') == acc_name:
                        a['last'] = int(time.time())
                accounts_save(all_acc)
            except Exception:
                pass
        log('  -> 登录成功：%s（%s）' % (('账号 ' + acc_name) if acc_name else
                                       ('管理员' if role == 'owner' else '访客'), ip))
        # 口令已验明：先留好凭证，设备授权页/首页响应都会带上
        self.extra_cookie = self.set_cookie_header()
        if not self.device_gate(ip, True):
            return
        return self.send_bytes(303, b'', 'text/plain; charset=utf-8',
                               dict(self.extra_cookie, Location='/'))

    def api_setup_status(self):
        token, _mf, _ls = load_auth()
        return self.send_json({'ok': True, 'needs_setup': not bool(token)})

    def api_setup(self):
        token, maxfails, locksec = load_auth()
        if token:
            return self.send_json({'ok': False, 'error': '管理员已经设置，无需重复初始化'}, 409)
        ip = self.auth_ip()
        if not is_local_ip(ip):
            return self.send_json({'ok': False, 'error': '首次设置只能在电脑本机完成'}, 403)
        remain = FAILS.banned(ip)
        if remain > 0:
            return self.send_json({'ok': False, 'error': '尝试次数过多，请 %d 秒后再试' % remain}, 429)
        qs = self.query()
        pw = str(qs.get('pass') or qs.get('pw') or '').strip()
        if len(pw) < 8:
            return self.send_json({'ok': False, 'error': '管理员密码至少 8 位'}, 400)
        try:
            set_admin_password(pw)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '保存管理员密码失败：%s' % e}, 500)
        self.role = 'owner'
        self._session_secret = pw
        self.extra_cookie = self.set_cookie_header()
        login_add('管理员', True, ip=ip, devid=self.ensure_dev_id(),
                  ua=self.headers.get('User-Agent'), detail='首次设置管理员')
        audit_add('首次设置管理员', '完成系统初始化', ip=ip, devid=self.ensure_dev_id())
        return self.send_json({'ok': True})

    # ---------- helpers ----------
    def send_bytes(self, code, body, ctype='text/html; charset=utf-8', extra=None):
        if isinstance(body, str):
            body = body.encode('utf-8')
        if getattr(self, '_head_only', False):
            # HEAD 请求：只发响应头，不发实体；Content-Length 仍按 GET 时的长度给出。
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Accept-Ranges', 'bytes')
            self.end_headers()
            return
        extra = dict(getattr(self, 'extra_cookie', None) or {}, **(extra or {}))
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                         "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
                         "media-src 'self' blob:; connect-src 'self'; "
                         "object-src 'none'; base-uri 'none'")
        if getattr(self, 'new_dev', ''):
            self.send_header('Set-Cookie',
                             'psdev=%s; Path=/; Max-Age=31536000; SameSite=Lax; HttpOnly'
                             % self.new_dev)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def send_json(self, obj, code=200, extra=None):
        # v6.13：接口响应不再顺手写登录 Cookie（以前每次都把管理员口令写进去），
        # 登录凭证只在登录成功和打开首页时签发。
        self.send_bytes(code, json.dumps(obj, ensure_ascii=False),
                        'application/json; charset=utf-8', extra)

    def json_body(self):
        """读 JSON 请求体里的字符串参数（口令类参数走这里，不再放进网址）。
           非application/json 的请求不读请求体，避免吃掉上传数据。"""
        if getattr(self, '_jbody', None) is None:
            data = {}
            ctype = (self.headers.get('Content-Type') or '').split(';')[0].strip().lower()
            if self.command == 'POST' and ctype == 'application/json' \
                    and self.path.split('?', 1)[0] not in ('/api/download', '/api/upload',
                                                          '/api/upload_init', '/api/upload_chunk'):
                try:
                    length = int(self.headers.get('Content-Length') or 0)
                    if 0 < length <= 262144:  # 剪贴板长文/批量 exists 查询
                        obj = json.loads(self.rfile.read(length).decode('utf-8'))
                        if isinstance(obj, dict):
                            # 字符串用于口令类参数；ids 数组用于消息勾选批量删除。
                            # 旧版只保留 str，导致前端传来的 ids 数组被丢弃，
                            # 删除消息时接口收到空 ids 并误报「编号格式不对」。
                            # 整数用于天数、开关等数值参数（如 days、enabled），
                            # 否则有效期与启用状态会被静默丢弃。
                            data = {k: v for k, v in obj.items()
                                    if isinstance(v, str)
                                    or (k in ('ids', 'perms', 'items') and isinstance(v, list))
                                    or (k in ('days', 'hours') and isinstance(v, int)
                                        and not isinstance(v, bool))
                                    or (k == 'enabled' and isinstance(v, (int, bool)))}
                except (UnicodeDecodeError, ValueError, OSError):
                    data = {}
            self._jbody = data
        return dict(self._jbody)

    def query(self):
        """请求参数：网址参数，加上 JSON 请求体里的参数（POST 时）"""
        d = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
        d.update(self.json_body())
        return d

    def send_file_part(self, path, ctype, disp, name, extra=None, record_rel=None):
        """流式发送文件，支持 Range（断点续传、视频拖动）。内存占用恒定为 256KB。"""
        try:
            size = os.path.getsize(path)
        except OSError as e:
            return self.send_bytes(404, str(e))
        rng = parse_range(self.headers.get('Range'), size)
        if rng == 'bad':
            self.send_response(416)
            self.send_header('Content-Range', 'bytes */%d' % size)
            self.send_header('Content-Length', '0')
            self.send_header('Accept-Ranges', 'bytes')
            self.end_headers()
            return
        start, end = (0, size - 1) if rng is None else rng
        code = 200 if rng is None else 206
        length = max(0, end - start + 1)
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(length))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('X-Content-Type-Options', 'nosniff')
        # 下载（attachment）不加 sandbox：部分手机浏览器/微信内核对 sandbox 响应会拒绝保存；
        # inline 浏览才用 sandbox 防止打开的文件执行脚本。
        if disp == 'inline':
            self.send_header('Content-Security-Policy',
                             "default-src 'none'; object-src 'none'; sandbox")
        if code == 206:
            self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, size))
        # Content-Disposition 同时给出 ASCII 回退 filename 和 RFC 5987 的 filename*：
        # 前者兼容老旧手机浏览器/微信内置浏览器，后者保证中文名正确。
        # ASCII 回退名：中文被滤掉后常见结果是只剩扩展名或符号（如 ".txt"、"- .flac"）。
        # 直接对「原文扩展名」做判断，避免 splitext 把 ".txt" 当成整个隐藏文件名。
        ext = os.path.splitext(name)[1]
        ascii_stem = name[:-len(ext)] if ext else name
        ascii_stem = ascii_stem.encode('ascii', 'ignore').decode('ascii')
        ascii_stem = ascii_stem.replace('\\', '_').replace('"', '_').replace('\r', '').replace('\n', '')
        if not re.search(r'[A-Za-z0-9]', ascii_stem):
            ascii_stem = 'download'
        ascii_name = ascii_stem.strip('. ') + ext
        # 恢复昨天能正常下载的写法：只给 filename*（RFC 5987）。
        # v7.6 曾同时给 filename + filename*，部分手机浏览器对双重 filename 解析异常导致下载失败。
        self.send_header('Content-Disposition',
                         "%s; filename*=UTF-8''%s" % (disp, urllib.parse.quote(name)))
        self.send_header('Cache-Control', 'no-store')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if getattr(self, '_head_only', False):
            # HEAD 请求：头已发（含 Content-Length / Content-Range / Content-Disposition），不发实体。
            return
        if length <= 0:
            return
        try:
            with open(path, 'rb') as f:
                f.seek(start)
                left = length
                while left > 0:
                    chunk = f.read(min(262144, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            if disp == 'attachment' and left == 0:
                log('  -> 下载完成 %s（%d/%d 字节）' % (name, length, size))
                if record_rel and length == size:
                    transfer_add('download', record_rel, size, self.actor_name())
            elif disp == 'attachment':
                log('  -> 下载中断 %s（已发 %d/%d 字节）' % (name, length - left, size))
        except (BrokenPipeError, ConnectionResetError, OSError):
            if disp == 'attachment':
                log('  -> 下载中断 %s（客户端断开）' % name)
            self.close_connection = True

    # ---------- HEAD ----------
    def do_HEAD(self):
        """HEAD 探测：手机系统下载管理器下载前会先发 HEAD 确认文件大小与可下载性。
        旧版没实现，BaseHTTPRequestHandler 直接回 501，下载管理器判定失败，
        显示「未知 / 0.00 B / 已暂停」。这里复用 GET 的鉴权与路由，只跳过响应体。"""
        self._head_only = True
        self.command = 'GET'
        try:
            return self.do_GET()
        finally:
            self.command = 'HEAD'

    # ---------- GET ----------
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        _raw_path = parsed.path
        # 兼容手机把旧地址里的斜杠再编码一次的情况：/dl%2F%2F... -> /dl//...
        _dl_path = urllib.parse.unquote(_raw_path) if '/dl' in _raw_path else _raw_path
        _is_download = _dl_path.startswith('/dl_') or _dl_path.startswith('/dl/')
        if _is_download:
            log('  -> 下载入口原始请求：%s' % redact(_raw_path))
            try:
                if _dl_path.startswith('/dl_'):
                    _payload = _dl_path[len('/dl_'):]
                    _k, _p = _decode_dl_payload(_payload)
                else:
                    parts = _dl_path.split('/')
                    if len(parts) != 4 or not parts[3]:
                        raise ValueError('bad download link')
                    _k = _b64u_decode_text(parts[2]) if parts[2] else ''
                    _p = _b64u_decode_text(parts[3])
                if not _p or _p.startswith('/') or '..' in _p.split('/'):
                    raise ValueError('bad download path')
                self.path = '/file?path=' + urllib.parse.quote(_p, safe='') + '&dl=1'
                if _k:
                    self.path += '&k=' + urllib.parse.quote(_k, safe='')
            except Exception:
                return self.send_bytes(400, '下载链接无效')
            u = urllib.parse.urlparse(self.path)
        else:
            u = parsed
        if u.path == '/manifest.webmanifest':
            return self.send_bytes(200, PWA_MANIFEST,
                                   'application/manifest+json; charset=utf-8',
                                   {'Cache-Control': 'max-age=86400'})
        if u.path == '/sw.js':
            return self.send_bytes(200, PWA_SW,
                                   'application/javascript; charset=utf-8',
                                   {'Cache-Control': 'no-cache',
                                    'Service-Worker-Allowed': '/'})
        if u.path in ('/icon-192.png', '/icon-512.png', '/favicon.ico'):
            size = 512 if '512' in u.path else 192
            return self.send_bytes(200, app_icon_png(size), 'image/png',
                                   {'Cache-Control': 'max-age=86400'})
        if u.path.startswith('/s/'):
            return self.api_share_download(u.path[3:])
        if u.path == '/api/setup_status':
            return self.api_setup_status()
        if u.path == '/api/account_names':
            # 登录页的「登录人选择」用：只回账号名，不含密码/备注等任何敏感信息。
            # 已过期账号不再出现在名单里，避免对方选了却登不进去。
            names = [a.get('name', '') for a in accounts_load()
                     if a.get('enabled', True) and not account_expired(a)]
            return self.send_json({'ok': True, 'names': names})
        is_page = u.path in ('/', '/index.html')
        if not self.gate(is_page=is_page):
            return
        if is_page:
            token, _, _ = load_auth()
            _role = getattr(self, 'role', 'owner')
            _pw = token if _role == 'owner' else ''
            _cfg = lock_load()
            _lockdir = (_cfg.get('dir') if _cfg else '') or ''
            _lockdir = _lockdir.replace('\\', '').replace('"', '').replace("'", '')
            html = (PAGE.replace('{{FPJS}}', FP_JS)
                        .replace('__IS_LOCAL__',
                                 'true' if is_local_ip(self.auth_ip()) else 'false')
                        .replace('__ROLE__', getattr(self, 'role', 'owner'))
                        .replace('__PERMS__', json.dumps(list(PERM_ALL) if _role == 'owner' else account_perms(getattr(self, 'account', None) or {})))
                        .replace('__K__', json.dumps(_pw))
                        .replace('__LOCKDIR__', _lockdir)
                        .replace('__GUESTUP__', GUEST_DIR))
            # 访客不输出分组管理卡片：源码里也不出现「访客分组 / 新建组」
            if _role == 'guest':
                _a = html.find('<!--GRPCARD_START-->')
                _b = html.find('<!--GRPCARD_END-->')
                if _a >= 0 and _b > _a:
                    html = html[:_a] + html[_b + len('<!--GRPCARD_END-->'):]
            return self.send_bytes(200, html, extra=self.set_cookie_header())
        if u.path == '/api/events':
            return self.api_events()
        if u.path == '/api/msgs':
            return self.api_msgs()
        if u.path == '/api/notify_log':
            return self.api_notify_log()
        if u.path == '/api/desk_notify':
            return self.api_desk_notify()
        if u.path == '/api/list':
            return self.api_list()
        if u.path == '/api/file_hash':
            return self.api_file_hash()
        if u.path == '/api/clipboard':
            return self.api_clipboard_get()
        if u.path == '/api/transfer_history':
            return self.api_transfer_history()
        if u.path == '/api/deleted':
            return self.api_deleted()
        if u.path == '/api/search':
            return self.api_search()
        if u.path == '/api/upload_status':
            return self.api_upload_status()
        if u.path == '/api/dev_list':
            return self.api_dev_list()
        if u.path == '/api/group_list':
            return self.api_group_list()
        if u.path == '/api/ban_list':
            return self.api_ban_list()
        if u.path == '/api/badge':
            return self.api_badge()
        if u.path == '/api/usage':
            return self.api_usage()
        if u.path == '/api/qr':
            return self.api_qr()
        if u.path == '/api/del_req_list':
            return self.api_del_req_list()
        if u.path == '/api/share_info':
            return self.api_share_info()
        if u.path == '/api/settings':
            return self.api_settings()
        if u.path == '/api/whoami':
            return self.api_whoami()
        if u.path == '/api/accounts':
            return self.api_account_list()
        if u.path == '/api/account_logins':
            return self.api_account_logins()
        if u.path == '/api/audit':
            return self.api_audit()
        if u.path == '/api/root_info':
            return self.api_root_info()
        if u.path == '/api/smb_status':
            return self.api_smb_status()
        if u.path == '/file':
            return self.api_file()
        if u.path == '/zip':
            return self.api_zip()
        if u.path == '/thumb':
            return self.api_thumb()
        return self.send_bytes(404, 'Not found')


    # ---------- 剪贴板同步 / 增量备份查询 / 传输历史 / 单文件分享 ----------
    def api_clipboard_get(self):
        if self.need_perm('view'):
            return
        items = list(reversed(_record_load(CLIPBOARD_FILE)))
        return self.send_json({'ok': True, 'items': items})

    def api_clipboard_set(self):
        qs = self.query()  # 先读掉 JSON 请求体，避免连接复用时串话
        if self.need_perm('message'):
            return
        ok, val = _validate_clipboard_text(qs.get('text'))
        if not ok:
            return self.send_json({'ok': False, 'error': val}, 400)
        row = clipboard_add(val, self.actor_name())
        return self.send_json({'ok': True, 'item': row})

    def api_exists(self):
        """相册增量备份：批量查询目标目录里哪些文件已存在（名+大小，带哈希更准）。"""
        qs = self.query()
        if self.need_perm('upload'):
            return
        dest = str(qs.get('dir') or '')
        if self.guard_lock([dest]):
            return
        guest = getattr(self, 'role', 'owner') == 'guest'
        if guest and not guest_write_ok(dest, self.dev_id()):
            return self.send_json({'ok': False, 'error': '访客只能备份到自己的目录'}, 403)
        folder = safe_path(dest)
        items = qs.get('items')
        if not folder or not isinstance(items, list) or len(items) > 500:
            return self.send_json({'ok': False, 'error': '参数不对（最多 500 项）'}, 400)
        out = []
        for it in items:
            if not isinstance(it, dict):
                out.append(False)
                continue
            name = os.path.basename(str(it.get('name') or ''))
            p = os.path.join(folder, name) if name else ''
            exists = bool(name and os.path.isfile(p))
            if exists:
                try:
                    exists = os.path.getsize(p) == int(it.get('size') or -1)
                except (OSError, TypeError, ValueError):
                    exists = False
            if exists and it.get('sha256'):
                try:
                    exists = _file_sha256(p) == str(it['sha256']).lower()
                except OSError:
                    exists = False
            out.append(bool(exists))
        return self.send_json({'ok': True, 'exists': out})

    def api_transfer_history(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看传输记录'}, 403)
        try:
            limit = max(1, min(500, int(self.query().get('limit', 100))))
        except (TypeError, ValueError):
            limit = 100
        items = list(reversed(_record_load(TRANSFER_FILE)))[:limit]
        return self.send_json({'ok': True, 'items': items})

    def api_share_link(self):
        """生成单文件时效分享链接+二维码：扫码免登录下载，过期失效。"""
        qs = self.query()
        if self.need_perm('download'):
            return
        rel = str(qs.get('path') or '')
        if self.guard_lock([rel]):
            return
        if self.under_lock(rel):
            return self.send_json({'ok': False, 'error': '私人空间文件不能分享'}, 403)
        p = safe_path(rel)
        if not p or not os.path.isfile(p):
            return self.send_json({'ok': False, 'error': '文件不存在'}, 404)
        hours = _normalize_share_hours(qs.get('hours'))
        if hours is None:
            return self.send_json({'ok': False, 'error': '有效期需为 1-720 小时'}, 400)
        exp = int(time.time()) + hours * 3600
        token = _make_share_token(_sign_key(), rel_of(p), exp)
        host = (self.headers.get('Host') or '').strip()
        scheme = 'https' if isinstance(self.connection, ssl.SSLSocket) else 'http'
        url = '%s://%s/s/%s' % (scheme, host, token) if host else '/s/' + token
        qr = ''
        png = make_qr_png(url)
        if png:
            qr = 'data:image/png;base64,' + base64.b64encode(png).decode('ascii')
        self.audit('生成分享链接', '%s（%d 小时）' % (rel_of(p), hours))
        return self.send_json({'ok': True, 'url': url, 'expires': exp,
                               'hours': hours, 'qr': qr,
                               'name': os.path.basename(p)})

    def api_share_download(self, token):
        rel = _parse_share_token(_sign_key(), token)
        if not rel:
            return self.send_bytes(403, '分享链接已过期或无效')
        if self.under_lock(rel):
            return self.send_bytes(403, '分享链接已过期或无效')
        p = safe_path(rel)
        if not p or not os.path.isfile(p):
            return self.send_bytes(404, '文件不存在')
        name = os.path.basename(p)
        ctype = mimetypes.guess_type(name)[0] or 'application/octet-stream'
        return self.send_file_part(p, ctype, 'attachment', name,
                                   record_rel=rel)

    def api_share_info(self):
        """给「分享」页用：返回干净的局域网/公网地址，不含任何口令。
           访客不可调用，避免探测公网入口。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看分享地址'}, 403)
        # v8.1：打包服务以 AppData 为 BASE，公网地址.txt 只在程序目录，
        # 原先只读 PUBADDR_FILE 会误报「隧道未开启」。按多个来源回退读取。
        public = ''
        PAT = re.compile(r'https://[a-z0-9][a-z0-9-]*\.trycloudflare\.com(?::\d+)?')
        candidates = [PUBADDR_FILE, settings_path(),
                      os.path.join(os.path.dirname(os.path.abspath(__file__)), '公网地址.txt')]
        for fp in candidates:
            try:
                with open(fp, encoding='utf-8-sig') as f:
                    m = PAT.search(f.read())
                    if m:
                        public = _with_public_port(m.group(0))
                        break
            except (OSError, TypeError):
                continue
        return self.send_json({'ok': True, 'public': public, 'port': PORT})

    def api_whoami(self):
        """当前登录身份（管理员 / 某个访问账号 / 访客）。"""
        role = getattr(self, 'role', 'owner')
        if role == 'owner':
            name = '管理员'
        else:
            name = getattr(self, 'account_name', '') or '访客'
        acc = getattr(self, 'account', None)
        return self.send_json({'ok': True, 'role': role, 'name': name,
                               'is_account': bool(getattr(self, 'account_name', '')),
                               'perms': list(PERM_ALL) if role == 'owner' else account_perms(acc or {})})

    def api_account_list(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以管理账号'}, 403)
        items = []
        now = int(time.time())
        for a in accounts_load():
            items.append({'id': a.get('id', ''), 'name': a.get('name', ''),
                          'note': a.get('note', ''), 'created': int(a.get('created') or 0),
                          'last': int(a.get('last') or 0),
                          'enabled': bool(a.get('enabled', True)),
                          'expires': account_expires(a),
                          'days_left': account_days_left(a, now),
                          'expired': account_expired(a, now),
                          'perms': account_perms(a)})
        return self.send_json({'ok': True, 'items': items, 'perm_labels': PERM_LABELS})

    def api_account_add(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以管理账号'}, 403)
        qs = self.query()
        name = str(qs.get('name') or '').strip()
        pw = str(qs.get('pass') or '').strip()
        note = str(qs.get('note') or '').strip()[:60]
        bad = set(' ：:' + chr(9) + chr(10) + chr(13) + '/' + chr(92) + '|<>"' + chr(39))
        if not (2 <= len(name) <= 20) or any(ch in bad for ch in name):
            return self.send_json({'ok': False, 'error': '账号名需 2-20 个字符，不能含空格或特殊符号'}, 400)
        if len(pw) < 6:
            return self.send_json({'ok': False, 'error': '密码至少 6 位'}, 400)
        accounts = accounts_load()
        if any(a.get('name') == name for a in accounts):
            return self.send_json({'ok': False, 'error': '账号已存在'}, 400)
        if len(accounts) >= 50:
            return self.send_json({'ok': False, 'error': '账号数量已达上限 50 个'}, 400)
        salt = os.urandom(8).hex()
        perms = normalize_perms(qs.get('perms'))
        days = normalize_ttl_days(qs.get('days'))
        if days is None:
            return self.send_json({'ok': False, 'error': '有效期不合法，可选 3/7/30/365 天或永不过期'}, 400)
        expires = 0 if days == 0 else int(time.time()) + days * 86400
        accounts.append({'id': os.urandom(6).hex(), 'name': name, 'salt': salt,
                         'hash': account_hash(salt, pw), 'note': note, 'perms': perms,
                         'created': int(time.time()), 'enabled': True, 'last': 0,
                         'expires': expires})
        accounts_save(accounts)
        ttl_text = '永不过期' if days == 0 else ('%d 天' % days)
        log('  -> 新建访问账号：%s（权限：%s；有效期：%s）'
            % (name, '、'.join(PERM_LABELS[x] for x in perms) or '无', ttl_text))
        self.audit('新建账号', '%s；权限：%s；有效期：%s'
                   % (name, '、'.join(PERM_LABELS[x] for x in perms) or '无', ttl_text))
        return self.send_json({'ok': True, 'id': accounts[-1]['id'], 'expires': expires})

    def api_account_set(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以管理账号'}, 403)
        qs = self.query()
        aid = str(qs.get('id') or '').strip()
        accounts = accounts_load()
        hit = next((a for a in accounts if a.get('id') == aid), None)
        if not hit:
            return self.send_json({'ok': False, 'error': '账号不存在'}, 404)
        # 先做全部参数校验，再落盘，避免中途报错留下半更新的内存状态
        new_name = None
        if 'name' in qs:
            new_name = str(qs.get('name') or '').strip()
            bad = set(' ：:' + chr(9) + chr(10) + chr(13) + '/' + chr(92) + '|<>"' + chr(39))
            if not (2 <= len(new_name) <= 20) or any(ch in bad for ch in new_name):
                return self.send_json({'ok': False, 'error': '账号名需 2-20 个字符，不能含空格或特殊符号'}, 400)
            if any(a.get('name') == new_name and a.get('id') != aid for a in accounts):
                return self.send_json({'ok': False, 'error': '账号已存在'}, 400)
        if qs.get('pass'):
            pw = str(qs.get('pass')).strip()
            if len(pw) < 6:
                return self.send_json({'ok': False, 'error': '密码至少 6 位'}, 400)
        new_days = None
        if 'days' in qs:
            new_days = normalize_ttl_days(qs.get('days'))
            if new_days is None:
                return self.send_json({'ok': False, 'error': '有效期不合法，可选 3/7/30/365 天或永不过期'}, 400)
        if new_name is not None:
            hit['name'] = new_name
        if qs.get('pass'):
            salt = os.urandom(8).hex()
            hit['salt'] = salt
            hit['hash'] = account_hash(salt, pw)
        if 'note' in qs:
            hit['note'] = str(qs.get('note') or '').strip()[:60]
        if 'enabled' in qs:
            v = str(qs.get('enabled')).strip().lower()
            hit['enabled'] = v not in ('0', 'false', 'no', 'off')
        if 'perms' in qs:
            hit['perms'] = normalize_perms(qs.get('perms'))
        if new_days is not None:
            hit['expires'] = 0 if new_days == 0 else int(time.time()) + new_days * 86400
        accounts_save(accounts)
        changes = []
        if new_name is not None:
            changes.append('修改账号名')
        if qs.get('pass'):
            changes.append('重置密码')
        if 'note' in qs:
            changes.append('修改备注')
        if 'enabled' in qs:
            changes.append('启用' if hit.get('enabled', True) else '停用')
        if 'perms' in qs:
            changes.append('权限：' + ('、'.join(PERM_LABELS[x] for x in account_perms(hit)) or '无'))
        if 'days' in qs:
            left = account_days_left(hit)
            changes.append('有效期：' + ('永不过期' if not account_expires(hit)
                                         else ('剩余 %d 天' % left if left else '已过期')))
        log('  -> 修改访问账号：%s（%s）' % (hit.get('name', ''), '，'.join(changes)))
        self.audit('修改账号', '%s；%s' % (hit.get('name', ''), '，'.join(changes)))
        return self.send_json({'ok': True})

    def api_account_del(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以管理账号'}, 403)
        qs = self.query()
        aid = str(qs.get('id') or '').strip()
        accounts = accounts_load()
        left = [a for a in accounts if a.get('id') != aid]
        if len(left) == len(accounts):
            return self.send_json({'ok': False, 'error': '账号不存在'}, 404)
        gone = next((a for a in accounts if a.get('id') == aid), {})
        accounts_save(left)
        log('  -> 删除访问账号：%s' % gone.get('name', aid))
        self.audit('删除账号', gone.get('name', aid))
        return self.send_json({'ok': True})

    def api_account_logins(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看登录记录'}, 403)
        aid = str(self.query().get('account_id') or '').strip()
        rows = _record_load(LOGIN_FILE)
        if aid:
            rows = [x for x in rows if x.get('account_id') == aid]
        rows.reverse()
        try:
            limit = max(1, min(500, int(self.query().get('limit', 200))))
        except ValueError:
            limit = 200
        return self.send_json({'ok': True, 'items': rows[:limit]})

    def api_audit(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看操作记录'}, 403)
        rows = list(reversed(_record_load(AUDIT_FILE)))
        try:
            limit = max(1, min(500, int(self.query().get('limit', 200))))
        except ValueError:
            limit = 200
        return self.send_json({'ok': True, 'items': rows[:limit]})

    def api_root_info(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看共享目录'}, 403)
        return self.send_json({'ok': True, 'path': ROOT})

    def api_root_set(self):
        """切换共享文件夹：立即生效（ROOT 变量），并写入 share_dir.txt 与桌面配置以便重启后仍生效。"""
        global ROOT
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以修改共享目录'}, 403)
        qs = self.query()
        path = str(qs.get('path') or '').strip().strip('"')
        if not path:
            return self.send_json({'ok': False, 'error': '请选择共享文件夹'}, 400)
        path = os.path.abspath(path)
        try:
            os.makedirs(path, exist_ok=True)
            probe = os.path.join(path, '.ps_write_test')
            with open(probe, 'w', encoding='utf-8') as f:
                f.write('ok')
            os.remove(probe)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '目录不可写：%s' % e}, 400)
        try:
            with open(os.path.join(BASE, 'share_dir.txt'), 'w', encoding='utf-8') as f:
                f.write(path)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '保存配置失败：%s' % e}, 500)
        ROOT = path
        os.makedirs(ROOT, exist_ok=True)
        # 同步桌面启动器配置（desktop.json 的 share），下次由启动器拉起服务时沿用
        for cfg_path in (os.path.join(BASE, 'desktop.json'),
                         os.path.join(os.environ.get('APPDATA', ''), '手机互传', 'desktop.json')):
            try:
                if not cfg_path or not os.path.isfile(cfg_path):
                    continue
                with open(cfg_path, encoding='utf-8') as f:
                    cfg = json.load(f)
                if isinstance(cfg, dict):
                    cfg['share'] = path
                    with open(cfg_path, 'w', encoding='utf-8') as f:
                        json.dump(cfg, f, ensure_ascii=False)
            except Exception:
                pass
        log('  -> 共享目录已切换：%s' % ROOT)
        self.audit('切换共享目录', ROOT)
        return self.send_json({'ok': True, 'path': ROOT})

    def api_settings(self):
        """给「设置」页用：返回当前口令码/访客口令的设置状态（不返回明文）与封禁策略。
           仅管理员可调用。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看设置'}, 403)
        token, maxfails, locksec = load_auth()
        return self.send_json({
            'ok': True,
            'has_token': bool(token),
            'has_guest': False,
            'maxfails': maxfails,
            'locksec': locksec,
        })

    def api_settings_set(self):
        """修改口令码 / 访客口令 / 封禁策略。仅管理员可调用。
           改口令码或访客口令时必须传 confirm（当前口令码）二次确认，防止已登录手机被捡走直接改密夺权。
           写回 后台设置.txt 并同步 lock.json（口令码变化时保险箱跟着变）。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以修改设置'}, 403)
        qs = self.query()
        field = (qs.get('field') or '').strip()
        value = (qs.get('value') or '').strip()
        confirm = (qs.get('confirm') or '').strip()

        token, maxfails, locksec = load_auth()

        # 口令类修改：必须二次确认当前口令码
        if field == '访客口令':
            return self.send_json({'ok': False, 'error': '访客口令已取消，请改为创建访问账号并分配权限'}, 400)

        if field == '口令码':
            if not confirm:
                return self.send_json({'ok': False, 'error': '请先输入当前口令码确认'}, 400)
            if not token or not eq(confirm, token):
                log('  !! 改设置二次确认失败：%s（field=%s）' % (self.auth_ip(), field))
                return self.send_json({'ok': False, 'error': '当前口令码不对'}, 403)

        if field == '口令码':
            if not value:
                return self.send_json({'ok': False, 'error': '口令码不能为空'}, 400)
            if len(value) < 8:
                return self.send_json({'ok': False, 'error': '口令码太短，建议 12 位以上'}, 400)
            if not write_settings('口令码', value):
                return self.send_json({'ok': False, 'error': '写入失败：找不到「口令码」配置行'}, 500)
            sync_lock_from_password(value)   # 保险箱 hash 跟随新口令码
            log('  -> 管理员口令码已修改（%s）' % self.auth_ip())
            self.audit('修改管理员密码', '管理员口令已更新')
            return self.send_json({'ok': True, 'changed': '口令码'})

        if field == '封禁':
            mf, ls = _auth_numbers(value, (maxfails, locksec))
            # 数值串要能解析出来才写回（写回用规范化格式）
            if not write_settings('封禁', '%d %d' % (mf, ls)):
                return self.send_json({'ok': False, 'error': '写入失败：找不到「封禁」配置行'}, 500)
            log('  -> 封禁策略已修改为 %d 次/%d 秒（%s）' % (mf, ls, self.auth_ip()))
            self.audit('修改安全策略', '连续输错 %d 次，封禁 %d 秒' % (mf, ls))
            return self.send_json({'ok': True, 'changed': '封禁', 'maxfails': mf, 'locksec': ls})

        return self.send_json({'ok': False, 'error': '未知的设置项'}, 400)

    def api_smb_status(self):
        """返回 SMB 共享与账号的当前状态。仅管理员可调用。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看'}, 403)
        try:
            st = smb_query_state()
        except Exception as e:
            return self.send_json({'ok': False, 'error': '查询失败：%s' % e}, 500)
        return self.send_json({'ok': True, 'share': st['share'], 'account': st['account'],
                               'path': st['path'], 'name': SMB_SHARE_NAME, 'account_name': SMB_ACCOUNT})

    def api_smb_set(self):
        """SMB 开关与账号密码设置。仅管理员。需要电脑上点 UAC 确认框（提权）。
           action: on（开共享）/ off（关共享）/ setpw（改账号密码）"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以操作'}, 403)
        qs = self.query()
        action = (qs.get('action') or '').strip()
        pw = (qs.get('password') or '').strip()
        root = ROOT.replace("'", "''")
        share = SMB_SHARE_NAME.replace("'", "''")
        acct = SMB_ACCOUNT

        if action == 'on':
            # v6.13：共享只授权给专用账号（与 维护\phone-account.ps1 一致），
            # 不再把共享开给 Everyone（局域网里任何能认证的人都能读写）。
            script = (
                "$null = net user '%s' 2>&1\n"
                "if ($LASTEXITCODE -ne 0) { throw ('本机没有 %s 这个账号，请先在电脑上运行 维护\\手机共享账号.cmd') }\n"
                "if (-not (Test-Path -LiteralPath '%s')) { throw ('共享目录不存在：%s') }\n"
                "$full = $env:COMPUTERNAME + '\\%s'\n"
                "$sh = Get-SmbShare -Name '%s' -ErrorAction SilentlyContinue\n"
                "if (-not $sh) {\n"
                "  New-SmbShare -Name '%s' -Path '%s' -FullAccess $full | Out-Null\n"
                "} else {\n"
                "  Revoke-SmbShareAccess -Name '%s' -AccountName 'Everyone' -Force -ErrorAction SilentlyContinue\n"
                "  Grant-SmbShareAccess -Name '%s' -AccountName $full -AccessRight Full -Force | Out-Null\n"
                "}\n"
                "$r = 'ON_OK'\n"
            ) % (acct, acct, root, root, acct, share, share, root, share, share)
            ok, mark, _err = smb_elevated(script)
            good, body = _smb_result(ok, mark, 'ON_OK', 'on')
            with _smb_cache['lock']:
                _smb_cache['state'] = None
            if not good:
                # v6.22 兜底：结果标记没回传时，按实际状态复核，避免「其实成功了却报错」
                try:
                    if smb_query_state()['share']:
                        good, body = True, {'ok': True, 'action': 'on'}
                except Exception:
                    pass
            if not good:
                return self.send_json(body, 500)
            log('  -> 已开启 SMB 共享（仅 %s 可访问）（%s）' % (acct, self.auth_ip()))
            return self.send_json(body)

        if action == 'off':
            script = (
                "$sh = Get-SmbShare -Name '%s' -ErrorAction SilentlyContinue\n"
                "if ($sh) { Remove-SmbShare -Name '%s' -Force }\n"
                "$r = 'OFF_OK'\n"
            ) % (share, share)
            ok, mark, _err = smb_elevated(script)
            good, body = _smb_result(ok, mark, 'OFF_OK', 'off')
            with _smb_cache['lock']:
                _smb_cache['state'] = None
            if not good:
                # v6.22 兜底：结果标记没回传时，按实际状态复核
                try:
                    if not smb_query_state()['share']:
                        good, body = True, {'ok': True, 'action': 'off'}
                except Exception:
                    pass
            if not good:
                return self.send_json(body, 500)
            log('  -> 已关闭 SMB 共享（%s）' % self.auth_ip())
            return self.send_json(body)

        if action == 'setpw':
            if not pw:
                return self.send_json({'ok': False, 'error': '请输入新密码'}, 400)
            if len(pw) < 6:
                return self.send_json({'ok': False, 'error': '密码太短，建议 8 位以上'}, 400)
            # 单引号、反引号、$、双引号等在命令行里有特殊含义，直接拒绝，避免拼接出别的命令
            bad = set('"`$;|&<>%^!') | {chr(39)}
            if any(c in pw for c in bad):
                return self.send_json({'ok': False, 'error': '密码不能含引号、$ ` ; | & < > % ^ ! 等符号'}, 400)
            script = (
                "$null = net user '%s' '%s' 2>&1\n"
                "if ($LASTEXITCODE -ne 0) { throw '密码不符合系统要求，或账号不存在' }\n"
                "$r = 'PW_OK'\n"
            ) % (acct, pw)
            ok, mark, _err = smb_elevated(script)
            good, body = _smb_result(ok, mark, 'PW_OK', 'setpw')
            if not good:
                return self.send_json(body, 500)
            with _smb_cache['lock']:
                _smb_cache['state'] = None
            log('  -> 已重置 SMB 账号密码（%s）' % self.auth_ip())
            return self.send_json(body)

        return self.send_json({'ok': False, 'error': '未知操作'}, 400)

    def api_file_hash(self):
        """文件完整性校验：返回 SHA256。需浏览或下载权限；
           路径经 safe_path 防穿越，私人空间走 guard_lock。"""
        if not self.can('view') and not self.can('download'):
            return self.send_json({'ok': False, 'error': '当前账号没有查看或下载文件权限'}, 403)
        qs = self.query()
        if self.guard_lock([qs.get('path', '')]):
            return
        p = safe_path(qs.get('path', ''))
        if not p or not os.path.isfile(p):
            return self.send_json({'ok': False, 'error': '文件不存在'}, 404)
        try:
            digest = _file_sha256(p)
            size = os.path.getsize(p)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '读取失败：' + oserr_msg(e)}, 500)
        return self.send_json({'ok': True, 'path': rel_of(p),
                               'name': os.path.basename(p), 'size': size,
                               'size_h': human(size), 'sha256': digest})

    def api_list(self):
        if self.need_perm('view'):
            return
        qs = self.query()
        rel = qs.get('path', '')
        if self.guard_lock([rel]):
            return
        p = safe_path(rel)
        if not p or not os.path.isdir(p):
            return self.send_json({'ok': False, 'error': '目录不存在'}, 404)
        entries = []
        try:
            names = os.listdir(p)
        except OSError as e:
            return self.send_json({'ok': False, 'error': str(e)}, 500)
        for n in names:
            fp = os.path.join(p, n)
            try:
                st = os.stat(fp)
            except OSError:
                continue
            is_dir = os.path.isdir(fp)
            ext = os.path.splitext(n)[1].lower()
            is_locked = is_dir and (n == self.lock_dir())
            # 私人空间一律不显示在目录列表里（管理员经「管理员配置」入口进入，避免重复入口）
            if is_locked:
                continue
            item = {
                'name': n,
                'type': 'dir' if is_dir else 'file',
                'size': 0 if is_dir else st.st_size,
                'size_h': '' if is_dir else human(st.st_size),
                'mtime': int(st.st_mtime),
                'image': (not is_dir) and ext in THUMB_EXT,
                'path': rel_of(fp),
            }
            if is_locked:
                item['locked'] = True
            entries.append(item)
        entries.sort(key=lambda e: (0 if e['type'] == 'dir' else 1, e['name'].lower()))
        return self.send_json({'ok': True, 'path': rel_of(p), 'entries': entries})

    def api_deleted(self):
        sweep_deleted()
        entries = []
        total = 0
        try:
            names = os.listdir(DELDIR)
        except OSError:
            names = []
        for n in names:
            p = os.path.join(DELDIR, n)
            try:
                is_dir = os.path.isdir(p)
                st = os.stat(p)
            except OSError:
                continue
            size = 0
            if is_dir:
                for root, _dirs, files in os.walk(p):
                    for f in files:
                        try:
                            size += os.path.getsize(os.path.join(root, f))
                        except OSError:
                            pass
            else:
                size = st.st_size
            try:
                when = datetime.datetime.fromtimestamp(int(n.split('__', 1)[0]) / 1000.0).strftime('%m-%d %H:%M')
            except Exception:
                when = ''
            entries.append({
                'id': n,
                'name': orig_name(n),
                'type': 'dir' if is_dir else 'file',
                'size_h': human(size),
                'deleted_at': when,
            })
            total += size
        entries.sort(key=lambda e: e['id'], reverse=True)
        return self.send_json({'ok': True, 'entries': entries,
                               'total_h': human(total), 'total': total,
                               'retain_days': DEL_RETAIN_DAYS})

    def api_search(self):
        """按文件名搜索；传 scope=content 时同时检索文本文件内容，最多返回 limit 条。"""
        if self.need_perm('view'):
            return
        qs = self.query()
        kw = (qs.get('q') or '').strip()
        if not kw:
            return self.send_json({'ok': False, 'error': '请输入关键词'}, 400)
        try:
            limit = max(1, min(1000, int(qs.get('limit', 300))))
        except ValueError:
            limit = 300
        scope = 'content' if (qs.get('scope') == 'content'
                              or str(qs.get('content', '')).lower() in ('1', 'yes', 'true')) else 'name'
        needle = kw.lower()
        lockd = self.lock_dir()
        allow_locked = bool(lockd) and self.unlocked() and getattr(self, 'role', 'owner') == 'owner'
        out = []
        truncated = False
        scanned = 0
        for root, dirs, files in os.walk(ROOT):
            dirs.sort()
            dirs[:] = [x for x in dirs if x not in ('thumbcache', '_uploadcache', '_zipcache', 'deleted', 'cfgbak')]
            if lockd and not allow_locked and rel_of(root) == '':
                dirs[:] = [x for x in dirs if x != lockd]
            for n in sorted(files):
                fp = os.path.join(root, n)
                hit = needle in n.lower()
                if not hit and scope == 'content' and scanned < 2000:
                    scanned += 1
                    try:
                        if os.path.getsize(fp) <= 2 * 1024 * 1024:
                            with open(fp, 'rb') as f:
                                raw = f.read()
                            if b'\x00' not in raw:
                                for enc in ('utf-8', 'gbk'):
                                    try:
                                        if needle in raw.decode(enc).lower():
                                            hit = True
                                            break
                                    except UnicodeDecodeError:
                                        pass
                    except OSError:
                        pass
                if not hit:
                    continue
                if lockd and not allow_locked:
                    r = rel_of(fp)
                    if r == lockd or r.startswith(lockd + '/'):
                        continue
                try:
                    st = os.stat(fp)
                except OSError:
                    continue
                out.append({
                    'name': n,
                    'type': 'file',
                    'size': st.st_size,
                    'size_h': human(st.st_size),
                    'mtime': int(st.st_mtime),
                    'image': os.path.splitext(n)[1].lower() in IMAGE_EXT,
                    'path': rel_of(fp),
                })
                if len(out) >= limit:
                    truncated = True
                    break
            if truncated:
                break
        out.sort(key=lambda e: e['name'].lower())
        return self.send_json({'ok': True, 'q': kw, 'entries': out, 'scope': scope,
                               'truncated': truncated, 'limit': limit})

    def api_file(self):
        if not self.can('view') and not self.can('download'):
            return self.send_json({'ok': False, 'error': '当前账号没有查看或下载文件权限'}, 403)
        qs = self.query()
        if qs.get('dl') in ('1', 'yes', 'true') and self.need_perm('download'):
            return
        if self.guard_lock([qs.get('path', '')]):
            return
        p = safe_path(qs.get('path', ''))
        if not p or not os.path.isfile(p):
            return self.send_bytes(404, '文件不存在')
        name = os.path.basename(p)
        ctype = mimetypes.guess_type(name)[0] or 'application/octet-stream'
        ext = os.path.splitext(name)[1].lower()
        force_dl = qs.get('dl') in ('1', 'yes', 'true')
        SAFE_INLINE = ('text/plain', 'text/markdown', 'text/csv', 'application/pdf')
        inline = (not force_dl) and (
            ext in IMAGE_EXT or ext in VIDEO_EXT or ext in AUDIO_EXT
            or ctype in SAFE_INLINE
        )
        return self.send_file_part(p, ctype, 'inline' if inline else 'attachment', name,
                                   record_rel=qs.get('path', '') if force_dl else None)

    def api_zip(self):
        """下发服务端已打包好的 ZIP（支持 Range；完整发完即删除）"""
        if self.need_perm('download'):
            return
        sweep_zipcache()
        qs = self.query()
        token = (qs.get('token') or '').strip()
        if not re.match(r'^[0-9a-f]{32}$', token):
            return self.send_bytes(404, '下载地址无效')
        p = os.path.join(ZIPDIR, token + '.zip')
        if not os.path.isfile(p):
            return self.send_bytes(404, '打包文件已过期，请重新下载')
        name = os.path.basename((qs.get('name') or 'download.zip').replace('\\', '/')) or 'download.zip'
        self.send_file_part(p, 'application/zip', 'attachment', name)
        if not self.headers.get('Range'):
            try:
                os.remove(p)
            except OSError:
                pass

    def api_thumb(self):
        if self.need_perm('view'):
            return
        qs = self.query()
        if self.guard_lock([qs.get('path', '')]):
            return
        p = safe_path(qs.get('path', ''))
        size = 240
        try:
            size = max(64, min(640, int(qs.get('s', 240))))
        except ValueError:
            pass
        if not p or not os.path.isfile(p):
            return self.send_bytes(404, 'no')
        data = None
        if os.path.splitext(p)[1].lower() in THUMB_EXT:
            try:
                data = make_thumb(p, size)
            except Exception:
                data = None
        if not data:
            return self.send_bytes(404, 'no thumb')
        return self.send_bytes(200, data, 'image/jpeg', {'Cache-Control': 'max-age=86400'})

    # ---------- POST ----------
    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == '/api/setup':
            return self.api_setup()
        if u.path == '/login':
            return self.login_post()
        if u.path == '/api/dev_claim':
            return self.api_dev_claim()      # 等待授权的设备也要能输入设备码
        if not self.gate(is_page=False):
            self.drain()
            return
        if getattr(self, 'role', 'owner') == 'guest':
            perm = None
            if u.path in ('/api/upload', '/api/upload_init', '/api/upload_chunk'):
                perm = 'upload'
            elif u.path == '/api/download':
                perm = 'download'
            elif u.path == '/api/msg_send':
                perm = 'message'
            elif u.path == '/api/del_req':
                perm = 'view'
            elif u.path == '/api/clipboard':
                perm = 'message'
            elif u.path == '/api/exists':
                perm = 'upload'
            elif u.path == '/api/share_link':
                perm = 'download'
            if perm and not self.can(perm):
                self.close_connection = True
                self.drain()
                return self.send_json({'ok': False, 'error': '当前账号没有「%s」权限' % PERM_LABELS[perm]}, 403)
            if not perm:
                self.close_connection = True
                self.drain()
                return self.send_json({'ok': False, 'error': '当前账号没有后台管理权限'}, 403)
        if u.path == '/api/clipboard':
            return self.api_clipboard_set()
        if u.path == '/api/exists':
            return self.api_exists()
        if u.path == '/api/share_link':
            return self.api_share_link()
        if u.path == '/api/download':
            return self.api_download()
        if u.path == '/api/upload':
            return self.api_upload()
        if u.path == '/api/upload_init':
            return self.api_upload_init()
        if u.path == '/api/upload_chunk':
            return self.api_upload_chunk()
        if u.path == '/api/mkdir':
            return self.api_mkdir()
        if u.path == '/api/delete':
            return self.api_delete()
        if u.path == '/api/del_req':
            return self.api_del_req()
        if u.path == '/api/msg_send':
            return self.api_msg_send()
        if u.path == '/api/msg_delete':
            return self.api_msg_delete()
        if u.path == '/api/del_req_set':
            return self.api_del_req_set()
        if u.path == '/api/rename':
            return self.api_rename()
        if u.path == '/api/move':
            return self.api_move()
        if u.path == '/api/dev_set':
            return self.api_dev_set()
        if u.path == '/api/dev_pin':
            return self.api_dev_pin()
        if u.path == '/api/group_add':
            return self.api_group_add()
        if u.path == '/api/group_rename':
            return self.api_group_rename()
        if u.path == '/api/group_member':
            return self.api_group_member()
        if u.path == '/api/group_del':
            return self.api_group_del()
        if u.path == '/api/dev_strict':
            return self.api_dev_strict()
        if u.path == '/api/ban_set':
            return self.api_ban_set()
        if u.path == '/api/badge_seen':
            return self.api_badge_seen()
        if u.path == '/api/share_info':
            return self.api_share_info()
        if u.path == '/api/settings_set':
            return self.api_settings_set()
        if u.path == '/api/account_add':
            return self.api_account_add()
        if u.path == '/api/account_set':
            return self.api_account_set()
        if u.path == '/api/account_del':
            return self.api_account_del()
        if u.path == '/api/root_set':
            return self.api_root_set()
        if u.path == '/api/smb_set':
            return self.api_smb_set()
        if u.path == '/api/unlock':
            return self.api_unlock()
        if u.path == '/api/lock':
            return self.api_lock()
        if u.path == '/api/restore':
            return self.api_restore()
        if u.path == '/api/purge':
            return self.api_purge()
        return self.send_json({'ok': False, 'error': 'Not found'}, 404)

    def api_download(self):
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 1024 * 1024:
            self.close_connection = True
            return self.send_json({'ok': False, 'error': '下载列表格式不对'}, 400)
        try:
            data = json.loads(self.rfile.read(length).decode('utf-8'))
            paths = data.get('paths')
            if not isinstance(paths, list) or not paths:
                raise ValueError('请选择文件')
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError, AttributeError) as e:
            return self.send_json({'ok': False, 'error': str(e) or '下载列表格式不对'}, 400)

        real_root = os.path.realpath(ROOT)
        if self.guard_lock([x for x in paths if isinstance(x, str)]):
            return
        files = []
        seen = set()
        for rel in paths:
            if not isinstance(rel, str):
                return self.send_json({'ok': False, 'error': '下载路径格式不对'}, 400)
            p = safe_path(rel)
            if not p:
                return self.send_json({'ok': False, 'error': '非法下载路径'}, 400)
            p = os.path.realpath(p)
            if p == real_root or not p.startswith(real_root + os.sep) or not os.path.isfile(p):
                return self.send_json({'ok': False, 'error': '文件不存在或不是普通文件：' + rel}, 400)
            if p not in seen:
                seen.add(p)
                files.append(p)
        if not files:
            return self.send_json({'ok': False, 'error': '请选择文件'}, 400)

        # 只选了一个文件：不打包，直接下发原文件（省时间、省磁盘）
        if len(files) == 1:
            rel = rel_of(files[0])
            name = os.path.basename(files[0])
            log('  -> 单文件下载 %s（%s）' % (rel, human(os.path.getsize(files[0]))))
            return self.send_json({'ok': True, 'single': True, 'name': name,
                                   'url': '/file?path=%s&dl=1' % urllib.parse.quote(rel)})

        common = os.path.commonpath([os.path.dirname(p) for p in files])
        folder = os.path.basename(common.rstrip('\\/')) or 'files'
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        download_name = '%s_%s.zip' % (folder, stamp)
        sweep_zipcache()
        token = hashlib.sha256(('%s|%s|%s|%s' % (time.time(), os.getpid(),
                                                  os.urandom(8).hex(), download_name)
                                ).encode('utf-8')).hexdigest()[:32]
        zpath = os.path.join(ZIPDIR, token + '.zip')
        total = 0
        t0 = time.time()
        try:
            with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, allowZip64=True) as zf:
                for p in files:
                    arcname = os.path.relpath(p, common).replace('\\', '/')
                    ext = os.path.splitext(p)[1].lower()
                    comp = zipfile.ZIP_STORED if ext in PRECOMPRESSED_EXT else zipfile.ZIP_DEFLATED
                    zf.write(p, arcname, compress_type=comp)
            total = os.path.getsize(zpath)
        except (OSError, zipfile.BadZipFile) as e:
            try:
                os.remove(zpath)
            except OSError:
                pass
            log('  !! 打包下载失败 %s' % e)
            return self.send_json({'ok': False, 'error': '打包失败：' + str(e)}, 500)
        log('  -> 打包完成 %d 个文件（%s，耗时 %.1f 秒）'
            % (len(files), human(total), time.time() - t0))
        return self.send_json({'ok': True, 'single': False, 'name': download_name,
                               'size_h': human(total),
                               'url': '/zip?token=%s&name=%s'
                                      % (token, urllib.parse.quote(download_name))})

    def api_upload(self):
        qs = self.query()
        if self.guard_lock([qs.get('path', '')]):
            self.drain()
            return
        guest = getattr(self, 'role', 'owner') == 'guest'
        if guest and not guest_write_ok(qs.get('path', ''), self.dev_id()):
            self.drain()
            return self.send_json({'ok': False,
                                   'error': '访客只能上传到「%s」或所在群文件夹' % GUEST_DIR}, 403)
        try:
            _len = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            _len = 0
        _cap = MAX_GUEST_UPLOAD if guest else MAX_UPLOAD
        if _len > _cap:
            self.drain()
            return self.send_json({'ok': False, 'error': '文件太大，单文件上限 %s' % human(_cap)}, 413)
        folder = safe_path(qs.get('path', ''))
        name = os.path.basename((qs.get('name') or '').strip()) or 'upload.bin'
        mkdir = qs.get('mkdir') in ('1', 'yes', 'true')
        if folder and mkdir and not os.path.isdir(folder):
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError:
                folder = None
        if not folder or not os.path.isdir(folder):
            self.drain()
            return self.send_json({'ok': False, 'error': '目标目录不存在'}, 404)
        try:
            total = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            total = 0
        if total <= 0:
            self.drain()
            return self.send_json({'ok': False, 'error': '没有收到文件内容'}, 400)
        dest = unique_path(folder, name)
        got = 0
        try:
            with open(dest, 'wb') as f:
                left = total
                while left > 0:
                    chunk = self.rfile.read(min(262144, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    got += len(chunk)
                    left -= len(chunk)
        except OSError as e:
            self.drop_partial(dest)
            return self.send_json({'ok': False, 'error': '写入失败：' + oserr_msg(e)}, 500)
        if got != total:
            self.drop_partial(dest)
            self.close_connection = True
            log('  !! 上传不完整 %s：收到 %d / 应为 %d 字节，已丢弃'
                % (rel_of(dest), got, total))
            return self.send_json({
                'ok': False,
                'error': '传输中断：只收到 %s（应为 %s），已丢弃该文件'
                         % (human(got), human(total))
            }, 400)
        log('  -> 上传 %s（%s）' % (rel_of(dest), human(got)))
        transfer_add('upload', rel_of(dest), got, self.actor_name())
        self.notify_upload(rel_of(dest), got)
        try:
            digest = _file_sha256(dest)
        except OSError:
            digest = ''
        return self.send_json({'ok': True, 'name': os.path.basename(dest),
                               'path': rel_of(dest), 'size': got,
                               'sha256': digest})

    def notify_upload(self, rel, size):
        """v6.14：文件传完立刻通知另一头。访客上传 → 管理员；管理员上传 → 自己的其他设备"""
        name = os.path.basename(rel)
        data = {'name': name, 'size': int(size), 'path': rel,
                'dir': os.path.dirname(rel).replace('\\', '/')}
        if getattr(self, 'role', 'owner') == 'guest':
            emit('gup', '访客上传了文件', '%s（%s）' % (name, human(size)), aud='owner',
                 lv='ok', data=data)
        else:
            emit('oup', '你的另一台设备传来了文件', '%s（%s）' % (name, human(size)), aud='owner',
                 lv='ok', data=data, skip=self.dev_id())

    def drop_partial(self, p):
        """删除传输失败留下的半截文件"""
        try:
            os.remove(p)
            log('  !! 已删除不完整文件 %s' % os.path.basename(p))
        except OSError:
            pass

    def api_upload_init(self):
        """开启一次分片上传，返回 upload_id"""
        qs = self.query()
        if self.guard_lock([qs.get('path', '')]):
            self.drain()
            return
        guest = getattr(self, 'role', 'owner') == 'guest'
        if guest and not guest_write_ok(qs.get('path', ''), self.dev_id()):
            self.drain()
            return self.send_json({'ok': False,
                                   'error': '访客只能上传到「%s」或所在群文件夹' % GUEST_DIR}, 403)
        folder = safe_path(qs.get('path', ''))
        name = os.path.basename((qs.get('name') or '').strip()) or 'upload.bin'
        try:
            size = int(qs.get('size') or 0)
        except ValueError:
            size = 0
        if qs.get('mkdir') in ('1', 'yes', 'true') and folder and not os.path.isdir(folder):
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError:
                folder = None
        if not folder or not os.path.isdir(folder):
            return self.send_json({'ok': False, 'error': '目标目录不存在'}, 404)
        if size <= 0:
            return self.send_json({'ok': False, 'error': '文件大小无效'}, 400)
        _cap = MAX_GUEST_UPLOAD if guest else MAX_UPLOAD
        if size > _cap:
            return self.send_json({'ok': False, 'error': '文件太大，单文件上限 %s' % human(_cap)}, 413)
        sweep_uploadcache()
        uid = hashlib.sha256(os.urandom(16)).hexdigest()[:32]
        part, meta = up_paths(uid)
        try:
            with open(part, 'wb'):
                pass
            with open(meta, 'w', encoding='utf-8') as f:
                json.dump({'path': rel_of(folder), 'name': name,
                           'size': size, 'created': time.time()}, f, ensure_ascii=False)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '初始化失败：%s' % e}, 500)
        log('  -> 开始分片上传 %s（%s）id=%s…' % (rel_of(folder) or '/', human(size), uid[:8]))
        return self.send_json({'ok': True, 'upload_id': uid, 'offset': 0, 'size': size})

    def api_upload_status(self):
        """查询某次分片上传已收到多少字节（用于断点续传）"""
        qs = self.query()
        uid = (qs.get('upload_id') or '').strip()
        if not re.match(r'^[0-9a-f]{32}$', uid):
            return self.send_json({'ok': False, 'error': '上传会话无效'}, 400)
        part, meta = up_paths(uid)
        try:
            with open(meta, encoding='utf-8-sig') as f:
                m = json.load(f)
        except (OSError, ValueError):
            return self.send_json({'ok': False, 'error': '上传会话已过期'}, 404)
        try:
            cur = os.path.getsize(part)
        except OSError:
            cur = 0
        return self.send_json({'ok': True, 'offset': cur, 'size': int(m.get('size') or 0)})

    def api_upload_chunk(self):
        """接收一个分片，按 offset 落位；收满后落盘为正式文件"""
        qs = self.query()
        uid = (qs.get('upload_id') or '').strip()
        if not re.match(r'^[0-9a-f]{32}$', uid):
            self.drain()
            return self.send_json({'ok': False, 'error': '上传会话无效'}, 400)
        part, meta = up_paths(uid)
        try:
            with open(meta, encoding='utf-8-sig') as f:
                m = json.load(f)
        except (OSError, ValueError):
            self.drain()
            return self.send_json({'ok': False, 'error': '上传会话已过期，请重新上传'}, 404)
        total = int(m.get('size') or 0)
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            length = 0
        if length <= 0:
            return self.send_json({'ok': False, 'error': '分片内容为空'}, 400)
        try:
            offset = int(qs.get('offset') or 0)
        except ValueError:
            offset = -1
        try:
            cur = os.path.getsize(part)
        except OSError:
            cur = 0
        if offset < 0 or offset > cur or offset + length > total:
            self.drain()
            return self.send_json({'ok': False,
                                   'error': '分片位置不对，应从第 %d 字节继续' % cur,
                                   'offset': cur, 'size': total}, 400)
        wrote = 0
        try:
            with open(part, 'r+b') as f:
                f.seek(offset)
                left = length
                while left > 0:
                    chunk = self.rfile.read(min(262144, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    wrote += len(chunk)
                    left -= len(chunk)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '写入失败：' + oserr_msg(e),
                                   'offset': offset + wrote, 'size': total}, 500)
        if wrote != length:
            self.close_connection = True
            return self.send_json({'ok': False, 'error': '分片未收全',
                                   'offset': offset + wrote, 'size': total}, 400)
        now = offset + wrote
        if now < total:
            return self.send_json({'ok': True, 'done': False,
                                   'offset': now, 'size': total})
        if self.guard_lock([m.get('path', '')]):
            return
        folder = safe_path(m.get('path', ''))
        if not folder or not os.path.isdir(folder):
            return self.send_json({'ok': False, 'error': '目标目录已不存在，请重新上传'}, 404)
        dest = unique_path(folder, os.path.basename(m.get('name') or 'upload.bin'))
        try:
            shutil.move(part, dest)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '落盘失败：' + oserr_msg(e),
                                   'offset': now, 'size': total}, 500)
        try:
            os.remove(meta)
        except OSError:
            pass
        log('  -> 分片上传完成 %s（%s）' % (rel_of(dest), human(total)))
        transfer_add('upload', rel_of(dest), total, self.actor_name())
        self.notify_upload(rel_of(dest), total)
        try:
            digest = _file_sha256(dest)
        except OSError:
            digest = ''
        return self.send_json({'ok': True, 'done': True, 'offset': total, 'size': total,
                               'name': os.path.basename(dest), 'path': rel_of(dest),
                               'sha256': digest})

    def api_mkdir(self):
        qs = self.query()
        folder = safe_path(qs.get('path', ''))
        name = os.path.basename((qs.get('name') or '').strip())
        if not folder or not os.path.isdir(folder) or not name:
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        try:
            os.makedirs(os.path.join(folder, name), exist_ok=False)
        except OSError as e:
            return self.send_json({'ok': False, 'error': str(e)}, 500)
        log('  -> 新建文件夹 %s' % name)
        return self.send_json({'ok': True})

    def api_rename(self):
        qs = self.query()
        if self.guard_lock([qs.get('path', '')]):
            return
        p = safe_path(qs.get('path', ''))
        to = os.path.basename((qs.get('to') or '').strip())
        if not p or not os.path.exists(p) or not to:
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        newp = os.path.join(os.path.dirname(p), to)
        if not safe_path(rel_of(newp)):
            return self.send_json({'ok': False, 'error': '非法名称'}, 400)
        try:
            os.rename(p, newp)
        except OSError as e:
            return self.send_json({'ok': False, 'error': str(e)}, 500)
        log('  -> 重命名 %s => %s' % (rel_of(p), to))
        return self.send_json({'ok': True})

    def api_move(self):
        """把文件/文件夹移动到指定目录"""
        qs = self.query()
        if self.guard_lock([qs.get('path', ''), qs.get('to', '')]):
            return
        src = safe_path(qs.get('path', ''))
        dest_dir = safe_path(qs.get('to', ''))
        if not src or src == ROOT or not os.path.exists(src):
            return self.send_json({'ok': False, 'error': '源文件不存在'}, 400)
        if not dest_dir or not os.path.isdir(dest_dir):
            return self.send_json({'ok': False, 'error': '目标目录不存在'}, 400)
        if dest_dir == src or dest_dir.startswith(src.rstrip('\\/') + os.sep):
            return self.send_json({'ok': False, 'error': '不能移动到自身或子目录'}, 400)
        name = os.path.basename((qs.get('name') or '').strip()) or os.path.basename(src.rstrip('\\/'))
        target = unique_path(dest_dir, name)
        try:
            shutil.move(src, target)
        except OSError as e:
            return self.send_json({'ok': False, 'error': '移动失败：' + oserr_msg(e)}, 500)
        log('  -> 移动 %s => %s' % (rel_of(src), rel_of(target)))
        return self.send_json({'ok': True, 'path': rel_of(target),
                               'name': os.path.basename(target)})

    def api_dev_list(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看设备'}, 403)
        d = dev_load()
        items = []
        for k, v in d['devs'].items():
            ua = v.get('ua') or ''
            info = ua_info(ua)
            lan = v.get('ip', '')
            rip = v.get('rip') or ''
            items.append({
                'id': k,
                'name': v.get('name') or dev_label(ua),
                'note': v.get('note') or '',
                'ip': rip or lan,
                'lan': lan,
                'via': 'tunnel' if (rip and rip != lan) else 'lan',
                'os': info['os'],
                'model': info['model'],
                'browser': info['browser'],
                'state': v.get('state', 'auto'),
                'pinned': bool(v.get('pinned')),
                'code': (v.get('code') or '') if v.get('pinned') else '',
                'fpcount': len(v.get('fps') or []),
                'last': int(v.get('last') or 0),
                'first': int(v.get('first') or 0),
            })
        items.sort(key=lambda x: (0 if x['state'] == 'pending' else 1, -x['last']))
        return self.send_json({'ok': True, 'strict': bool(d.get('strict')),
                               'local': is_local_ip(self.auth_ip()), 'devs': items})

    def api_dev_set(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以管理设备'}, 403)
        qs = self.query()
        devid = (qs.get('id') or '').strip().lower()
        action = (qs.get('action') or '').strip()
        if not re.match(r'^[0-9a-f]{16,64}$', devid) or action not in ('approve', 'deny', 'remove', 'note'):
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        with _dev_lock:
            d = dev_load()
            rec = d['devs'].get(devid)
            if action == 'note':
                if not rec:
                    return self.send_json({'ok': False, 'error': '设备不存在'}, 404)
                rec['note'] = (qs.get('note') or '').strip()[:24]
                d['devs'][devid] = rec
                dev_save(d)
                log('  -> 设备备注：%s' % (rec['note'] or '(已清除)'))
                self.audit('修改设备备注', '%s：%s' % (rec.get('name', devid), rec['note'] or '(已清除)'))
                return self.send_json({'ok': True, 'note': rec['note']})
            if action == 'remove':
                d['devs'].pop(devid, None)
            else:
                if not rec:
                    return self.send_json({'ok': False, 'error': '设备不存在'}, 404)
                rec['state'] = 'approved' if action == 'approve' else 'denied'
                d['devs'][devid] = rec
            dev_save(d)
        log('  -> 设备操作 %s （%s…）' % (action, devid[:8]))
        self.audit('设备操作', '%s（%s）' % (action, devid[:8]))
        # v6.14：审批结果实时回给那台设备（它的页面正停在「等待管理员授权」）
        if action == 'approve':
            emit('devok', '你的设备已获授权', '管理员已允许这台设备访问，页面马上自动进入', aud='dev:' + devid, lv='ok')
        elif action == 'deny':
            emit('devno', '管理员拒绝了这台设备', '如需访问，请联系管理员在「设备」页重新允许', aud='dev:' + devid, lv='danger')
        elif action == 'remove':
            emit('devrm', '这台设备的授权已被移除', '下次访问需要重新获得授权', aud='dev:' + devid, lv='warn')
        return self.send_json({'ok': True})

    def api_dev_pin(self):
        """v6.19：把一台设备标为「固定」，以后换 IP 也能按浏览器指纹认回来。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以固定设备'}, 403)
        qs = self.query()
        devid = (qs.get('id') or '').strip().lower()
        action = (qs.get('action') or '').strip()
        if not re.match(r'^[0-9a-f]{16,64}$', devid) or action not in ('pin', 'unpin'):
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        code = ''
        with _dev_lock:
            d = dev_load()
            rec = d['devs'].get(devid)
            if not rec:
                return self.send_json({'ok': False, 'error': '设备不存在'}, 404)
            if action == 'pin':
                if not rec.get('code'):
                    rec['code'] = os.urandom(6).hex()   # 12 位设备码，供 Cookie 丢失时人工恢复
                rec['pinned'] = True
                code = rec['code']
            else:
                rec['pinned'] = False
                rec.pop('code', None)
            d['devs'][devid] = rec
            dev_save(d)
        log('  -> 设备固定 %s（%s…）' % ('开启' if action == 'pin' else '关闭', devid[:8]))
        self.audit('固定设备', '%s %s' % ('开启' if action == 'pin' else '关闭', devid[:8]))
        return self.send_json({'ok': True, 'code': code})

    def api_dev_claim(self):
        """v6.19：等待页输入设备码，把当前浏览器认回原来那台固定设备。
           放在设备闸门之前，否则等待中的浏览器根本发不出这个请求。"""
        code = (self.query().get('code') or '').strip().lower()
        if not re.fullmatch(r'[0-9a-f]{12}', code):
            return self.send_json({'ok': False, 'error': '设备码为 12 位字母数字'}, 400)
        ip = self.auth_ip()
        now = time.time()
        if now - _claim_try.get(ip, 0) < 2:
            return self.send_json({'ok': False, 'error': '请稍后再试'}, 429)
        _claim_try[ip] = now
        if len(_claim_try) > 500:
            for k in [k for k, v in _claim_try.items() if now - v > 3600]:
                _claim_try.pop(k, None)
        with _dev_lock:
            d = dev_load()
            hit = ''
            for k, v in d['devs'].items():
                if v.get('pinned') and v.get('code') == code:
                    hit = k
                    break
            if not hit:
                log('  !! 设备码恢复失败（%s）' % ip)
                return self.send_json({'ok': False, 'error': '设备码不对，或该设备已取消固定'}, 403)
            cur = self.ensure_dev_id()
            if cur and cur != hit and (d['devs'].get(cur) or {}).get('state') == 'pending':
                d['devs'].pop(cur, None)      # 清掉这次换 IP 产生的临时记录
            d['devs'].setdefault(hit, {})['state'] = 'approved'
            dev_save(d)
        self.new_dev = hit
        dev_touch(hit, ip, self.headers.get('User-Agent'), rip=self.real_ip(), fp=self.dev_fp())
        log('  -> 设备码恢复授权：%s…（%s）' % (hit[:8], ip))
        emit('devmatch', '固定设备恢复授权', '一台设备用设备码认回了原来的固定身份',
             lv='ok', data={'id': hit, 'ip': ip})
        return self.send_json({'ok': True, 'id': hit})

    def api_group_list(self):
        """列分组。管理员看全部；访客只看自己所在的组。"""
        role = getattr(self, 'role', 'owner')
        devid = self.dev_id()
        devs = dev_load()['devs']
        out = []
        for gid, g in group_load()['groups'].items():
            members = g.get('members') or []
            if role == 'guest' and devid not in members:
                continue
            people = []
            for m in members:
                rec = devs.get(m) or {}
                info = ua_info(rec.get('ua') or '')
                people.append({'id': m, 'note': rec.get('note') or '',
                               'name': rec.get('name') or dev_label(rec.get('ua') or ''),
                               'model': info['model'], 'os': info['os']})
            out.append({'id': gid, 'name': g.get('name') or '群组',
                        'dir': g.get('dir') or '', 'members': people,
                        'count': len(members), 'max': GROUP_MAX})
        out.sort(key=lambda x: x['name'])
        return self.send_json({'ok': True, 'groups': out, 'max': GROUP_MAX, 'mydev': devid})

    def api_group_add(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以建群'}, 403)
        name = (self.query().get('name') or '').strip()[:24]
        if not name:
            return self.send_json({'ok': False, 'error': '请填组名'}, 400)
        with _group_lock:
            d = group_load()
            gid = os.urandom(6).hex()
            while gid in d['groups']:
                gid = os.urandom(6).hex()
            d['groups'][gid] = {'name': name, 'members': [], 'dir': group_dir(gid, name),
                                'created': int(time.time())}
            group_save(d)
        log('  -> 新建群组 %s（%s…）' % (name, gid[:8]))
        self.audit('新建群聊', name)
        return self.send_json({'ok': True, 'id': gid, 'dir': d['groups'][gid]['dir']})

    def api_group_rename(self):
        """v6.22 管理员重命名群组。只改显示名，群文件夹路径保持不变，避免历史附件失效。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以重命名群'}, 403)
        qs = self.query()
        gid = (qs.get('id') or '').strip().lower()
        name = (qs.get('name') or '').strip()[:24]
        if not re.match(r'^[0-9a-f]{12}$', gid):
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        if not name:
            return self.send_json({'ok': False, 'error': '请填组名'}, 400)
        with _group_lock:
            d = group_load()
            g = d['groups'].get(gid)
            if not g:
                return self.send_json({'ok': False, 'error': '群组不存在'}, 404)
            old = g.get('name') or ''
            g['name'] = name
            group_save(d)
        log('  -> 重命名群组 %s：%s → %s' % (gid[:8], old, name))
        self.audit('重命名群聊', '%s → %s' % (old, name))
        return self.send_json({'ok': True, 'id': gid, 'name': name})

    def api_group_member(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以管理群成员'}, 403)
        qs = self.query()
        gid = (qs.get('id') or '').strip().lower()
        devid = (qs.get('dev') or '').strip().lower()
        action = (qs.get('action') or '').strip()
        if not re.match(r'^[0-9a-f]{12}$', gid) or not re.match(r'^[0-9a-f]{16,64}$', devid) \
                or action not in ('add', 'remove'):
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        with _group_lock:
            d = group_load()
            g = d['groups'].get(gid)
            if not g:
                return self.send_json({'ok': False, 'error': '群组不存在'}, 404)
            members = g.setdefault('members', [])
            if action == 'add':
                if devid not in members:
                    if len(members) >= GROUP_MAX:
                        return self.send_json({'ok': False, 'error': '每组最多 %d 人' % GROUP_MAX}, 400)
                    if not dev_load()['devs'].get(devid):
                        return self.send_json({'ok': False, 'error': '设备记录不存在'}, 404)
                    members.append(devid)
            elif devid in members:
                members.remove(devid)
            group_save(d)
        log('  -> 群成员 %s：%s…（%d 人）' % (action, devid[:8], len(members)))
        self.audit('管理群成员', '%s %s（%d 人）' % (action, devid[:8], len(members)))
        return self.send_json({'ok': True, 'count': len(members)})

    def api_group_del(self):
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以解散群'}, 403)
        gid = (self.query().get('id') or '').strip().lower()
        if not re.match(r'^[0-9a-f]{12}$', gid):
            return self.send_json({'ok': False, 'error': '参数不对'}, 400)
        with _group_lock:
            d = group_load()
            if gid not in d['groups']:
                return self.send_json({'ok': False, 'error': '群组不存在'}, 404)
            name = d['groups'].pop(gid).get('name') or ''
            group_save(d)
        log('  -> 解散群组 %s（%s…）' % (name, gid[:8]))
        self.audit('解散群聊', name)
        return self.send_json({'ok': True})

    def api_dev_strict(self):
        if not is_local_ip(self.auth_ip()):
            return self.send_json({'ok': False, 'error': '设备管理只能在电脑本机操作'}, 403)
        on = self.query().get('on') in ('1', 'yes', 'true')
        with _dev_lock:
            d = dev_load()
            d['strict'] = on
            dev_save(d)
        log('  -> 设备严格模式 %s' % ('开启' if on else '关闭'))
        self.audit('设备严格模式', '开启' if on else '关闭')
        return self.send_json({'ok': True, 'strict': on})

    def api_ban_list(self):
        """封禁名单：列出 authfails.json 里当前被封禁（until>now）或有过失败记录的 IP。仅管理员。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看封禁名单'}, 403)
        now = time.time()
        bans = []
        for ip, e in (FAILS.data or {}).items():
            remain = max(0, int(float(e.get('until') or 0) - now))
            if remain > 0:
                bans.append({'ip': ip, 'n': int(e.get('n') or 0), 'remain': remain})
        bans.sort(key=lambda x: -x['remain'])
        return self.send_json({'ok': True, 'bans': bans})

    def api_ban_set(self):
        """解封 / 手动封禁某个 IP。仅管理员。action=unban（解封）/ ban（封禁，seconds 默认 3600）。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以操作封禁'}, 403)
        qs = self.query()
        action = (qs.get('action') or '').strip()
        ip = (qs.get('ip') or '').strip()
        if not ip or not re.match(r'^[0-9a-fA-F.:]{3,64}$', ip):
            return self.send_json({'ok': False, 'error': 'IP 格式不对'}, 400)
        if action == 'unban':
            FAILS.clear(ip)
            log('  -> 解封 IP %s（%s）' % (ip, self.auth_ip()))
            self.audit('解封 IP', ip)
            return self.send_json({'ok': True, 'action': 'unban'})
        if action == 'ban':
            try:
                sec = int(qs.get('seconds') or 3600)
            except ValueError:
                sec = 3600
            sec = max(1, min(sec, 86400 * 30))
            FAILS.ban(ip, sec)
            log('  -> 手动封禁 IP %s %d 秒（%s）' % (ip, sec, self.auth_ip()))
            self.audit('封禁 IP', '%s %d 秒' % (ip, sec))
            return self.send_json({'ok': True, 'action': 'ban', 'seconds': sec})
        return self.send_json({'ok': False, 'error': '未知操作'}, 400)

    def api_badge(self):
        """侧边栏角标：待审批的删除申请数 + 访客新上传数。仅管理员。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看'}, 403)
        try:
            pend = sum(1 for x in delreq_load()['items'].values() if x.get('state') == 'pending')
        except (OSError, ValueError):
            pend = 0
        return self.send_json({'ok': True, 'del': pend, 'up': guest_new_uploads()})

    def api_badge_seen(self):
        """管理员看过访客上传目录后，把「新上传」计数清零。仅管理员。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以操作'}, 403)
        if self.query().get('which') == 'up':
            seen_mark_up()
        return self.send_json({'ok': True, 'up': guest_new_uploads()})

    def api_usage(self):
        """共享目录各文件夹大小与磁盘剩余。仅管理员。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看'}, 403)
        return self.send_json(dict({'ok': True}, **calc_usage()))

    def api_qr(self):
        """把一个网址生成二维码 PNG（分享页用）。仅管理员。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看'}, 403)
        text = (self.query().get('text') or '').strip()
        if not text or len(text) > 300 or not re.match(r'^https?://[A-Za-z0-9.\-]+(:\d+)?(/[^\s<>\"]*)?$', text):
            return self.send_json({'ok': False, 'error': '只支持生成网址的二维码'}, 400)
        with _qr_lock:
            png = _qr_cache.get(text)
        if png is None:
            png = make_qr_png(text)
            if not png:
                return self.send_bytes(404, b'qr unavailable', 'text/plain; charset=utf-8')
            with _qr_lock:
                if len(_qr_cache) > 20:
                    _qr_cache.clear()
                _qr_cache[text] = png
        return self.send_bytes(200, png, 'image/png', {'Cache-Control': 'max-age=3600'})

    # ---------- v6.14 实时通知与消息 ----------
    def api_events(self):
        """实时通知长连接（SSE）。已登录即可订阅，不要求设备已授权。
           鉴权单独走一遍：封禁检查 → 口令校验 → 按身份过滤事件（访客收不到管理员才该看的东西）。
           断线重连时浏览器会带 Last-Event-ID，服务端据此补发漏掉的事件。"""
        ip = self.auth_ip()
        self.role = 'owner'
        remain = FAILS.banned(ip)
        if remain > 0:
            return self.send_json({'ok': False, 'error': '已临时封禁，请稍后再试'}, 429,
                                  {'Retry-After': str(remain)})
        token, maxfails, locksec = load_auth()
        guest = load_guest()
        got = self.given_token()
        role = ''
        if got:
            if token and eq(got, token):
                role = 'owner'
            elif guest and eq(got, guest):
                role = 'guest'
        elif not token and not guest:
            role = 'owner'          # 没设口令时人人都是管理员，与 gate() 一致
        if not role:
            if got:
                n, banned, _left = FAILS.fail(ip, maxfails, locksec)
                if banned:
                    emit('ban', '有人被封禁了', '%s 连续输错 %d 次口令，已封禁 %d 秒'
                         % (ip, maxfails, locksec), lv='danger', data={'ip': ip, 'sec': locksec})
                else:
                    emit('pwfail', '有人输错了口令', '%s 已输错 %d 次（满 %d 次封禁）'
                         % (ip, n, maxfails), lv='warn', data={'ip': ip, 'n': n})
            return self.send_json({'ok': False, 'error': '需要口令'}, 401)
        FAILS.clear(ip)
        self.role = role
        devid = self.dev_id()
        qs = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
        q = queue.Queue(maxsize=64)
        with _evt_lock:
            raw = self.headers.get('Last-Event-ID') or qs.get('since') or '0'
            try:
                since = _evt_seq if raw == 'now' else int(raw)   # since=now：页面刚打开，不补发旧的
            except ValueError:
                since = _evt_seq
            same = sum(1 for s in _evt_subs.values() if s['ip'] == ip)
            if same >= SSE_MAX_PER_IP or len(_evt_subs) >= SSE_MAX_ALL:
                return self.send_json({'ok': False, 'error': '打开的页面太多了'}, 429)
            sid = '%s-%s' % (threading.get_ident(), int(time.time() * 1000))
            sub = {'q': q, 'role': role, 'dev': devid, 'ip': ip}
            # 先把漏掉的补进队列，再把订阅挂上去（两步在同一把锁里，不会漏也不会重）
            for e in _evt_ring:
                if e['seq'] > since and _evt_wants(e, role, devid):
                    q.put(_evt_pack(e, role))
            _evt_subs[sid] = sub
            hi = _evt_seq

        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store')
        self.send_header('X-Accel-Buffering', 'no')
        self.send_header('Connection', 'close')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'none'; object-src 'none'; sandbox")
        self.end_headers()
        try:
            self.connection.settimeout(30)      # 对端悄悄消失时别让线程卡死在写上
            self.wfile.write(b'retry: 5000\nevent: hello\ndata: {"hi": %d}\n\n' % hi)
            deadline = time.time() + SSE_MAX_LIFE
            while time.time() < deadline:
                try:
                    item = q.get(timeout=15)
                except queue.Empty:
                    item = b': ping\n\n'   # 心跳：保活，也顺带发现断线
                if isinstance(item, dict):
                    # 下发前按身份整理：访客拿不到 aud/skip 和别人设备号
                    item = ('id: %d\ndata: %s\n\n' % (
                        item['seq'], json.dumps(_evt_pack(item, role), ensure_ascii=False))).encode('utf-8')
                self.wfile.write(item)
        except OSError:
            pass                                # 浏览器关了页面/断网/到点，正常收尾
        finally:
            with _evt_lock:
                _evt_subs.pop(sid, None)
        return

    def api_notify_log(self):
        """「消息」页的「通知记录」：按身份可见的最近通知（新→旧）"""
        try:
            since = int(self.query().get('since') or 0)
        except ValueError:
            since = 0
        return self.send_json({'ok': True, 'items': evt_recent(
            getattr(self, 'role', 'owner'), self.dev_id(), since, 60)})

    def api_desk_notify(self):
        """桌面端托盘提醒专用（v8.0）：仅真正本机回环连接可用。
           公网隧道即使带口令也拿不到；群聊消息不弹托盘，避免打扰。"""
        if not is_loopback(self.auth_ip()):
            return self.send_json({'ok': False, 'error': 'forbidden'}, 403)
        if getattr(self, 'role', '') != 'owner':
            return self.send_json({'ok': False, 'error': 'forbidden'}, 403)
        try:
            since = int(self.query().get('since') or 0)
        except ValueError:
            since = 0
        with _evt_lock:
            top = _evt_seq
            items = []
            for e in _evt_ring:
                if e['seq'] <= since or not _evt_wants(e, 'owner', ''):
                    continue
                if e.get('k') == 'msg' and (e.get('data') or {}).get('scope', '').startswith('g'):
                    continue
                items.append(_evt_pack(e, 'owner'))
        items.reverse()
        return self.send_json({'ok': True, 'seq': top, 'items': items[:20]})

    def api_msgs(self):
        """读取文字消息（时间升序，最近 100 条）：管理员读全部；访客只看得到自己这段对话"""
        role = getattr(self, 'role', 'owner')
        devid = self.dev_id()
        lst = msg_all()
        out = []
        for m in lst[-100:]:
            if not msg_visible(role, devid, m):
                continue
            x = {k: m.get(k, '') for k in ('id', 't', 'frm', 'name', 'text', 'to', 'scope')}
            x['file'] = m.get('file') or {}
            x['t'] = int(x['t'] or 0)
            x['dev'] = (m.get('dev') or '') if role != 'guest' else ''
            out.append(x)
        return self.send_json({'ok': True, 'msgs': out})

    def api_msg_send(self):
        """发一条消息。scope='' 沿用旧逻辑；scope='me' 仅管理员可见；
           scope='g<gid>' 只发给该组成员。attachment 为图片/视频，文件必须已上传到该组目录。"""
        qs = self.query()
        role = getattr(self, 'role', 'owner')
        text = (qs.get('text') or '').replace('\r\n', '\n').replace('\r', '\n')
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text).strip()[:MSG_TEXT_MAX]
        attachment = None
        raw = (qs.get('file') or '').strip()
        if raw:
            try:
                f = json.loads(raw)
            except (ValueError, TypeError):
                return self.send_json({'ok': False, 'error': '附件格式不对'}, 400)
            if not isinstance(f, dict):
                return self.send_json({'ok': False, 'error': '附件格式不对'}, 400)
            attachment = {'path': str(f.get('path') or '')[:400],
                          'name': str(f.get('name') or '')[:120],
                          'kind': str(f.get('kind') or '')[:10]}
            if attachment['kind'] not in ('image', 'video'):
                return self.send_json({'ok': False, 'error': '群里只能发图片和视频'}, 400)
            fp = safe_path(attachment['path'])
            if not fp or not os.path.isfile(fp):
                return self.send_json({'ok': False, 'error': '附件文件不存在'}, 400)
        if not text and not attachment:
            return self.send_json({'ok': False, 'error': '消息是空的'}, 400)
        devid = self.dev_id()
        if not devid:
            return self.send_json({'ok': False, 'error': '浏览器禁用了本地存储，无法识别这台设备'}, 400)
        if not msg_rate_ok(devid):
            return self.send_json({'ok': False, 'error': '发得太快了，歇一会儿再发'}, 429)
        scope = (qs.get('scope') or '').strip().lower()
        if scope == 'me' and role == 'guest':
            return self.send_json({'ok': False, 'error': '访客不能用管理员私密区'}, 403)
        if scope.startswith('g'):
            if not re.match(r'^g[0-9a-f]{12}$', scope):
                return self.send_json({'ok': False, 'error': '群组不存在'}, 400)
            gid = scope[1:]
            grp = group_load()['groups'].get(gid)
            if not grp:
                return self.send_json({'ok': False, 'error': '群组不存在'}, 404)
            if role == 'guest' and devid not in (grp.get('members') or []):
                return self.send_json({'ok': False, 'error': '你不在这个群里'}, 403)
            if attachment and not is_under(attachment['path'], grp.get('dir') or ''):
                return self.send_json({'ok': False, 'error': '附件不在群文件夹里'}, 400)
        to = ''
        if role != 'guest' and not scope:
            to = (qs.get('to') or '').strip().lower()
            if to and not re.match(r'^[0-9a-f]{16,64}$', to):
                return self.send_json({'ok': False, 'error': '接收方不对'}, 400)
            if to == devid:
                to = ''                    # 给自己发 = 发给大家
        name = (dev_load()['devs'].get(devid) or {}).get('note') or dev_label(self.headers.get('User-Agent') or '')
        m = msg_add(role, devid, name, text, to, scope, attachment)
        where = ('→ 私密' if scope == 'me' else '→ 群 ' + scope[1:8] if scope
                 else '→ ' + (to[:8] + '…') if to else '→ 管理员' if role == 'guest' else '→ 大家')
        log('  -> %s 发消息 %s：%s' % ('管理员' if role != 'guest' else '访客',
                                      where, (text or (attachment or {}).get('name', ''))[:40]))
        out = {'ok': True, 'id': m['id'], 't': m['t'], 'frm': m['frm'], 'name': m['name'],
               'text': m['text'], 'to': '', 'dev': '', 'scope': scope,
               'file': attachment or {}}
        if role != 'guest':
            out['to'] = m['to']
            out['dev'] = devid
        return self.send_json(out)

    def api_msg_delete(self):
        """v6.22 管理员清理消息。mode=ids（需 ids[]）/scope（需 scope）/all。
           带图片视频的消息，附件一并移入回收站。"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以清理消息'}, 403)
        qs = self.query()
        mode = (qs.get('mode') or '').strip().lower()
        if qs.get('confirm') != '删除':
            return self.send_json({'ok': False, 'error': '需要确认：请手打「删除」两个字'}, 400)
        if mode == 'ids':
            raw = qs.get('ids') or ''
            # 前端 postJson 直接发 JSON 数组，query() 合并进来后 raw 已是 list；
            # 旧版只接受 JSON 字符串，导致合法勾选被误判为「编号格式不对」。
            if isinstance(raw, list):
                ids = raw
            else:
                try:
                    ids = json.loads(raw)
                except (ValueError, TypeError):
                    return self.send_json({'ok': False, 'error': '编号格式不对'}, 400)
            if not isinstance(ids, list) or not ids or len(ids) > 200:
                return self.send_json({'ok': False, 'error': '一次最多删除 200 条'}, 400)
            ids = [str(x)[:40] for x in ids]
            n, moved = msg_delete(ids=ids)
        elif mode == 'scope':
            scope = qs.get('scope') or ''
            if scope and not (scope == 'me' or re.match(r'^g[0-9a-f]{12}$', scope)):
                return self.send_json({'ok': False, 'error': '分区不对'}, 400)
            n, moved = msg_delete(scope=scope)
        elif mode == 'all':
            n, moved = msg_delete(clear_all=True)
        else:
            return self.send_json({'ok': False, 'error': '清理方式不对'}, 400)
        emit('msgdel', '消息已清理', '删除 %d 条' % n, aud='all', lv='info')
        log('  -> 管理员清理消息 mode=%s 删除 %d 条，附件进回收站 %d 个' % (mode, n, moved))
        return self.send_json({'ok': True, 'deleted': n, 'files': moved})

    def api_delete(self):
        """移到回收文件夹（不再永久删除；需要 confirm=删除）"""
        qs = self.query()
        if qs.get('confirm') != '删除':
            return self.send_json({'ok': False, 'error': '需要确认：请手打「删除」两个字'}, 400)
        if self.guard_lock([qs.get('path', '')]):
            return
        p = safe_path(qs.get('path', ''))
        if not p or p == ROOT or not os.path.exists(p):
            return self.send_json({'ok': False, 'error': '不能删除这个位置'}, 400)
        try:
            dest = move_to_deleted(p)
        except OSError as e:
            return self.send_json({'ok': False, 'error': str(e)}, 500)
        log('  -> 移到回收站 %s => %s' % (rel_of(p), os.path.basename(dest)))
        return self.send_json({'ok': True})

    def api_del_req(self):
        """访客提交删除申请：不直接删，等管理员同意"""
        if getattr(self, 'role', 'owner') != 'guest':
            return self.send_json({'ok': False, 'error': '你是管理员，可以直接删除'}, 400)
        qs = self.query()
        if qs.get('confirm') != '删除':
            return self.send_json({'ok': False, 'error': '需要确认：请手打「删除」两个字'}, 400)
        rel = qs.get('path', '')
        if self.guard_lock([rel]):
            return
        p = safe_path(rel)
        if not p or p == ROOT or not os.path.exists(p):
            return self.send_json({'ok': False, 'error': '这个文件不存在'}, 400)
        rec = {
            'id': str(int(time.time() * 1000)),
            'path': rel_of(p),
            'name': os.path.basename(p.rstrip('\\/')),
            'type': 'dir' if os.path.isdir(p) else 'file',
            'ip': self.client_address[0],
            'dev': dev_label(self.headers.get('User-Agent') or ''),
            'devid': self.dev_id(),
            'time': int(time.time()),
            'state': 'pending',
        }
        rid = delreq_add(rec)
        if not rid:
            return self.send_json({'ok': True, 'pending': True, 'dup': True,
                                   'msg': '这个文件已有一条待批准的申请'})
        log('  -> 访客申请删除 %s（%s）' % (rec['path'], rec['ip']))
        emit('delreq', '访客申请删除文件', '%s' % rec['name'], lv='warn',
             data={'id': rid, 'name': rec['name'], 'path': rec['path'],
                   'by': rec['dev'], 'ip': rec['ip']})
        return self.send_json({'ok': True, 'pending': True,
                               'msg': '已提交，管理员同意后才会删除'})

    def api_del_req_list(self):
        """删除申请列表：管理员可看（电脑或手机），访客看不到"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以查看'}, 403)
        d = delreq_load()
        items = sorted(d['items'].values(), key=lambda x: x.get('time', 0), reverse=True)
        pend = [x for x in items if x.get('state') == 'pending']
        return self.send_json({'ok': True, 'count': len(pend), 'pending': pend, 'recent': items[:20]})

    def api_del_req_set(self):
        """同意/拒绝删除申请：管理员在电脑或手机上操作"""
        if getattr(self, 'role', 'owner') == 'guest':
            return self.send_json({'ok': False, 'error': '只有管理员可以审批'}, 403)
        qs = self.query()
        rid = qs.get('id', '')
        act = qs.get('action', '')
        d = delreq_load()
        rec = d['items'].get(rid)
        if not rec:
            return self.send_json({'ok': False, 'error': '这条申请不存在'}, 404)
        if rec.get('state') != 'pending':
            return self.send_json({'ok': False, 'error': '这条申请已处理过了'}, 400)
        if act == 'reject':
            rec['state'] = 'rejected'
            rec['done'] = int(time.time())
            delreq_save(d)
            log('  -> 管理员拒绝删除 %s' % rec.get('path'))
            if rec.get('devid'):
                emit('delno', '管理员没有同意你的删除申请', rec.get('name', ''), aud='dev:' + rec['devid'], lv='warn')
            return self.send_json({'ok': True})
        if act != 'approve':
            return self.send_json({'ok': False, 'error': '未知操作'}, 400)
        p = safe_path(rec.get('path', ''))
        if not p or not os.path.exists(p):
            rec['state'] = 'gone'
            rec['done'] = int(time.time())
            delreq_save(d)
            return self.send_json({'ok': False, 'error': '文件已经不在了'}, 400)
        try:
            dest = move_to_deleted(p)
        except OSError as e:
            return self.send_json({'ok': False, 'error': oserr_msg(e)}, 500)
        rec['state'] = 'approved'
        rec['done'] = int(time.time())
        delreq_save(d)
        log('  -> 管理员同意删除 %s => %s' % (rec.get('path'), os.path.basename(dest)))
        if rec.get('devid'):
            emit('delok', '管理员同意了你的删除申请', '%s 已移到回收站' % rec.get('name', ''),
                 aud='dev:' + rec['devid'], lv='ok')
        return self.send_json({'ok': True})

    def api_restore(self):
        qs = self.query()
        src = del_id_to_path(qs.get('id', ''))
        if not src:
            return self.send_json({'ok': False, 'error': '回收站里找不到这项'}, 404)
        iid = os.path.basename(src)
        name = orig_name(iid)
        dest = os.path.join(ROOT, name)
        base, ext = os.path.splitext(name)
        n = 1
        while os.path.exists(dest):
            dest = os.path.join(ROOT, '%s(%d)%s' % (base, n, ext))
            n += 1
        try:
            shutil.move(src, dest)
        except OSError as e:
            return self.send_json({'ok': False, 'error': str(e)}, 500)
        log('  -> 从回收站恢复 %s => %s' % (iid, rel_of(dest)))
        return self.send_json({'ok': True, 'restored': rel_of(dest)})

    def api_purge(self):
        qs = self.query()
        if qs.get('confirm') != '删除':
            return self.send_json({'ok': False, 'error': '需要确认：请手打「删除」两个字'}, 400)
        iid = (qs.get('id', '') or '').strip()
        if iid == 'all':
            try:
                for n in os.listdir(DELDIR):
                    p = os.path.join(DELDIR, n)
                    if os.path.isdir(p):
                        shutil.rmtree(p, ignore_errors=True)
                    else:
                        try:
                            os.remove(p)
                        except OSError:
                            pass
            except OSError as e:
                return self.send_json({'ok': False, 'error': str(e)}, 500)
            log('  -> 清空回收站')
            return self.send_json({'ok': True})
        p = del_id_to_path(iid)
        if not p:
            return self.send_json({'ok': False, 'error': '回收站里找不到这项'}, 404)
        try:
            if os.path.isdir(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
        except OSError as e:
            return self.send_json({'ok': False, 'error': str(e)}, 500)
        log('  -> 彻底删除 %s' % iid)
        return self.send_json({'ok': True})

    def drain(self):
        try:
            n = int(self.headers.get('Content-Length') or 0)
            while n > 0:
                chunk = self.rfile.read(min(65536, n))
                if not chunk:
                    break
                n -= len(chunk)
        except Exception:
            pass


class Server(socketserver.ThreadingTCPServer):
    # v6.13：Windows 上 allow_reuse_address=True 会让第二个进程也能绑到同一端口，
    # 新旧两个服务同时抢 8080，手机请求被旧进程接走却查不出原因。现在第二个进程直接启动失败。
    allow_reuse_address = False
    daemon_threads = True


def ensure_tls_cert():
    """准备 HTTPS 证书：优先 PS_TLS_CERT/PS_TLS_KEY，否则在数据目录生成自签证书。"""
    env_cert = (os.environ.get('PS_TLS_CERT') or '').strip()
    env_key = (os.environ.get('PS_TLS_KEY') or '').strip()
    if env_cert or env_key:
        if env_cert and env_key and os.path.isfile(env_cert) and os.path.isfile(env_key):
            return env_cert, env_key
        return None, None
    cert = os.path.join(BASE, 'tls_cert.pem')
    key = os.path.join(BASE, 'tls_key.pem')
    if os.path.isfile(cert) and os.path.isfile(key):
        return cert, key
    if not shutil.which('openssl'):
        return None, None
    try:
        cmd = ['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
               '-keyout', key, '-out', cert, '-days', '3650',
               '-subj', '/CN=PhoneShare',
               '-addext', 'subjectAltName=DNS:localhost,IP:127.0.0.1']
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and os.path.isfile(cert) and os.path.isfile(key):
            return cert, key
    except Exception as e:
        log('  !! 生成自签证书失败：%s' % e)
    return None, None


if __name__ == '__main__':
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('192.168.1.1', 80))
        ip_local = s.getsockname()[0]
        s.close()
    except OSError:
        ip_local = '127.0.0.1'
    GUEST_DIR = load_guest_dir()
    try:
        os.makedirs(os.path.join(ROOT, GUEST_DIR), exist_ok=True)
    except OSError:
        pass
    tok, mf, ls = load_auth()
    FAILS.purge()
    if not os.path.isfile(DEV_FILE):
        dev_save({'strict': False, 'devs': {}})
    sweep_zipcache(0)
    sweep_uploadcache(86400)
    sweep_thumbs()
    sweep_deleted()
    sync_public_addr()
    # 可选 mDNS 局域网发现：手机可用 http://phoneshare.local:端口 访问；
    # PS_MDNS=0 关闭。广播失败（端口占用等）静默跳过，不影响主服务。
    if (os.environ.get('PS_MDNS') or '1').strip() != '0':
        try:
            _start_mdns(ip_local, (os.environ.get('PS_MDNS_NAME') or 'phoneshare').strip())
        except Exception:
            pass
    # 可选 HTTPS：设置 PS_TLS=1 或命令行带 --https 时启用，默认保持明文 HTTP。
    use_tls = ('--https' in sys.argv) or (os.environ.get('PS_TLS') or '').strip() == '1'
    cert_file = key_file = None
    if use_tls:
        cert_file, key_file = ensure_tls_cert()
        if not cert_file:
            log('  !! 已请求 HTTPS 但证书不可用，继续以明文 HTTP 启动')
            use_tls = False
    with Server(('0.0.0.0', PORT), Handler) as httpd:
        raw_sock = httpd.socket
        if use_tls:
            try:
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ctx.load_cert_chain(certfile=cert_file, keyfile=key_file)
                httpd.socket = ctx.wrap_socket(raw_sock, server_side=True)
            except Exception as e:
                httpd.socket = raw_sock
                log('  !! TLS 包裹失败（%s），回退明文 HTTP' % e)
                use_tls = False
        scheme = 'https' if use_tls else 'http'
        log('服务启动 v%s  监听 0.0.0.0:%d  目录 %s  回收站 %s  缩略图 %s  口令 %s  失败策略 %d 次/%d 秒  手机访问 %s://%s:%d'
            % (VERSION, PORT, ROOT, DELDIR, '可用' if HAS_PIL else '不可用', '已启用' if tok else '未设置', mf, ls, scheme, ip_local, PORT))
        httpd.serve_forever()
