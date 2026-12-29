# -*- coding: utf-8 -*-
"""第二轮改进测试：分享签名/剪贴板校验/主题与版本纯函数 +
剪贴板、增量备份查询、传输历史、分享链接、PWA 的黑盒集成。"""
import hashlib
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.parse
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ps_common = load_module('ps_common', os.path.join(REPO, 'server', 'ps_common.py'))
desk = load_module('ps_desktop_common',
                   os.path.join(REPO, 'desktop', 'ps_desktop_common.py'))


class ShareTokenTest(unittest.TestCase):
    KEY = b'k' * 32

    def test_roundtrip(self):
        tok = ps_common.make_share_token(self.KEY, '照片/a.jpg', 9999999999)
        self.assertEqual(ps_common.parse_share_token(self.KEY, tok), '照片/a.jpg')

    def test_expired_and_tampered(self):
        tok = ps_common.make_share_token(self.KEY, 'a.txt', 1000)
        self.assertIsNone(ps_common.parse_share_token(self.KEY, tok, now=2000))
        good = ps_common.make_share_token(self.KEY, 'a.txt', 9999999999)
        body, mac = good.rsplit('.', 1)
        self.assertIsNone(ps_common.parse_share_token(self.KEY, body + '.' + '0' * 64))
        self.assertIsNone(ps_common.parse_share_token(b'x' * 32, good))
        self.assertIsNone(ps_common.parse_share_token(self.KEY, 'garbage'))
        self.assertIsNone(ps_common.parse_share_token(self.KEY, ''))

    def test_traversal_path_rejected(self):
        tok = ps_common.make_share_token(self.KEY, '../secret.txt', 9999999999)
        self.assertIsNone(ps_common.parse_share_token(self.KEY, tok))

    def test_hours(self):
        self.assertEqual(ps_common.normalize_share_hours(None), 24)
        self.assertEqual(ps_common.normalize_share_hours('48'), 48)
        self.assertIsNone(ps_common.normalize_share_hours('0'))
        self.assertIsNone(ps_common.normalize_share_hours('99999'))
        self.assertIsNone(ps_common.normalize_share_hours('abc'))


class ClipboardValidateTest(unittest.TestCase):
    def test_limits(self):
        self.assertTrue(ps_common.validate_clipboard_text('你好')[0])
        self.assertFalse(ps_common.validate_clipboard_text('')[0])
        self.assertFalse(ps_common.validate_clipboard_text('   ')[0])
        self.assertFalse(ps_common.validate_clipboard_text(None)[0])
        self.assertFalse(ps_common.validate_clipboard_text('x' * 20001)[0])
        self.assertTrue(ps_common.validate_clipboard_text('x' * 20000)[0])


class DesktopCommonTest(unittest.TestCase):
    def test_theme_resolve(self):
        self.assertEqual(desk.resolve_theme('dark', sys_dark=False), 'dark')
        self.assertEqual(desk.resolve_theme('light', sys_dark=True), 'light')
        self.assertEqual(desk.resolve_theme('system', sys_dark=True), 'dark')
        self.assertEqual(desk.resolve_theme('system', sys_dark=False), 'light')
        self.assertEqual(desk.resolve_theme('bogus', sys_dark=True), 'dark')
        self.assertNotEqual(desk.palette_for('dark')['BG'],
                            desk.palette_for('light')['BG'])

    def test_version_compare(self):
        self.assertTrue(desk.is_newer('v11.3.0', '11.2.1'))
        self.assertTrue(desk.is_newer('12.0', '11.9.9'))
        self.assertFalse(desk.is_newer('11.2.1', '11.2.1'))
        self.assertFalse(desk.is_newer('11.2', '11.2.1'))
        self.assertFalse(desk.is_newer('garbage', '11.2.1'))

    def test_parse_release_and_check(self):
        rel = desk.parse_release({'tag_name': 'v11.3.0', 'name': 'x',
                                  'html_url': 'https://example.com/r'})
        self.assertEqual(rel['tag'], '11.3.0')
        self.assertIsNone(desk.parse_release({'tag_name': 'nightly'}))
        self.assertIsNone(desk.parse_release(None))

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps({'tag_name': 'v99.0.0',
                                   'html_url': 'https://example.com/r'}).encode()

        class FakeOpener:
            def open(self, req, timeout=None):
                return FakeResp()

        got = desk.check_update('11.2.1', opener=FakeOpener())
        self.assertEqual(got['tag'], '99.0.0')

        class BoomOpener:
            def open(self, req, timeout=None):
                raise OSError('offline')

        self.assertIsNone(desk.check_update('11.2.1', opener=BoomOpener()))


def _free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


class V2ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(REPO, 'tests'))
        import test_serv_integration as tsi
        cls.tsi = tsi
        cls.base = tempfile.mkdtemp(prefix='ps_v2_')
        cls.share = os.path.join(cls.base, 'share')
        os.makedirs(cls.share)
        cls.content = b'phoneshare v2 content'
        with open(os.path.join(cls.share, 'data.bin'), 'wb') as f:
            f.write(cls.content)
        with open(os.path.join(cls.base, 'desktop.json'), 'w', encoding='utf-8') as f:
            json.dump({'share': cls.share, 'port': 0, 'autostart': False,
                       'done': True}, f)
        with open(os.path.join(cls.base, '后台设置.txt'), 'w', encoding='utf-8') as f:
            f.write('# isolated test\n口令码：\n封禁：5 300\n')
        cls.port = _free_port()
        cls.url = 'http://127.0.0.1:%d' % cls.port
        env = os.environ.copy()
        env['PS_BASE_DIR'] = cls.base
        env['PS_MDNS'] = '0'
        for k in ('PS_SHARED_SETTINGS', 'PS_SESSION_KEY', 'PS_TLS'):
            env.pop(k, None)
        cls.proc = subprocess.Popen(
            [sys.executable, os.path.join(REPO, 'server', 'serve.py'),
             str(cls.port), cls.share],
            env=env, cwd=os.path.join(REPO, 'server'),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not tsi.wait_ready(cls.url):
            cls.proc.kill()
            raise RuntimeError('isolated server failed to start')
        opener, _ = tsi.make_client()
        tsi.req_json(opener, cls.url, '/api/setup', {'pass': 'AdminPass123!'})
        assert tsi.login(opener, cls.url, '', 'AdminPass123!') == 303
        cls.admin = opener
        # 只有浏览权限的账号：不能写剪贴板/备份查询/分享
        code, obj, _ = tsi.req_json(opener, cls.url, '/api/account_add',
                                    {'name': 'viewonly', 'pass': 'view12345',
                                     'perms': ['view'], 'days': 7})
        assert code == 200 and obj.get('ok'), obj
        client, _ = tsi.make_client()
        assert tsi.login(client, cls.url, 'viewonly', 'view12345') == 303
        cls.viewer = client

    @classmethod
    def tearDownClass(cls):
        cls.proc.kill()
        try:
            cls.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.proc.terminate()
        shutil.rmtree(cls.base, ignore_errors=True)

    def raw_get(self, opener, path):
        try:
            with opener.open(self.url + path, timeout=10) as r:
                return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers

    def test_pwa_assets_public(self):
        anon, _ = self.tsi.make_client()
        code, body, headers = self.raw_get(anon, '/manifest.webmanifest')
        self.assertEqual(code, 200)
        manifest = json.loads(body.decode('utf-8'))
        self.assertEqual(manifest['display'], 'standalone')
        self.assertTrue(manifest['icons'])
        code, body, _ = self.raw_get(anon, '/sw.js')
        self.assertEqual(code, 200)
        self.assertIn(b'/api/', body)  # SW 明确跳过 API
        code, body, headers = self.raw_get(anon, '/icon-192.png')
        self.assertEqual(code, 200)
        self.assertTrue(body.startswith(b'\x89PNG'))
        self.assertIn('image/png', headers.get('Content-Type', ''))

    def test_clipboard_roundtrip_and_limits(self):
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/clipboard',
                                         {'text': '手机发来的文字'})
        self.assertEqual(code, 200)
        self.assertTrue(obj['ok'])
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/clipboard')
        self.assertTrue(obj['ok'])
        self.assertEqual(obj['items'][0]['text'], '手机发来的文字')
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/clipboard',
                                         {'text': 'x' * 20001})
        self.assertEqual(code, 400)
        self.assertFalse(obj['ok'])
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/clipboard',
                                         {'text': '  '})
        self.assertEqual(code, 400)

    def test_clipboard_perm(self):
        # 只有浏览权限：可读不可写
        code, obj, _ = self.tsi.req_json(self.viewer, self.url, '/api/clipboard')
        self.assertEqual(code, 200)
        code, obj, _ = self.tsi.req_json(self.viewer, self.url, '/api/clipboard',
                                         {'text': 'hi'})
        self.assertEqual(code, 403)
        anon, _ = self.tsi.make_client()
        code, obj, _ = self.tsi.req_json(anon, self.url, '/api/clipboard')
        self.assertIn(code, (401, 403, 302, 303))

    def test_exists_incremental(self):
        digest = hashlib.sha256(self.content).hexdigest()
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/exists', {
            'dir': '', 'items': [
                {'name': 'data.bin', 'size': len(self.content)},
                {'name': 'data.bin', 'size': 999},
                {'name': 'data.bin', 'size': len(self.content), 'sha256': digest},
                {'name': 'data.bin', 'size': len(self.content), 'sha256': '0' * 64},
                {'name': 'nope.jpg', 'size': 10},
            ]})
        self.assertEqual(code, 200)
        self.assertEqual(obj['exists'], [True, False, True, False, False])
        code, obj, _ = self.tsi.req_json(self.viewer, self.url, '/api/exists',
                                         {'dir': '', 'items': []})
        self.assertEqual(code, 403)

    def test_share_link_download_and_expiry(self):
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/share_link',
                                         {'path': 'data.bin', 'hours': 1})
        self.assertEqual(code, 200)
        self.assertTrue(obj['ok'])
        path = urllib.parse.urlparse(obj['url']).path
        anon, _ = self.tsi.make_client()
        code, body, _ = self.raw_get(anon, path)
        self.assertEqual(code, 200)
        self.assertEqual(body, self.content)
        # 篡改签名
        code, _, _ = self.raw_get(anon, path[:-4] + '0000')
        self.assertEqual(code, 403)
        # 过期 token（用服务端同款签名逻辑在本地构造过期签名需密钥，
        # 这里验证非法有效期被拒 + 纯函数过期已在 ShareTokenTest 覆盖）
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/share_link',
                                         {'path': 'data.bin', 'hours': 0})
        self.assertEqual(code, 400)
        code, obj, _ = self.tsi.req_json(self.viewer, self.url, '/api/share_link',
                                         {'path': 'data.bin', 'hours': 1})
        self.assertEqual(code, 403)
        code, obj, _ = self.tsi.req_json(self.admin, self.url, '/api/share_link',
                                         {'path': '../secret', 'hours': 1})
        self.assertIn(code, (400, 403, 404))

    def test_transfer_history_records(self):
        # 上传一个文件（原始 body）
        req = urllib.request.Request(
            self.url + '/api/upload?path=&name=hist.txt',
            data=b'history-test', method='POST')
        with self.admin.open(req, timeout=10) as r:
            obj = json.loads(r.read().decode('utf-8'))
        self.assertTrue(obj['ok'])
        # 下载它
        code, body, _ = self.raw_get(
            self.admin, '/file?path=hist.txt&dl=1')
        self.assertEqual(code, 200)
        self.assertEqual(body, b'history-test')
        # 下载记录在服务端发完文件后落盘，稍等其写入
        obj = {}
        for _ in range(20):
            code, obj, _ = self.tsi.req_json(self.admin, self.url,
                                             '/api/transfer_history')
            if any(it['kind'] == 'download' and it['name'] == 'hist.txt'
                   for it in obj.get('items', [])):
                break
            time.sleep(0.1)
        self.assertTrue(obj['ok'])
        kinds = {(it['kind'], it['name']) for it in obj['items']}
        self.assertIn(('upload', 'hist.txt'), kinds)
        self.assertIn(('download', 'hist.txt'), kinds)
        # 非管理员不可看
        code, obj, _ = self.tsi.req_json(self.viewer, self.url,
                                         '/api/transfer_history')
        self.assertEqual(code, 403)


if __name__ == '__main__':
    unittest.main()
