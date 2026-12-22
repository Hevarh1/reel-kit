"""Animated strips for the README, made from the committed gallery clips.

    .venv-motion/bin/python workflows/motion/gallery/showcase.py [--hero FILM.mp4]

--hero takes a render of the pv-TicketDrop composition (--scale=0.5) for the full-film banner.
"""
import argparse
from pathlib import Path
import subprocess

from sheets import grid

OUT = Path(__file__).resolve().parents[3] / 'docs/gallery'

STRIPS = {
    'text': ('PriceRoll', 'Odometer', 'DropWord', 'FaceCycle'),
    'transitions': ('BandWipe', 'CapsuleBurst', 'GrowIris', 'PixelStair'),
    'effects': ('SoldOutBurst', 'SeatSweep', 'ShimmerText', 'PenMarks'),
    'camera': ('DepthField', 'FloorTilt', 'RackFocus', 'TiltScroll'),
    'ui': ('Checkout', 'PhoneDrop', 'BentoFly', 'ChatThread'),
    'objects': ('TicketFan', 'FoilKnot', 'OrbitRing', 'SquareTunnel'),
    'backgrounds': ('HalftoneField', 'OrbitLines', 'IsoFloor', 'CinematicWorld'),
    'design': ('Drafting', 'Ember', 'Cream', 'Frost'),
    'looks': tuple('look-' + n for n in ('cinematic', 'travel', 'retro', 'noir', 'neon', 'scrapbook')),
    'beats': tuple('beat-' + n for n in ('kinetic', 'orbit', 'diagram', 'broadcast', 'terminal', 'comic')),
    'themes': tuple('theme-' + n for n in ('flow', 'punch', 'cyber', 'luxury', 'comic', 'scrapbook')),
    'captions': ('caption-clean', 'caption-karaoke', 'caption-neon', 'caption-boxed'),
}
VERTICAL = {'looks', 'beats', 'themes'}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--hero', type=Path)
    args = parser.parse_args()
    folder = OUT / 'showcase'
    folder.mkdir(exist_ok=True)
    for name, stems in STRIPS.items():
        grid(OUT, stems, name in VERTICAL, folder / (name + '.webp'), seconds=4)
    if args.hero:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(args.hero), '-vf', 'fps=15', '-loop', '0', '-c:v', 'libwebp',
                        '-quality', '72', '-compression_level', '5', str(folder / 'ticket-drop.webp')], check=True)


if __name__ == '__main__':
    main()
