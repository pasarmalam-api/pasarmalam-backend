"""Build a reviewed-only Git patch and hosted admin ZIP without unrelated work."""
import ast
import difflib
import json
import pathlib
import subprocess
import sys
import types
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent


def head(path):
    return subprocess.check_output(['git', 'show', 'HEAD:' + path], cwd=ROOT).decode('utf-8').replace('\r\n', '\n')


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def replace_once(text, old, new):
    assert text.count(old) == 1, 'Release anchor changed; review needed: ' + old[:80]
    return text.replace(old, new, 1)


def functions(text, owner=None):
    tree = ast.parse(text)
    body = tree.body if owner is None else next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == owner).body
    lines = text.splitlines(keepends=True)
    return {n.name: (n, ''.join(lines[n.lineno - 1:n.end_lineno])) for n in body if isinstance(n, ast.FunctionDef)}


def replace_functions(base, current, names, owner=None):
    old = functions(base, owner)
    new = functions(current, owner)
    for name in names:
        base = replace_once(base, old[name][1], new[name][1])
    return base


def main():
    current = read('server.py')
    server = head('server.py')
    server = replace_once(server, 'import account_deletion\n', 'import account_deletion\nimport admin_mfa\n')
    server = replace_functions(server, current, ['make_token', 'send_json'])
    server = replace_functions(server, current, ['current_user', 'login', 'update_profile'], 'Handler')
    additions = functions(current, 'Handler')
    methods = '\n\n'.join(additions[name][1] for name in ['admin_mfa_status','setup_admin_mfa','confirm_admin_mfa','verify_admin_mfa'])
    server = replace_once(server, '    def get_buyer_profile(self):', methods + '\n\n    def get_buyer_profile(self):')
    server = replace_once(server, '        migrate_users(con)\n', '        migrate_users(con)\n        admin_mfa.migrate(con)\n')
    server = replace_once(server, '                "/api/admin/account-deletions": self.admin_account_deletions,\n', '                "/api/admin/account-deletions": self.admin_account_deletions,\n                "/api/admin/mfa/status": self.admin_mfa_status,\n')
    server = replace_once(server, '            elif parsed.path == "/api/auth/login":\n                self.login(data)\n', '            elif parsed.path == "/api/auth/login":\n                self.login(data)\n            elif parsed.path == "/api/auth/admin-mfa":\n                self.verify_admin_mfa(data)\n            elif parsed.path == "/api/admin/mfa/setup":\n                self.setup_admin_mfa(data)\n            elif parsed.path == "/api/admin/mfa/confirm":\n                self.confirm_admin_mfa(data)\n')
    ast.parse(server)
    admin = head('admin-app/admin.js')
    link = next(line for line in read('admin-app/admin.js').splitlines() if "link.href='security.html'" in line)
    anchor = next(line for line in admin.splitlines() if line.startswith('function requireAdmin()'))
    admin = replace_once(admin, anchor + '\n', anchor + '\n' + link + '\n')
    release = {'server.py': server, 'requirements.txt': head('requirements.txt').rstrip() + '\npyotp>=2.9,<3\nqrcode[pil]>=8,<9\n', 'admin-app/admin.js':admin}
    paths = ['admin_mfa.py','admin-app/login.html','admin-app/admin-mfa.js','admin-app/security.html','test_admin_mfa.py','test_admin_mfa_http.py','test_admin_mfa_ui.cjs','prepare_admin_mfa_release.py','deploy-admin-mfa.sh','ADMIN_2FA_SETUP.txt']
    for path in paths:
        release[path] = read(path)
    tracked = set(subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD'],cwd=ROOT).decode().splitlines())
    patch = ''
    for path, content in release.items():
        original = head(path) if path in tracked else ''
        diff = ''.join(difflib.unified_diff(original.splitlines(keepends=True), content.splitlines(keepends=True), fromfile='a/'+path if path in tracked else '/dev/null', tofile='b/'+path))
        if diff:
            patch += 'diff --git a/'+path+' b/'+path+'\n' + ('new file mode 100644\n' if path not in tracked else '') + diff
    (ROOT / 'admin-mfa-release.patch').write_text(patch, encoding='utf-8', newline='\n')
    output = ROOT / 'release-zips' / 'admin-2fa-20261209.zip'
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(tracked | set(release)):
            if path.startswith('admin-app/'):
                archive.writestr(path.removeprefix('admin-app/'), release.get(path) if path in release else subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT))
    print(json.dumps({'patch':'admin-mfa-release.patch','hosted_admin_zip':str(output),'reviewed_files':list(release)},indent=2))
    if '--test' in sys.argv:
        module = types.ModuleType('server')
        module.__file__ = str(ROOT / 'server.py')
        sys.modules['server'] = module
        exec(compile(server, module.__file__, 'exec'), module.__dict__)
        suite = unittest.defaultTestLoader.loadTestsFromNames(['test_admin_mfa','test_admin_mfa_http','test_admin_recovery'])
        if not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful():
            raise SystemExit('Reviewed release failed security tests')


if __name__ == '__main__':
    main()
