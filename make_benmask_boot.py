import math
import os
import random
import shutil
import zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WIDTH, HEIGHT = 1080, 2400
FPS = 25
NAME_TEXT = "BENMASK"

WORK_DIR = "benmask_build"
if os.path.exists(WORK_DIR):
    shutil.rmtree(WORK_DIR)

def load_font(size, bold=True):
    candidates = [
        "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/lucon.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

font_title = load_font(135, bold=True)
font_sub = load_font(34, bold=True)
font_code = load_font(24, bold=False)
font_matrix = load_font(22, bold=True)

BOOT_LOGS = [
    "[0.0012] INIT UNISOC T7300 KERNEL CORE...",
    "[0.0084] MAPPING /dev/block/by-name/boot_a",
    "[0.0149] LOADING MALI-G57 GPU DRIVER [OK]",
    "[0.0211] OVERRIDING CPU_GOV -> PERFORMANCE",
    "[0.0305] MOUNTING /product/media SYSTEMLESS",
    "[0.0412] EXEC root@benmask:/# ./init_core.sh",
    "[0.0560] DECRYPTING PAYLOAD 0x7FF8A92C00...",
    "[0.0688] VERIFYING MAGISK ZYGISK HOOKS [OK]",
    "[0.0791] ALLOCATING 1080x2400 FRAMEBUFFER",
    "[0.0910] LOADING USER PROFILE: BENMASK",
    "[0.1045] ESTABLISHING NEURAL LINK... 100%",
    "[0.1180] STARTING ANDROID RUNTIME (ART)...",
    "0x004F: MOV R0, #0x1 | STR R0, [R1, #0x04]",
    "0x0053: LDR R2, =0xDEADBEEF | BLX R2",
    "for i in range(0, 2400): sync_frame(i)",
    "chmod 0644 /system/product/media/boot.zip",
]

SHUTDOWN_LOGS = [
    "[0.0010] SIGTERM SENT TO ALL USER PROCESSES",
    "[0.0124] SAVING KERNEL STATE & VOLATILE CACHE",
    "[0.0258] UNMOUNTING /data/adb/modules [OK]",
    "[0.0390] RESETTING CPU & MALI-G57 GOVERNORS",
    "[0.0512] CLOSING SECURE SESSION: BENMASK",
    "[0.0645] FLUSHING UFS STORAGE BUFFERS...",
    "[0.0780] SYNCING FILESYSTEMS... [DONE]",
    "[0.0915] DISABLING DISPLAY FRAMEBUFFER",
    "[0.1050] SENDING ACPI POWEROFF SIGNAL...",
    "0x00FF: MOV R0, #0x0 | HALT SYSTEM CORE",
    "root@benmask:/# poweroff -f",
    "CONNECTION TERMINATED // GOODBYE",
]

random.seed(42)
cols = WIDTH // 26

def init_streams():
    return [
        {
            "x": c * 26 + 8,
            "y": random.randint(-2400, 0),
            "speed": random.randint(28, 65),
            "len": random.randint(12, 28),
            "chars": [random.choice("01ABCDEF<>/\\{}[]#$@*+=-") for _ in range(30)],
        }
        for c in range(cols)
    ]

def update_and_draw_streams(draw, streams, primary_rgb=(0, 240, 255), fade_mult=1.0):
    r_base, g_base, b_base = primary_rgb
    for s in streams:
        s["y"] += s["speed"]
        if s["y"] - s["len"] * 28 > HEIGHT:
            s["y"] = random.randint(-600, -50)
        for i in range(s["len"]):
            cy = s["y"] - i * 28
            if 0 <= cy <= HEIGHT:
                if random.random() < 0.15:
                    s["chars"][i % 30] = random.choice("01ABCDEF<>/\\{}[]#$@*+=-")
                if i == 0:
                    color = (
                        int(min(255, r_base + 140) * fade_mult),
                        int(min(255, g_base + 140) * fade_mult),
                        int(min(255, b_base + 140) * fade_mult),
                    )
                else:
                    ratio = max(0.08, (1 - i / s["len"]) * 0.8) * fade_mult
                    color = (int(r_base * ratio), int(g_base * ratio), int(b_base * ratio))
                draw.text((s["x"], cy), s["chars"][i % 30], font=font_matrix, fill=color)

def draw_hud_and_name(
    base_img,
    subtitle_text,
    accent_rgb=(0, 255, 210),
    reveal_ratio=1.0,
    glow_strength=1.0,
    progress=1.0,
    glitch=False,
    fade_mult=1.0,
):
    ar, ag, ab = accent_rgb
    glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)

    cx, cy = WIDTH // 2, HEIGHT // 2
    box_w, box_h = 920, 340
    x1, y1 = cx - box_w // 2, cy - box_h // 2
    x2, y2 = cx + box_w // 2, cy + box_h // 2

    panel = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(panel)
    pdraw.rectangle(
        [x1, y1, x2, y2],
        fill=(int(8 * fade_mult), int(12 * fade_mult), int(16 * fade_mult), int(215 * fade_mult)),
        outline=(ar, ag, ab, int(230 * fade_mult)),
        width=4,
    )
    b_len = 45
    accent_rgba = (ar, ag, ab, int(255 * fade_mult))
    for px, py, dx, dy in [(x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)]:
        pdraw.line([(px, py), (px + dx * b_len, py)], fill=accent_rgba, width=8)
        pdraw.line([(px, py), (px, py + dy * b_len)], fill=accent_rgba, width=8)

    base_img = Image.alpha_composite(base_img.convert("RGBA"), panel)

    chars_to_show = int(len(NAME_TEXT) * reveal_ratio)
    display_chars = [
        ch if idx < chars_to_show else random.choice("#$%&@01X")
        for idx, ch in enumerate(NAME_TEXT)
    ]
    shown_text = "".join(display_chars)

    bbox = gdraw.textbbox((0, 0), shown_text, font=font_title)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = cx - tw // 2 + (random.randint(-12, 12) if glitch else 0)
    ty = cy - th // 2 - 35

    glow_alpha = int(200 * glow_strength * fade_mult)
    gdraw.text((tx, ty), shown_text, font=font_title, fill=(ar, ag, ab, glow_alpha))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=14))
    base_img = Image.alpha_composite(base_img, glow_layer)

    draw = ImageDraw.Draw(base_img)
    if glitch:
        draw.text((tx + 6, ty - 3), shown_text, font=font_title, fill=(255, 40, 120))
        draw.text((tx - 6, ty + 3), shown_text, font=font_title, fill=(0, 255, 180))

    text_bright = int(245 * fade_mult)
    draw.text((tx, ty), shown_text, font=font_title, fill=(text_bright, text_bright, text_bright))

    sbbox = draw.textbbox((0, 0), subtitle_text, font=font_sub)
    sub_color = (int(ar * fade_mult), int(ag * fade_mult), int(ab * fade_mult))
    draw.text((cx - (sbbox[2] - sbbox[0]) // 2, y1 + 32), subtitle_text, font=font_sub, fill=sub_color)

    bar_x1, bar_y1 = x1 + 70, y2 - 65
    bar_x2, bar_y2 = x2 - 70, y2 - 38
    draw.rectangle([bar_x1, bar_y1, bar_x2, bar_y2], outline=sub_color, width=3)
    fill_w = int((bar_x2 - bar_x1 - 8) * max(0.0, min(1.0, progress)))
    if fill_w > 0:
        draw.rectangle([bar_x1 + 4, bar_y1 + 4, bar_x1 + 4 + fill_w, bar_y2 - 4], fill=sub_color)

    return base_img.convert("RGB")

def build_zip(source_dir, output_zip_name):
    with zipfile.ZipFile(output_zip_name, "w", compression=zipfile.ZIP_STORED) as zf:
        zf.write(os.path.join(source_dir, "desc.txt"), "desc.txt")
        for folder_name in sorted(os.listdir(source_dir)):
            folder_path = os.path.join(source_dir, folder_name)
            if os.path.isdir(folder_path):
                for fname in sorted(os.listdir(folder_path)):
                    zf.write(os.path.join(folder_path, fname), f"{folder_name}/{fname}")

BOOT_DIR = os.path.join(WORK_DIR, "boot")
os.makedirs(os.path.join(BOOT_DIR, "folder1"))
os.makedirs(os.path.join(BOOT_DIR, "folder2"))
streams = init_streams()

print("Generating bootanimation.zip (folder1: 75 frames, folder2: 50 frames)...")
for f in range(75):
    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    update_and_draw_streams(draw, streams, primary_rgb=(0, 230, 255))
    visible_logs = min(len(BOOT_LOGS), (f // 3) + 2)
    for idx in range(visible_logs):
        draw.text((55, 120 + idx * 38), f"> {BOOT_LOGS[(f // 3 + idx) % len(BOOT_LOGS)]}", font=font_code, fill=(0, 230, 160))
        draw.text((55, HEIGHT - 720 + idx * 38), f"$ {BOOT_LOGS[(idx * 2 + f) % len(BOOT_LOGS)]}", font=font_code, fill=(0, 190, 220))
    reveal = min(1.0, max(0.0, (f - 15) / 40.0))
    prog = min(1.0, f / 74.0)
    final_frame = draw_hud_and_name(img, "ROOT ACCESS GRANTED // SYSTEM OVERRIDE", (0, 255, 210), reveal, 0.9, prog, (20 <= f <= 50) and (f % 6 == 0))
    final_frame.save(os.path.join(BOOT_DIR, "folder1", f"{f:04d}.png"), optimize=True)

for f in range(50):
    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    update_and_draw_streams(draw, streams, primary_rgb=(0, 230, 255))
    for idx in range(12):
        draw.text((55, 120 + idx * 38), f"> {BOOT_LOGS[(f // 2 + idx) % len(BOOT_LOGS)]}", font=font_code, fill=(0, 230, 160))
        draw.text((55, HEIGHT - 600 + idx * 38), f"$ {BOOT_LOGS[(idx + f) % len(BOOT_LOGS)]}", font=font_code, fill=(0, 190, 220))
    pulse = 0.65 + 0.35 * math.sin((f / 50.0) * 2 * math.pi)
    final_frame = draw_hud_and_name(img, "ROOT ACCESS GRANTED // SYSTEM OVERRIDE", (0, 255, 210), 1.0, pulse, f / 49.0, False)
    final_frame.save(os.path.join(BOOT_DIR, "folder2", f"{f:04d}.png"), optimize=True)

with open(os.path.join(BOOT_DIR, "desc.txt"), "wb") as df:
    df.write(f"{WIDTH} {HEIGHT} {FPS}\np 1 0 folder1\np 0 0 folder2\n".encode("utf-8"))
build_zip(BOOT_DIR, "bootanimation.zip")

SHUT_DIR = os.path.join(WORK_DIR, "shutdown")
os.makedirs(os.path.join(SHUT_DIR, "folder1"))
os.makedirs(os.path.join(SHUT_DIR, "folder2"))
streams_shut = init_streams()

print("Generating shutdownanimation.zip (folder1: 60 frames, folder2: 25 frames)...")
for f in range(60):
    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    update_and_draw_streams(draw, streams_shut, primary_rgb=(255, 55, 80))
    visible_logs = min(len(SHUTDOWN_LOGS), (f // 3) + 2)
    for idx in range(visible_logs):
        draw.text((55, 120 + idx * 38), f"> {SHUTDOWN_LOGS[(f // 3 + idx) % len(SHUTDOWN_LOGS)]}", font=font_code, fill=(255, 90, 100))
        draw.text((55, HEIGHT - 620 + idx * 38), f"$ {SHUTDOWN_LOGS[(idx * 2 + f) % len(SHUTDOWN_LOGS)]}", font=font_code, fill=(220, 60, 90))
    drain_prog = max(0.0, 1.0 - (f / 59.0))
    is_glitch = (35 <= f <= 52) and (f % 5 == 0)
    final_frame = draw_hud_and_name(img, "TERMINATING SESSION // POWERING OFF", (255, 65, 85), 1.0, 0.9, drain_prog, is_glitch)
    final_frame.save(os.path.join(SHUT_DIR, "folder1", f"{f:04d}.png"), optimize=True)

for f in range(25):
    fade = max(0.0, 1.0 - (f / 20.0))
    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    if fade > 0.02:
        draw = ImageDraw.Draw(img)
        update_and_draw_streams(draw, streams_shut, primary_rgb=(255, 55, 80), fade_mult=fade)
        final_frame = draw_hud_and_name(img, "SYSTEM OFFLINE // GOODBYE", (255, 65, 85), 1.0, 0.8, 0.0, False, fade_mult=fade)
    else:
        final_frame = img
    final_frame.save(os.path.join(SHUT_DIR, "folder2", f"{f:04d}.png"), optimize=True)

with open(os.path.join(SHUT_DIR, "desc.txt"), "wb") as df:
    df.write(f"{WIDTH} {HEIGHT} {FPS}\np 1 0 folder1\np 0 0 folder2\n".encode("utf-8"))
build_zip(SHUT_DIR, "shutdownanimation.zip")

magisk_zip = "BENMASK_BootAnim_Magisk.zip"
module_prop = (
    "id=benmask_bootanim\n"
    "name=BENMASK Boot & Shutdown Animation\n"
    "version=v1.1\n"
    "versionCode=2\n"
    "author=BENMASK\n"
    "description=Systemless BENMASK startup and shutdown animations for itel S26 Ultra\n"
)
update_binary = (
    "#!/sbin/sh\n"
    "umask 022\n"
    "ui_print() { echo \"$1\"; }\n"
    "require_new_magisk() { exit 1; }\n"
    "OUTFD=$2\n"
    "ZIPFILE=$3\n"
    "mount /data 2>/dev/null\n"
    "[ -f /data/adb/magisk/util_functions.sh ] || exit 1\n"
    ". /data/adb/magisk/util_functions.sh\n"
    "install_module\n"
    "exit 0\n"
)

with zipfile.ZipFile(magisk_zip, "w", compression=zipfile.ZIP_DEFLATED) as mzf:
    mzf.writestr("module.prop", module_prop.encode("utf-8"))
    mzf.writestr("META-INF/com/google/android/update-binary", update_binary.encode("utf-8"))
    mzf.writestr("META-INF/com/google/android/updater-script", b"#MAGISK\n")
    mzf.write("bootanimation.zip", "system/product/media/bootanimation.zip")
    mzf.write("shutdownanimation.zip", "system/product/media/shutdownanimation.zip")

print("\nDONE! Both bootanimation.zip and shutdownanimation.zip are packed into BENMASK_BootAnim_Magisk.zip!")
