"""เตรียม assets ของ skill แล้วแพ็กเป็น dist/fruitful-poster.zip

ใช้: python scripts/build_zip.py [--assets]
--assets สร้างโลโก้ย่อและ brand sheet ใหม่จาก assets-source (ต้องมี Pillow)
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "fruitful-poster"
ZIP = ROOT / "dist" / "fruitful-poster.zip"

# โลโก้ที่แจก: ชื่อใน skill -> ชื่อใน assets-source/logos
LOGOS = {
    "logo-th-on-light": "logo-th-on-light",
    "logo-th-on-dark": "logo-th-on-dark-single",
    "logo-en-on-light": "logo-en-on-light",
    "logo-en-on-dark": "logo-en-on-dark",
}
SWATCHES = ["#00382E", "#F7F7F4", "#FF7A66", "#FFE660", "#CBE27A", "#222222"]


def make_assets():
    from PIL import Image, ImageDraw, ImageFont

    out = SKILL / "assets"
    out.mkdir(parents=True, exist_ok=True)
    for name, src in LOGOS.items():
        im = Image.open(ROOT / "assets-source" / "logos" / f"{src}.png").convert("RGBA")
        im.thumbnail((1400, 1400))
        im.save(out / f"{name}.png", optimize=True)

    sheet = Image.new("RGB", (1600, 1100), "#F7F7F4")
    d = ImageDraw.Draw(sheet)
    d.rectangle((800, 0, 1600, 760), fill="#00382E")
    for name, box in (("logo-th-on-light", (60, 60, 740, 380)), ("logo-en-on-light", (60, 420, 740, 720)),
                      ("logo-th-on-dark", (860, 60, 1540, 380)), ("logo-en-on-dark", (860, 420, 1540, 720))):
        logo = Image.open(out / f"{name}.png")
        logo.thumbnail((box[2] - box[0], box[3] - box[1]))
        sheet.paste(logo, ((box[0] + box[2] - logo.width) // 2, (box[1] + box[3] - logo.height) // 2), logo)
    font = ImageFont.load_default(34)
    for i, color in enumerate(SWATCHES):
        x = 60 + i * 250
        d.rounded_rectangle((x, 810, x + 220, 990), 24, fill=color, outline="#00382E", width=2)
        d.text((x + 40, 1015), color, fill="#222222", font=font)
    sheet.save(out / "brand-sheet.png", optimize=True)


def build():
    ZIP.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SKILL.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(SKILL).as_posix())
        names = z.namelist()
    assert "SKILL.md" in names, "SKILL.md ต้องอยู่ที่รากของ zip"
    print(f"{ZIP.name}: {len(names)} files, {ZIP.stat().st_size // 1024} KB")
    print("\n".join(names))


if __name__ == "__main__":
    if "--assets" in sys.argv:
        make_assets()
    build()
