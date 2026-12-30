"""แยกแผ่นรวม element พื้นโปร่งใสจาก Canva เป็นไฟล์ PNG ชิ้นเดี่ยว

ใช้: python split_elements.py <แผ่น.png> <โฟลเดอร์ปลายทาง> <ชื่อนำหน้า> [--gap N]
gap = ชิ้นที่ห่างกันน้อยกว่าประมาณ N พิกเซลจะถูกนับเป็นชิ้นเดียว
"""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

SCALE = 8


def components(mask):
    w, h = mask.size
    px = mask.load()
    seen = set()
    for y in range(h):
        for x in range(w):
            if not px[x, y] or (x, y) in seen:
                continue
            stack, part = [(x, y)], []
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                part.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny] and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            yield part


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("out")
    ap.add_argument("prefix")
    ap.add_argument("--gap", type=int, default=16)
    ap.add_argument("--crop", default="0,0,1,1", help="ซ้าย,บน,ขวา,ล่าง เป็นสัดส่วน 0-1 ใช้ตัดหัว/ท้ายแผ่นออก")
    args = ap.parse_args()

    im = Image.open(args.sheet).convert("RGBA")
    l, t, r, b = (float(v) for v in args.crop.split(","))
    im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
    alpha = im.getchannel("A")
    small = alpha.resize((im.width // SCALE, im.height // SCALE), Image.BOX)
    small = small.point(lambda v: 255 if v > 8 else 0)
    radius = max(1, args.gap // (2 * SCALE))
    small = small.filter(ImageFilter.MaxFilter(2 * radius + 1))

    parts = [p for p in components(small) if len(p) >= 12]
    # เรียงซ้ายไปขวา บนลงล่าง
    parts.sort(key=lambda p: (min(y for _, y in p) // 20, min(x for x, _ in p)))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for i, part in enumerate(parts, 1):
        mask = Image.new("L", small.size, 0)
        for xy in part:
            mask.putpixel(xy, 255)
        mask = mask.resize(im.size, Image.NEAREST)
        piece = im.copy()
        piece.putalpha(ImageChops.multiply(alpha, mask))
        box = piece.getchannel("A").getbbox()
        if box:
            piece.crop(box).save(out / f"{args.prefix}-{i:02d}.png")
    print(args.prefix, len(parts))


if __name__ == "__main__":
    main()
