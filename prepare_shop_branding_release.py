"""Prepare only reviewed branding changes from a dirty worktree."""
import ast
import difflib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def baseline(path):
    return subprocess.check_output(['git', 'show', 'HEAD:' + path], cwd=ROOT).decode('utf-8')


def insert(source, anchor, addition):
    if source.count(anchor) != 1:
        raise RuntimeError('Release anchor changed: ' + anchor[:80])
    return source.replace(anchor, anchor + addition, 1)


original = baseline('server.py')
reviewed = insert(original, 'import seller_shops\n', 'import shop_branding\n')
reviewed = insert(reviewed, '        "shop_owner_id": "INTEGER NOT NULL DEFAULT 0",\n',
                  ''.join('        "' + field + '": "TEXT NOT NULL DEFAULT \'\'",\n'
                          for field in ('shop_logo_url', 'shop_banner_url', 'shop_description')))
reviewed = insert(reviewed, '                "/api/seller/shops": self.seller_shops,\n',
                  '                "/api/seller/branding": self.seller_branding,\n'
                  '                "/api/storefront": lambda: self.storefront(query),\n')
reviewed = insert(reviewed, '            elif parsed.path == "/api/seller/shops" and method == "POST":\n                self.seller_shops(data)\n',
                  '            elif parsed.path == "/api/seller/branding" and method == "POST":\n                self.seller_branding(data)\n')
working = (ROOT / 'server.py').read_text(encoding='utf-8')
handler = next(n for n in ast.parse(working).body if isinstance(n, ast.ClassDef) and n.name == 'Handler')
methods = {n.name: n for n in handler.body if isinstance(n, ast.FunctionDef)}
lines = working.splitlines(True)
addition = '\n\n'.join(''.join(lines[methods[name].lineno - 1:methods[name].end_lineno])
                         for name in ('storefront', 'seller_branding')) + '\n\n'
anchor = '    def seller_shops(self, data=None):\n'
assert reviewed.count(anchor) == 1
reviewed = reviewed.replace(anchor, addition + anchor, 1)
ast.parse(reviewed)
assert '+import promotions' not in reviewed
patch = ''.join(difflib.unified_diff(original.splitlines(True), reviewed.splitlines(True),
                                   fromfile='a/server.py', tofile='b/server.py'))
original_pack = baseline('package_android_host.py')
anchor = 'entries = {}\n'
assert original_pack.count(anchor) == 1
pack = original_pack.replace(anchor, "shared.update({'shop-branding.js', 'shop-branding.css'})\n" + anchor, 1)
patch += ''.join(difflib.unified_diff(original_pack.splitlines(True), pack.splitlines(True),
                                    fromfile='a/package_android_host.py', tofile='b/package_android_host.py'))
(ROOT / 'shop-branding-release.patch').write_text(patch, encoding='utf-8', newline='\n')
print('Prepared branding-only backend and host packaging patch.')
