"""Photos and 3D models at places in the cave, for the 3D view (cave-viewer's media).

    python3 -m tools.media places [text]        # the place names, and their stations
    python3 -m tools.media add photo IMG_1234.jpg --at "Sump 1" --title "Sump 1" \\
        [--caption "The way on, from the airbell"] [--facing 160]
    python3 -m tools.media add scan old-grotto.glb --at Swildons.OldGrotto.4 --title "Old Grotto" [--turn 35]
    python3 -m tools.media list

add copies the file into media/ (a photo made at most 2000 px across, and its EXIF, which
can hold where it was taken, left out) and adds it to caves.json's media. --at is a place
name (as in the 3D view) or a survey station: its full name, or its last parts
(OldGrotto.4). It's checked against the last build (output/cave-viewer/names.json and
output/Swildons.3d), where there is one.

A scan (a phone's LiDAR: Polycam, Scaniverse and the like, exported as .glb) is placed at
its station: metres, y up, its origin at the station. --turn turns it (degrees, clockwise
from above) to line it up with the survey; build the 3D view (python3 -m tools.model3d),
open it, and adjust. A photo's --facing is its compass bearing, if you know it.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

CONFIG = 'caves.json'
NAMES = 'output/cave-viewer/names.json'
CENTRELINE = 'output/Swildons.3d'
MEDIA = 'media'
MAX_PX = 2000
BIG_SCAN = 25e6        # bytes: a scan bigger than this is slow to open on a phone


def places():
    try:
        return json.load(open(NAMES)).get('places', {})
    except (OSError, ValueError):
        return None


def stations():
    try:
        from tools.model3d.formats import read_3d
        return [n for n, p, f in read_3d(CENTRELINE)[1] if n]
    except (OSError, ValueError, ImportError):
        return None


def where(at):
    """at as a place or a station: (what it is, the station), or (None, None) if the last
    build doesn't know it; ('unchecked', at) if there's no build to check against."""
    pl, st = places(), stations()
    if pl is None and st is None:
        return 'unchecked', at
    if pl and at in pl:
        return 'place', pl[at]
    if st:
        if at in st:
            return 'station', at
        ends = [s for s in st if s.endswith('.' + at)]
        if len(ends) == 1:
            return 'station', ends[0]
        if len(ends) > 1:
            sys.exit(f'{at!r} is more than one station ({", ".join(ends[:4])}...): give more of its name')
    return None, None


def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-') or 'media'


def copy_photo(src, dst):
    """Into dst, at most MAX_PX across, without its EXIF (which can say where it was taken)."""
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        im.thumbnail((MAX_PX, MAX_PX))
        im.save(dst, 'JPEG', quality=85)
        return
    except ImportError:
        pass
    if shutil.which('sips'):                    # (macOS, without Pillow)
        subprocess.run(['sips', '-Z', str(MAX_PX), '-s', 'format', 'jpeg', src, '--out', dst], check=True, capture_output=True)
        subprocess.run(['sips', '-d', 'all', dst], capture_output=True)      # (EXIF out, where sips can)
        return
    shutil.copyfile(src, dst)
    print('  (copied as it is: pip install pillow to shrink it and leave its EXIF out)', file=sys.stderr)


def add(a):
    kind, src = a.kind, a.file
    if not os.path.exists(src):
        sys.exit(f'no file {src}')
    what, stn = where(a.at)
    if what is None:
        sys.exit(f'{a.at!r} is neither a place nor a station in the last build: python3 -m tools.media places lists them')
    os.makedirs(MEDIA, exist_ok=True)
    ext = '.jpg' if kind == 'photo' else os.path.splitext(src)[1].lower()
    if kind == 'scan' and ext != '.glb':
        sys.exit('a scan needs to be a glTF binary (.glb): export it as GLB from the scanning app')
    name = slug(a.title or a.at) + ext
    k = 2
    while os.path.exists(os.path.join(MEDIA, name)):
        name = f'{slug(a.title or a.at)}-{k}{ext}'; k += 1
    dst = os.path.join(MEDIA, name)
    if kind == 'photo':
        copy_photo(src, dst)
    else:
        shutil.copyfile(src, dst)
        if os.path.getsize(dst) > BIG_SCAN:
            print(f'  {dst} is {os.path.getsize(dst) / 1e6:.0f} MB: slow to open on a phone. A lighter export '
                  '(fewer triangles, smaller textures) would be better.', file=sys.stderr)
    item = {'kind': kind, 'at': a.at, 'file': dst, 'title': a.title or a.at}
    if a.caption:
        item['caption'] = a.caption
    if kind == 'photo' and a.facing is not None:
        item['facing'] = a.facing
    if kind == 'scan':
        item['place'] = 'station'
        item['turn'] = a.turn or 0
    c = json.load(open(CONFIG))
    c['caves'][0].setdefault('media', []).append(item)
    with open(CONFIG, 'w') as f:
        json.dump(c, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print(f'{kind} {dst} at {a.at}' + (f' ({what} {stn})' if what in ('place', 'station') and stn != a.at else '')
          + ('' if what != 'unchecked' else ' (not checked: no build yet)') + ': added to caves.json')


def show_places(a):
    pl = places()
    if pl is None:
        sys.exit(f'no {NAMES} yet: build the 3D view first (python3 -m tools.model3d)')
    for name, stn in sorted(pl.items()):
        if not a.text or a.text.lower() in name.lower():
            print(f'{name:32s} {stn}')


def show_list(a):
    for m in json.load(open(CONFIG))['caves'][0].get('media', []):
        print(f"{m['kind']:6s} {m['at']:32s} {m['file']}  {m.get('title', '')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('add', help='add a photo or a scan')
    p.add_argument('kind', choices=['photo', 'scan'])
    p.add_argument('file')
    p.add_argument('--at', required=True, help='a place name or a survey station')
    p.add_argument('--title')
    p.add_argument('--caption')
    p.add_argument('--facing', type=float, help="a photo: its compass bearing, if known")
    p.add_argument('--turn', type=float, help='a scan: degrees to turn it, to line it up with the survey')
    p.set_defaults(go=add)
    p = sub.add_parser('places', help='the place names, and their stations')
    p.add_argument('text', nargs='?')
    p.set_defaults(go=show_places)
    sub.add_parser('list', help="what's added").set_defaults(go=show_list)
    a = ap.parse_args()
    a.go(a)


if __name__ == '__main__':
    main()
