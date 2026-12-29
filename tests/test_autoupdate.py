# -*- coding: utf-8 -*-
import hashlib
import io
import os
import sys
import tempfile
import unittest
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'desktop'))
import ps_desktop_common as desk  # noqa: E402
from version import VERSION  # noqa: E402

OFFICIAL = 'https://github.com/CNADreams/wenjian-huchuan/releases/download/v99.0.0/'


def fake_release(pkg_url=OFFICIAL + 'PhoneShare-v99.0.0-win.zip'):
    return desk.parse_release_full({
        'tag_name': 'v99.0.0', 'name': '手机互传 v99.0.0',
        'html_url': 'https://github.com/CNADreams/wenjian-huchuan/releases',
        'body': '更新日志示例',
        'assets': [
            {'name': 'PhoneShare-v99.0.0-win.zip',
             'browser_download_url': pkg_url, 'size': 123},
            {'name': 'SHA256SUMS',
             'browser_download_url': OFFICIAL + 'SHA256SUMS', 'size': 90},
            {'name': 'other.exe',
             'browser_download_url': OFFICIAL + 'other.exe', 'size': 1},
        ]})


class TestAutoUpdate(unittest.TestCase):
    def test_version_single_source(self):
        self.assertTrue(desk.parse_version(VERSION))

    def test_release_parse_and_asset_select(self):
        rel = fake_release()
        self.assertEqual(rel['tag'], '99.0.0')
        self.assertEqual(rel['body'], '更新日志示例')
        pkg, sums = desk.select_update_asset(rel)
        self.assertEqual(pkg['name'], 'PhoneShare-v99.0.0-win.zip')
        self.assertEqual(sums['name'], 'SHA256SUMS')
        self.assertTrue(desk.is_newer(rel['tag'], VERSION))

    def test_non_official_asset_rejected(self):
        rel = fake_release('https://evil.example.com/PhoneShare-v99.0.0-win.zip')
        pkg, _ = desk.select_update_asset(rel)
        self.assertIsNone(pkg)
        with self.assertRaises(ValueError):
            desk.download_file('https://evil.example.com/x.zip',
                               os.path.join(tempfile.mkdtemp(), 'x.zip'))

    def test_sha256_verify(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'PhoneShare-v99.0.0-win.zip')
            with open(p, 'wb') as f:
                f.write(b'hello')
            good = hashlib.sha256(b'hello').hexdigest()
            sums = '%s  PhoneShare-v99.0.0-win.zip\n' % good
            self.assertEqual(
                desk.parse_sha256sums(sums, 'PhoneShare-v99.0.0-win.zip'), good)
            self.assertTrue(desk.verify_package(p, good))
            self.assertFalse(desk.verify_package(p, '0' * 64))
            self.assertFalse(desk.verify_package(p, None))

    def test_download_progress(self):
        class Resp(io.BytesIO):
            headers = {'Content-Length': '5'}
            def __enter__(self): return self
            def __exit__(self, *a): pass
        class Opener:
            def open(self, req, timeout=0): return Resp(b'hello')
        seen = []
        with tempfile.TemporaryDirectory() as d:
            dest = os.path.join(d, 'x.zip')
            desk.download_file(OFFICIAL + 'PhoneShare-v99.0.0-win.zip', dest,
                               progress=lambda a, b: seen.append((a, b)),
                               opener=Opener())
            with open(dest, 'rb') as f:
                self.assertEqual(f.read(), b'hello')
        self.assertEqual(seen[-1], (5, 5))

    def test_safe_extract_blocks_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            zp = os.path.join(d, 'u.zip')
            with zipfile.ZipFile(zp, 'w') as z:
                z.writestr('../evil.txt', 'x')
            with self.assertRaises(ValueError):
                desk.safe_extract(zp, os.path.join(d, 'out'))
            zp2 = os.path.join(d, 'ok.zip')
            with zipfile.ZipFile(zp2, 'w') as z:
                z.writestr('手机互传.exe', 'x')
            self.assertEqual(desk.safe_extract(zp2, os.path.join(d, 'out2')), 1)

    def test_update_script(self):
        s = desk.build_update_script(r'C:\tmp\staged', r'D:\PhoneShare',
                                     '手机互传.exe', pid=4242)
        self.assertIn('4242', s)
        self.assertIn('.phoneshare-backup', s)
        self.assertIn('xcopy', s)
        self.assertIn('手机互传.exe', s)
        self.assertIn('errorlevel 1', s)  # 失败回滚分支


if __name__ == '__main__':
    unittest.main()
