"""Render the bottom silkscreen + outline Gerbers as seen from the BOTTOM (mirrored left-right)."""
import sys, glob
from pygerber.gerberx3.api.v2 import GerberFile, ColorScheme, PixelFormatEnum
from PIL import Image, ImageOps
d = sys.argv[1]; out = sys.argv[2]
silk = glob.glob(d + "/*B_Silkscreen*")[0]; edge = glob.glob(d + "/*Edge_Cuts*")[0]
def ras(f, cs):
    GerberFile.from_file(f).parse().render_raster("/tmp/_g.png", dpmm=20, color_scheme=cs, pixel_format=PixelFormatEnum.RGBA)
    return Image.open("/tmp/_g.png").convert("RGBA")
s = ras(silk, ColorScheme.SILK)
s = ImageOps.mirror(s)                      # viewed from the bottom
bg = Image.new("RGBA", s.size, (20, 90, 160, 255)); bg.alpha_composite(s)
bg.convert("RGB").save(out); print(out, s.size)
