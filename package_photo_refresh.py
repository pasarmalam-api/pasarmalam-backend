"""Package the committed buyer/seller sites without unfinished working-tree edits."""
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parent
revision = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, text=True).strip()
paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', 'HEAD', 'landing-site-v2/'], cwd=ROOT, text=True).splitlines()
shared = {'workspace-ui.css', 'store-types.js', 'seller-entry-language.js', 'selling-types.js',
          'selling-types.css', 'pm-notify.js', 'pm-lang.js', 'branch-order.js',
          'account-deletion.js', 'marketplace-refresh.css'}
entries = {}
for path in paths:
    relative = path.removeprefix('landing-site-v2/')
    if relative.startswith(('buyer/', 'seller/')) or relative in shared:
        entries[relative] = subprocess.check_output(['git', 'show', 'HEAD:' + path], cwd=ROOT)
for section in ['buyer', 'seller']:
    site = dict(entries)
    site.update({name.removeprefix(section + '/'): data for name, data in entries.items() if name.startswith(section + '/')})
    assert 'marketplace-refresh.css' in site
    assert b'photo-refresh20261213' in site['index.html']
    assert 'buyer/media/marketplace-electronics.jpg' in site
    assert 'seller/media/seller-packing.jpg' in site
    if section == 'seller':
        assert 'dashboard-ui.js' in site
    output = ROOT / 'release-zips' / f'{section}-photo-refresh-{revision}.zip'
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(site.items()):
            archive.writestr(name, data)
    print(f'{output}: {len(site)} files, {output.stat().st_size} bytes')
