"""Photo (left) next to the 3D render (right) for each model -> 3d-vs-photo.jpg"""
import pathlib

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).parent
ITEMS = (("volt-cube-65w", "charger", "Volt Cube 65W"), ("flux-pad-3-in-1", "pad", "Flux Pad 3-in-1"),
         ("stratum-10k", "bank", "Stratum 10K"), ("grip-mag-mount", "mount", "Grip Mag Mount"),
         ("port-eight-hub", "hub", "Port Eight Hub"), ("loop-240w-cable", "cable", "Loop 240W Cable"))
CELL = 500

def fitted(path):
    image = Image.open(path).convert("RGBA")
    image = image.crop(image.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox())
    image.thumbnail((CELL - 40, CELL - 40), Image.LANCZOS)
    return image

sheet = Image.new("RGB", (CELL * 4, (CELL + 40) * 3), (226, 229, 236))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
for i, (handle, slug, title) in enumerate(ITEMS):
    left, top = i % 2 * CELL * 2, i // 2 * (CELL + 40)
    draw.text((left + 20, top + 6), f"{title}:  photo | 3D", fill=(11, 13, 18), font=font)
    for k, path in enumerate((HERE.parent / "images" / "cutout" / f"voltzeno-{slug}-main.png", HERE / "posters" / f"{handle}.png")):
        image = fitted(path)
        sheet.paste(image, (left + k * CELL + (CELL - image.width) // 2, top + 40 + (CELL - image.height) // 2), image)
    draw.line([(left, top), (left, top + CELL + 40)], fill=(150, 155, 170), width=2)
    draw.line([(0, top), (CELL * 4, top)], fill=(150, 155, 170), width=2)
sheet.save(HERE / "3d-vs-photo.jpg", quality=92)
print("wrote", HERE / "3d-vs-photo.jpg")
