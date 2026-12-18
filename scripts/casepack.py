"""Create a private answer key and neutral, byte-identical text copies for a reviewer."""
import argparse
import hashlib
import json
import random
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path, help='A new directory under an existing private work directory')
    p.add_argument('files', type=Path, nargs='+', help='Two or more different .txt or .md files')
    args = p.parse_args()
    paths = [f.resolve() for f in args.files]
    if len(set(paths)) != len(paths) or len(paths) < 2:
        p.error('Supply at least two distinct files, once each.')
    rows = []
    for i, f in enumerate(paths, 1):
        if not f.is_file() or f.suffix.lower() not in ('.txt','.md'):
            p.error('Expected a regular .txt or .md file.')
        data = f.read_bytes()
        if not data.decode('utf-8-sig').strip() or b'\x00' in data:
            p.error('All answers must contain readable text.')
        rows.append((i, f.name, data))
    random.SystemRandom().shuffle(rows)
    root = args.directory
    if root.exists() or root.is_symlink() or not root.parent.is_dir():
        p.error('Choose an unused directory name under an existing directory.')
    root.mkdir(mode=0o700)
    reader = root / 'reader'
    reader.mkdir(mode=0o700)
    key = {}
    for n, (index, original, data) in enumerate(rows, 1):
        name = f'item-{n:02}.txt'
        (reader / name).write_bytes(data)
        key[name] = dict(input_number=index, source_name=original, sha256=hashlib.sha256(data).hexdigest())
    (root / 'private-key.json').write_text(json.dumps(key, indent=2)+'\n',encoding='utf-8')
    print(f'Prepared {len(key)} files. Check reader/ for identifying content before review. Keep private-key.json separate.')


if __name__ == '__main__':
    main()
