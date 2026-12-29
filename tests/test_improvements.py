# -*- coding: utf-8 -*-
"""改进项测试：DPAPI 留档（注入 fake protector）、mDNS 包构造、
/api/file_hash 权限与路径穿越。非 Windows 也可跑。"""
import hashlib
import importlib.util
import json
import os
import shutil
import socket
import struct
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


creds_store = load_module('creds_store', os.path.join(REPO, 'desktop', 'creds_store.py'))
ps_common = load_module('ps_common', os.path.join(REPO, 'server', 'ps_common.py'))


def fake_protect(plain):
    return b'ENC:' + plain.encode('utf-8')[::-1]


def fake_unprotect(cipher):
    assert cipher.startswith(b'ENC:')
    return cipher[4:][::-1].decode('utf-8')


class CredsStoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='ps_creds_')
        self.path = os.path.join(self.dir, '账号口令.json')
        self.store = creds_store.CredsStore(
            self.path, protector=fake_protect, unprotector=fake_unprotect)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_roundtrip_and_no_plaintext_on_disk(self):
        self.assertTrue(self.store.remember('a1', '小明', 'Secret123!'))
        with open(self.path, encoding='utf-8') as f:
            raw_text = f.read()
        self.assertNotIn('Secret123!', raw_text)
        raw = json.loads(raw_text)
        self.assertEqual(raw['__format__'], 'dpapi-v1')
        loaded = self.store.load()
        self.assertEqual(loaded['a1']['name'], '小明')
        self.assertEqual(loaded['a1']['pass'], 'Secret123!')
        self.assertTrue(self.store.forget('a1'))
        self.assertEqual(self.store.load(), {})

    def test_legacy_plaintext_migrates_on_load(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump({'old1': {'name': '旧账号', 'pass': 'legacy456', 'at': 1}}, f)
        loaded = self.store.load()
        self.assertEqual(loaded['old1']['pass'], 'legacy456')
        with open(self.path, encoding='utf-8') as f:
            raw_text = f.read()
        self.assertNotIn('legacy456', raw_text)
        self.assertEqual(json.loads(raw_text)['__format__'], 'dpapi-v1')
        self.assertEqual(self.store.load()['old1']['pass'], 'legacy456')

    def test_no_encryptor_refuses_plaintext(self):
        store = creds_store.CredsStore(self.path, protector=None, unprotector=None)
        store._protect = store._unprotect = None  # 模拟非 Windows
        self.assertFalse(store.can_encrypt)
        self.assertFalse(store.remember('a1', 'x', 'pw123456'))
        self.assertFalse(os.path.exists(self.path))


class MdnsTest(unittest.TestCase):
    def _query(self, name, qtype=1):
        qname = b''.join(bytes([len(p)]) + p.encode() for p in name.split('.')) + b'\x00'
        return struct.pack('>HHHHHH', 0x1234, 0x0100, 1, 0, 0, 0) + qname + struct.pack('>HH', qtype, 1)

    def test_response_for_phoneshare_local(self):
        resp = ps_common.build_mdns_response(
            self._query('phoneshare.local'), 'phoneshare', '192.168.1.10')
        self.assertIsNotNone(resp)
        self.assertIn(socket.inet_aton('192.168.1.10'), resp)
        flags, ancount = struct.unpack('>HH', resp[2:6])[0], struct.unpack('>H', resp[6:8])[0]
        self.assertTrue(flags & 0x8000)
        self.assertEqual(ancount, 1)

    def test_no_response_for_other_names(self):
        self.assertIsNone(ps_common.build_mdns_response(
            self._query('other.local'), 'phoneshare', '192.168.1.10'))
        self.assertIsNone(ps_common.build_mdns_response(b'garbage', 'phoneshare', '192.168.1.10'))
        self.assertIsNone(ps_common.build_mdns_response(
            self._query('phoneshare.local'), 'phoneshare', 'not-an-ip'))

    def test_file_sha256(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(b'hello phoneshare')
            path = f.name
        try:
            self.assertEqual(ps_common.file_sha256(path),
                             hashlib.sha256(b'hello phoneshare').hexdigest())
        finally:
            os.unlink(path)


# ---- /api/file_hash 黑盒集成（独立临时实例） ----

def _free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


class FileHashApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(REPO, 'tests'))
        import test_serv_integration as tsi
        cls.tsi = tsi
        cls.base = tempfile.mkdtemp(prefix='ps_hash_')
        cls.share = os.path.join(cls.base, 'share')
        os.makedirs(cls.share)
        cls.content = '完整性校验测试内容\n'.encode('utf-8')
        with open(os.path.join(cls.share, 'data.bin'), 'wb') as f:
            f.write(cls.content)
        with open(os.path.join(cls.base, 'secret.txt'), 'w', encoding='utf-8') as f:
            f.write('共享目录外')
        with open(os.path.join(cls.base, 'desktop.json'), 'w', encoding='utf-8') as f:
            json.dump({'share': cls.share, 'port': 0, 'autostart': False, 'done': True}, f)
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
            [sys.executable, os.path.join(REPO, 'server', 'serve.py'), str(cls.port), cls.share],
            env=env, cwd=os.path.join(REPO, 'server'),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not tsi.wait_ready(cls.url):
            cls.proc.kill()
            raise RuntimeError('isolated server failed to start')
        opener, _ = tsi.make_client()
        tsi.req_json(opener, cls.url, '/api/setup', {'pass': 'AdminPass123!'})
        assert tsi.login(opener, cls.url, '', 'AdminPass123!') == 303
        cls.admin = opener
        # 无浏览/下载权限的账号（只有上传）
        code, obj, _ = tsi.req_json(opener, cls.url, '/api/account_add',
                                    {'name': 'uponly', 'pass': 'upload123',
                                     'perms': ['upload'], 'days': 7})
        assert code == 200 and obj.get('ok'), obj

    @classmethod
    def tearDownClass(cls):
        cls.proc.kill()
        try:
            cls.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.proc.terminate()
        shutil.rmtree(cls.base, ignore_errors=True)

    def test_hash_ok_for_admin(self):
        code, obj, _ = self.tsi.req_json(
            self.admin, self.url, '/api/file_hash?path=' + urllib.parse.quote('data.bin'))
        self.assertEqual(code, 200)
        self.assertTrue(obj['ok'])
        self.assertEqual(obj['sha256'], hashlib.sha256(self.content).hexdigest())
        self.assertEqual(obj['size'], len(self.content))

    def test_path_traversal_blocked(self):
        for evil in ('../secret.txt', '..%2fsecret.txt', '/etc/passwd'):
            code, obj, _ = self.tsi.req_json(
                self.admin, self.url,
                '/api/file_hash?path=' + urllib.parse.quote(evil, safe=''))
            self.assertIn(code, (400, 403, 404), evil)
            self.assertFalse(obj.get('ok'), evil)

    def test_no_view_perm_forbidden(self):
        client, _ = self.tsi.make_client()
        self.assertEqual(self.tsi.login(client, self.url, 'uponly', 'upload123'), 303)
        code, obj, _ = self.tsi.req_json(
            client, self.url, '/api/file_hash?path=' + urllib.parse.quote('data.bin'))
        self.assertEqual(code, 403)
        self.assertFalse(obj.get('ok'))

    def test_unauthenticated_blocked(self):
        client, _ = self.tsi.make_client()
        code, obj, _ = self.tsi.req_json(
            client, self.url, '/api/file_hash?path=' + urllib.parse.quote('data.bin'))
        self.assertIn(code, (401, 403, 302, 303))
        self.assertFalse(obj.get('ok'))


if __name__ == '__main__':
    unittest.main()
