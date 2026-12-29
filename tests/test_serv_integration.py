# -*- coding: utf-8 -*-
"""服务端隔离集成测试：PBKDF2 口令兼容升级、文件内容搜索、可选 HTTPS、版本标识。

测试在临时目录启动独立 serve.py 实例，不触碰用户真实数据目录。
运行方式：python -m unittest discover -s tests -v
"""
import http.cookiejar
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER_SCRIPT = os.path.join(REPO, 'server', 'serve.py')


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def wait_ready(url, timeout=20, context=None):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + '/api/setup_status', timeout=1, context=context) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.2)
    return False


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def make_client():
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(_NoRedirect(), urllib.request.HTTPCookieProcessor(jar))
    return opener, jar


def req_json(opener, url, path, payload=None, method=None):
    data = json.dumps(payload).encode('utf-8') if payload is not None else None
    headers = {'Content-Type': 'application/json'} if data else {}
    method = method or ('POST' if data else 'GET')
    req = urllib.request.Request(url + path, data=data, headers=headers, method=method)
    try:
        with opener.open(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode('utf-8')), r.headers
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf-8', 'ignore')
        try:
            return e.code, json.loads(raw), e.headers
        except ValueError:
            return e.code, {'raw': raw}, e.headers


def login(opener, url, user, pw):
    data = urllib.parse.urlencode({'k': pw, 'u': user}).encode('utf-8')
    try:
        with opener.open(url + '/login', data=data, timeout=10) as r:
            code = r.status
            r.read()
    except urllib.error.HTTPError as e:
        code = e.code
        e.read()
    return code


class ServerIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.mkdtemp(prefix='ps_test_http_')
        cls.share = os.path.join(cls.base, 'share')
        os.makedirs(cls.share)
        with open(os.path.join(cls.share, 'report.txt'), 'w', encoding='utf-8') as f:
            f.write('项目进度摘要：本文件用于内容检索验证。\n')
        with open(os.path.join(cls.share, 'notes.txt'), 'w', encoding='utf-8') as f:
            f.write('普通文本，不含特定关键词。\n')
        with open(os.path.join(cls.base, 'desktop.json'), 'w', encoding='utf-8') as f:
            json.dump({'share': cls.share, 'port': 0, 'autostart': False, 'done': True}, f)
        with open(os.path.join(cls.base, '后台设置.txt'), 'w', encoding='utf-8') as f:
            f.write('# isolated test\n口令码：\n封禁：5 300\n')
        cls.port = free_port()
        cls.url = 'http://127.0.0.1:%d' % cls.port
        env = os.environ.copy()
        env['PS_BASE_DIR'] = cls.base
        env.pop('PS_SHARED_SETTINGS', None)
        env.pop('PS_SESSION_KEY', None)
        env.pop('PS_TLS', None)
        cls.proc = subprocess.Popen(
            [sys.executable, SERVER_SCRIPT, str(cls.port), cls.share],
            env=env, cwd=os.path.join(REPO, 'server'),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not wait_ready(cls.url):
            cls.proc.kill()
            raise RuntimeError('isolated server failed to start')

    @classmethod
    def tearDownClass(cls):
        cls.proc.kill()
        try:
            cls.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.proc.terminate()
        shutil.rmtree(cls.base, ignore_errors=True)

    def setUp(self):
        self.opener, self.jar = make_client()
        code, _, _ = req_json(self.opener, self.url, '/api/setup', {'pass': 'AdminPass123!'})
        self.assertIn(code, (200, 409))
        self.assertEqual(login(self.opener, self.url, '', 'AdminPass123!'), 303)

    def test_version_header(self):
        _, _, headers = req_json(self.opener, self.url, '/api/setup_status')
        self.assertTrue(headers.get('Server', '').startswith('PhoneShare/11.2.1'))

    def test_new_account_uses_pbkdf2(self):
        code, obj, _ = req_json(self.opener, self.url, '/api/account_add',
                                {'name': 'hashuser', 'pass': 'secret123',
                                 'perms': ['view', 'upload'], 'days': 7})
        self.assertEqual(code, 200)
        self.assertTrue(obj.get('ok'))
        with open(os.path.join(self.base, '访问账号.json'), encoding='utf-8') as f:
            rows = json.load(f)
        row = next(r for r in rows if r['name'] == 'hashuser')
        self.assertTrue(row['hash'].startswith('pbkdf2$120000$'))
        client, _ = make_client()
        self.assertEqual(login(client, self.url, 'hashuser', 'secret123'), 303)

    def test_legacy_sha256_account_login_and_upgrade(self):
        code, obj, _ = req_json(self.opener, self.url, '/api/account_add',
                                {'name': 'legacyuser', 'pass': 'legacy123',
                                 'perms': ['view'], 'days': 0})
        self.assertEqual(code, 200)
        path = os.path.join(self.base, '访问账号.json')
        with open(path, encoding='utf-8') as f:
            rows = json.load(f)
        row = next(r for r in rows if r['name'] == 'legacyuser')
        import hashlib
        row['hash'] = hashlib.sha256(('%s|%s' % (row['salt'], 'legacy123')).encode('utf-8')).hexdigest()
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False)
        client, _ = make_client()
        self.assertEqual(login(client, self.url, 'legacyuser', 'legacy123'), 303)
        with open(path, encoding='utf-8') as f:
            rows = json.load(f)
        upgraded = next(r for r in rows if r['name'] == 'legacyuser')
        self.assertTrue(upgraded['hash'].startswith('pbkdf2$120000$'))
        client2, _ = make_client()
        self.assertEqual(login(client2, self.url, 'legacyuser', 'legacy123'), 303)

    def test_custom_rename_and_password(self):
        code, obj, _ = req_json(self.opener, self.url, '/api/account_add',
                                {'name': 'olduser', 'pass': 'start123',
                                 'perms': ['view'], 'days': 0})
        self.assertEqual(code, 200)
        aid = obj['id']
        code, obj, _ = req_json(self.opener, self.url, '/api/account_set',
                                {'id': aid, 'name': '自定义成员', 'pass': 'custom456'})
        self.assertEqual(code, 200)
        self.assertTrue(obj.get('ok'))
        with open(os.path.join(self.base, '访问账号.json'), encoding='utf-8') as f:
            rows = json.load(f)
        row = next(r for r in rows if r['id'] == aid)
        self.assertEqual(row['name'], '自定义成员')
        self.assertTrue(row['hash'].startswith('pbkdf2$'))
        client, _ = make_client()
        self.assertEqual(login(client, self.url, '自定义成员', 'custom456'), 303)
        old_client, _ = make_client()
        self.assertNotEqual(login(old_client, self.url, 'olduser', 'start123'), 303)
        code, obj, _ = req_json(self.opener, self.url, '/api/account_add',
                                {'name': 'otherguy', 'pass': 'other123',
                                 'perms': ['view'], 'days': 0})
        self.assertEqual(code, 200)
        code, obj, _ = req_json(self.opener, self.url, '/api/account_set',
                                {'id': aid, 'name': 'otherguy'})
        self.assertEqual(code, 400)
        code, obj, _ = req_json(self.opener, self.url, '/api/account_set',
                                {'id': aid, 'name': '含 空格'})
        self.assertEqual(code, 400)

    def test_search_name_and_content_scope(self):
        code, obj, _ = req_json(self.opener, self.url, '/api/search?q=report')
        self.assertEqual(code, 200)
        names = [e['name'] for e in obj['entries']]
        self.assertIn('report.txt', names)
        self.assertEqual(obj['scope'], 'name')

        code, obj, _ = req_json(self.opener, self.url,
                                '/api/search?q=' + urllib.parse.quote('内容检索验证') + '&scope=content')
        self.assertEqual(code, 200)
        self.assertEqual(obj['scope'], 'content')
        self.assertIn('report.txt', [e['name'] for e in obj['entries']])


class TlsIntegrationTest(unittest.TestCase):
    def test_optional_https(self):
        if not shutil.which('openssl'):
            self.skipTest('openssl unavailable')
        base = tempfile.mkdtemp(prefix='ps_test_tls_')
        share = os.path.join(base, 'share')
        os.makedirs(share)
        with open(os.path.join(base, 'desktop.json'), 'w', encoding='utf-8') as f:
            json.dump({'share': share, 'autostart': False, 'done': True}, f)
        port = free_port()
        url = 'https://127.0.0.1:%d' % port
        env = os.environ.copy()
        env['PS_BASE_DIR'] = base
        env['PS_TLS'] = '1'
        env.pop('PS_SHARED_SETTINGS', None)
        env.pop('PS_SESSION_KEY', None)
        err_path = os.path.join(base, 'stderr.txt')
        with open(err_path, 'wb') as errf:
            proc = subprocess.Popen(
                [sys.executable, SERVER_SCRIPT, str(port), share],
                env=env, cwd=os.path.join(REPO, 'server'),
                stdout=subprocess.DEVNULL, stderr=errf)
        ctx = ssl._create_unverified_context()
        try:
            ready = wait_ready(url, timeout=30, context=ctx)
            if not ready:
                with open(err_path, encoding='utf-8', errors='replace') as f:
                    detail = f.read()[-800:]
                self.fail('HTTPS server not ready; stderr=' + detail)
            self.assertTrue(ready)
            self.assertTrue(os.path.isfile(os.path.join(base, 'tls_cert.pem')))
            self.assertTrue(os.path.isfile(os.path.join(base, 'tls_key.pem')))
        finally:
            proc.kill()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.terminate()
            shutil.rmtree(base, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
