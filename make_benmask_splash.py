import gzip
import io
import os
import struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WIDTH, HEIGHT = 1080, 2400
NAME_TEXT = "BENMASK"

def load_font(size, bold=True):
    candidates = [
        "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def create_benmask_splash():
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)

    cx, cy = WIDTH // 2, HEIGHT // 2 - 60
    x1, y1, x2, y2 = cx - 440, cy - 150, cx + 440, cy + 150

    gdraw.rectangle([x1, y1, x2, y2], outline=(0, 220, 255, 190), width=4)
    b_len = 42
    for px, py, dx, dy in [(x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)]:
        gdraw.line([(px, py), (px + dx * b_len, py)], fill=(0, 255, 210, 255), width=8)
        gdraw.line([(px, py), (px, py + dy * b_len)], fill=(0, 255, 210, 255), width=8)

    font_title = load_font(135, True)
    font_sub = load_font(32, True)
    font_footer = load_font(28, False)

    bb = gdraw.textbbox((0, 0), NAME_TEXT, font=font_title)
    tx = cx - (bb[2] - bb[0]) // 2
    ty = cy - (bb[3] - bb[1]) // 2 - 15

    gdraw.text((tx, ty), NAME_TEXT, font=font_title, fill=(0, 240, 255, 210))
    blurred = glow.filter(ImageFilter.GaussianBlur(radius=16))
    img = Image.alpha_composite(img, blurred)
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)
    draw.text((tx, ty), NAME_TEXT, font=font_title, fill=(240, 255, 255, 255))

    sub = "BOOTLOADER INITIALIZED"
    sbb = draw.textbbox((0, 0), sub, font=font_sub)
    draw.text((cx - (sbb[2] - sbb[0]) // 2, y2 + 35), sub, font=font_sub, fill=(0, 230, 190, 255))

    foot = "POWERED BY ANDROID // ROOTED"
    fbb = draw.textbbox((0, 0), foot, font=font_footer)
    draw.text((cx - (fbb[2] - fbb[0]) // 2, HEIGHT - 180), foot, font=font_footer, fill=(110, 150, 160, 255))

    return img.convert("RGB")

def to_strict_stock_bmp(pil_img, stock_bmp_bytes):
    flipped = pil_img.transpose(Image.FLIP_TOP_BOTTOM)
    r, g, b = flipped.split()
    bgr_bytes = Image.merge("RGB", (b, g, r)).tobytes()
    return stock_bmp_bytes[:54] + bgr_bytes + stock_bmp_bytes[-2:]

print("1. Rendering BENMASK 1080x2400 static splash screen...")
splash_1080x2400 = create_benmask_splash()

stock_logo = open("stock_logo_a.bin", "rb").read()
header_words = list(struct.unpack("<11I", stock_logo[:44]))
sizes = header_words[6:11]

stock_logo3_bmp = gzip.decompress(stock_logo[45951 : 45951 + sizes[3]])
assert len(stock_logo3_bmp) == 7776056, f"Unexpected BMP size: {len(stock_logo3_bmp)}"

logo3_bmp = to_strict_stock_bmp(splash_1080x2400, stock_logo3_bmp)
assert len(logo3_bmp) == 7776056

gz_streams = []
pos = 44
for idx, sz in enumerate(sizes):
    chunk = stock_logo[pos : pos + sz]
    pos += sz
    if idx == 3:
        gz_buf = io.BytesIO()
        with gzip.GzipFile(filename="4.bmp", fileobj=gz_buf, mode="wb", compresslevel=9, mtime=1792513396) as gz:
            gz.write(logo3_bmp)
        chunk = gz_buf.getvalue()
    gz_streams.append(chunk)
    header_words[6 + idx] = len(chunk)

new_header = struct.pack("<11I", *header_words)
payload = b"".join(gz_streams)
total_len = len(stock_logo)

with open("custom_logo_a.bin", "wb") as f:
    f.write(new_header + payload + b"\x00" * (total_len - len(new_header) - len(payload)))

print(f"2. Built custom_logo_a.bin ({total_len} bytes) with exact 7,776,056-byte logo_3 BMP!")
