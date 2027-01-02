"""Pack the rally painting with the frame from a locally installed MGBevels atlas."""
import argparse
import struct

from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

SIZE = 128
IDLE_BUTTON = (95, 0, 153, 58)


def render(art, native, state):
    tile = native.copy()
    alpha = native.getchannel('A')
    # Keep two source pixels around the actual button silhouette, including the bevel's highlights.
    interior = ImageOps.expand(alpha, border=2, fill=0).filter(ImageFilter.MinFilter(5))
    interior = interior.crop((2, 2, tile.width + 2, tile.height + 2)).point(lambda p: 255 if p >= 245 else 0)
    light = {'normal': 1.0, 'hover': 1.17, 'pressed': .79}[state]
    tile.paste(ImageEnhance.Brightness(art).enhance(light), mask=interior)
    return tile.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('art', type=Path)
    parser.add_argument('native_atlas', type=Path, help='Decoded MGBevels.sst from the installed game')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    native = Image.open(args.native_atlas).convert('RGBA').crop(IDLE_BUTTON)
    art = ImageOps.fit(Image.open(args.art).convert('RGB'), native.size, method=Image.Resampling.LANCZOS)
    header = struct.pack('<BBIIIB', 0, 1, 1, SIZE, SIZE, 0)
    header += struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, SIZE, SIZE, 32, 40)
    for variant in ('normal', 'hover', 'pressed'):
        icon = render(art, native, variant)
        icon.save(args.output / f'idle-rally-{variant}.png')
        (args.output / f'idle-rally-{variant}.sst').write_bytes(header + icon.tobytes('raw', 'BGRA'))


if __name__ == '__main__':
    main()
