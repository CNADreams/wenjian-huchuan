# -*- coding: utf-8 -*-
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'desktop'))

import main as entry
from ps_desktop_common import build_update_script


class ParseModeTest(unittest.TestCase):
    def test_launcher_default(self):
        self.assertEqual(entry.parse_mode(['手机互传.exe']), ('launcher', []))
        self.assertEqual(entry.parse_mode(['x', '--background']),
                         ('launcher', ['--background']))

    def test_service(self):
        self.assertEqual(entry.parse_mode(['x', '--service', '8080', 'D:/share']),
                         ('service', ['8080', 'D:/share']))

    def test_desktop(self):
        self.assertEqual(
            entry.parse_mode(['x', '--desktop', '--url=http://127.0.0.1:8080']),
            ('desktop', ['--url=http://127.0.0.1:8080']))


class SingleFileUpdateScriptTest(unittest.TestCase):
    def test_single_exe_script(self):
        with tempfile.TemporaryDirectory() as td:
            staged = os.path.join(td, 'staged')
            install = os.path.join(td, 'install')
            os.makedirs(staged)
            os.makedirs(install)
            open(os.path.join(staged, '手机互传.exe'), 'wb').close()
            script = build_update_script(staged, install, '手机互传.exe', pid=123)
            self.assertIn('taskkill /IM "手机互传.exe" /F', script)
            self.assertIn('.bak', script)          # 备份与回滚
            self.assertIn('copy /y', script)
            self.assertNotIn('xcopy', script)      # 不整目录覆盖


if __name__ == '__main__':
    unittest.main()
