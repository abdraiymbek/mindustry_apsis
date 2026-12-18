"""Build the iPhone package from an explicit allowlist. Run from the repository root."""
import json
from pathlib import Path
import sys
import zipfile

seed = '--seed' in sys.argv
files = [Path('mod.json'), Path('icon.png')]
for folder, suffix in [('content', '.json'), ('sprites', '.png'), ('maps', '.msav')]:
    for path in Path(folder).rglob('*' + suffix):
        if path.name.startswith('.') or not path.is_file():
            continue
        if seed and (folder == 'maps' or 'sectors' in path.parts):
            continue
        files.append(path)

if not seed:
    for file in files:
        if file.parent == Path('content/sectors'):
            assert Path('maps', 'apsis-' + file.stem + '.msav') in files, file

archive = Path('.build/seed.zip' if seed else 'dist/Apsis.zip')
archive.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(archive, 'w') as z:
    for file in sorted(files):
        data = file.read_bytes()
        if seed and file.suffix == '.json':
            obj = json.loads(data)
            # The map writer loads block and unit definitions before sector files exist.
            if 'research' in obj:
                obj['research'].pop('objectives', None)
            data = json.dumps(obj).encode()
        entry = zipfile.ZipInfo(file.as_posix(), (2026, 1, 1, 0, 0, 0))
        z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
print(f'{archive}   {len(files)} files   {archive.stat().st_size:,} bytes')
