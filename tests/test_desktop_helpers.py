# -*- coding: utf-8 -*-
"""桌面端纯函数与仓库安全约束测试（不启动 Win32 GUI）。"""
import ast
import os
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESKTOP_APP = os.path.join(REPO, 'desktop', 'desktop_app.py')
INSTALLER = os.path.join(REPO, 'desktop', 'installer.py')


def load_functions(path, names, extra_globals=None):
    with open(path, encoding='utf-8') as f:
        tree = ast.parse(f.read(), filename=path)
    keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    mod = ast.Module(body=keep, type_ignores=[])
    ns = {'os': os}
    if extra_globals:
        ns.update(extra_globals)
    exec(compile(mod, path, 'exec'), ns)
    return ns


class DesktopHelpersTest(unittest.TestCase):
    def test_collect_dropped_files_preserves_tree(self):
        ns = load_functions(DESKTOP_APP, ['collect_dropped_files'])
        fn = ns['collect_dropped_files']
        with tempfile.TemporaryDirectory(prefix='ps_drop_') as root:
            folder = os.path.join(root, '项目资料')
            sub = os.path.join(folder, '子目录')
            os.makedirs(sub)
            with open(os.path.join(root, 'top.txt'), 'w', encoding='utf-8') as f:
                f.write('a')
            with open(os.path.join(folder, 'a.txt'), 'w', encoding='utf-8') as f:
                f.write('b')
            with open(os.path.join(sub, 'b.txt'), 'w', encoding='utf-8') as f:
                f.write('c')
            entries, dirs = fn([os.path.join(root, 'top.txt'), folder])
            self.assertEqual(dirs, 1)
            rels = sorted(rel for _, rel in entries)
            self.assertEqual(rels, ['', '项目资料', '项目资料/子目录'])
            self.assertTrue(all(os.path.isfile(fp) for fp, _ in entries))
            names = sorted(os.path.basename(fp) for fp, _ in entries)
            self.assertEqual(names, ['a.txt', 'b.txt', 'top.txt'])

    def test_msg_struct_has_lprivate(self):
        # MSG 缺 lPrivate 会让 GetMessageW 越界写堆，随机 access violation
        with open(DESKTOP_APP, encoding='utf-8') as f:
            text = f.read()
        i = text.index('class MSG')
        self.assertIn('lPrivate', text[i:i + 400])

    def test_no_hardcoded_drive_path_in_desktop_app(self):
        with open(DESKTOP_APP, encoding='utf-8') as f:
            text = f.read()
        self.assertNotIn(r'D:\Program Files', text)
        self.assertNotIn('C:' + os.sep + 'Users', text)

    def test_installer_default_dir_prefers_drive_with_program_files(self):
        ns = load_functions(INSTALLER, ['default_dir'], {'APP': '手机互传'})
        fn = ns['default_dir']
        real_isdir = os.path.isdir

        def fake_isdir(p):
            if p == 'D:\\':
                return True
            return real_isdir(p)

        ns['os'] = type('FakeOS', (), {'path': type('FakePath', (), {
            'isdir': staticmethod(fake_isdir),
            'join': staticmethod(os.path.join),
        })})()
        self.assertEqual(fn(), os.path.join('D:\\', 'Program Files (x86)', '手机互传'))

    def test_custom_account_entry_present(self):
        with open(DESKTOP_APP, encoding='utf-8') as f:
            text = f.read()
        for needle in ('def account_custom_dialog', 'def admin_account_custom',
                       "'custom:' + aid", "'自定义账号'"):
            self.assertIn(needle, text)

    def test_more_menu_all_actions_reachable_and_no_stale_input_done(self):
        with open(DESKTOP_APP, encoding='utf-8') as f:
            text = f.read()
        # 更多菜单 9 项的 action key 必须都能在 account_row_action 分发到
        menu = text[text.index('def account_more_menu'):text.index('def account_row_action')]
        dispatch = text[text.index('def account_row_action'):text.index('def load_devices')]
        for key in ('randpw', 'custom', 'pw', 'perms', 'ttl', 'note',
                    'logins', 'toggle', 'del'):
            self.assertIn("'%s:' + aid" % key, menu)
            self.assertIn("action == '%s'" % key, dispatch)
        # 菜单销毁不得投递 WM_INPUT_DONE，否则回调打开的模态对话框
        # 会误吞残留消息立刻退出（点「自定义账号」没反应）
        proc = text[text.index('def menu_proc'):text.index('def open_popup_menu')]
        self.assertNotIn('PostMessageW', proc)

    def test_gitignore_blocks_sensitive_and_tls_files(self):
        with open(os.path.join(REPO, '.gitignore'), encoding='utf-8') as f:
            rules = [line.strip() for line in f if line.strip()]
        for needed in ('.session_key', '账号口令.json', 'tls_cert.pem', 'tls_key.pem', 'server.log'):
            self.assertIn(needed, rules)


if __name__ == '__main__':
    unittest.main()
