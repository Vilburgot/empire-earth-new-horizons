"""Build the rally texture with the bevel from a player's original game atlas."""
import io
import struct

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

SIZE = 128
IDLE_BUTTON = (95, 0, 153, 58)
LIGHT = {'normal': 1.0, 'hover': 1.17, 'pressed': .79}


def make_texture(art_bytes, atlas, state):
    """Return the same 32-bit SST that the game's rally control expects."""
    header = struct.pack('<BBIIIB', 0, 1, 1, 256, 256, 0)
    tga = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 256, 256, 32, 8)
    if len(atlas) != 33 + 256 * 256 * 4 or atlas[:33] != header + tga:
        raise ValueError('Formato inesperado da textura original MGBevels.')
    native = Image.frombytes('RGBA', (256, 256), atlas[33:], 'raw', 'BGRA', 0, -1).crop(IDLE_BUTTON)
    with Image.open(io.BytesIO(art_bytes)) as painting:
        art = ImageOps.fit(painting.convert('RGB'), native.size, method=Image.Resampling.LANCZOS)
    # Keep the original two-pixel bevel and replace only the artwork inside it.
    mask = ImageOps.expand(native.getchannel('A'), border=2, fill=0).filter(ImageFilter.MinFilter(5))
    mask = mask.crop((2, 2, native.width + 2, native.height + 2)).point(lambda p: 255 if p >= 245 else 0)
    native.paste(ImageEnhance.Brightness(art).enhance(LIGHT[state]), mask=mask)
    tile = native.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    header = struct.pack('<BBIIIB', 0, 1, 1, SIZE, SIZE, 0)
    tga = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, SIZE, SIZE, 32, 40)
    return header + tga + tile.tobytes('raw', 'BGRA')
