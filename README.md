# itel S26 Ultra Custom Boot & Splash Tools (BENMASK)

> [!CAUTION]
> **Disclaimer & Hardware Risk Warning**
> - **Use at your own risk:** Modifying raw device partitions (`logo_a` / `logo_b`) or system files can cause bootloops or soft-brick your device if done incorrectly.
> - **Device-specific:** These scripts are built and tested strictly for the **itel S26 Ultra** (Unisoc T7300, `1080x2400` resolution, Android 15). Do not flash the generated `.bin` or `.zip` files onto other models without verifying partition layouts and resolution first.
> - **Always back up first:** Always dump and keep a verified backup of your stock `logo_a` partition (`stock_logo_a.bin`) before flashing any custom splash image.
> - **Warranty & OTA:** Unlocking the bootloader, rooting with Magisk, and modifying partitions may void your warranty and prevent official OTA updates from installing until stock images are restored.


Python-based procedural generators for creating custom **1080x2400** startup/shutdown animations (`bootanimation.zip` / `shutdownanimation.zip`), ready-to-flash **Magisk modules**, and Unisoc `GZ\x05\x00` static bootloader splash images (`logo_a`) for the **itel S26 Ultra** (Unisoc T7300, Android 15).

## Features

- **`make_benmask_boot.py`**: Procedurally renders a 1080x2400 @ 25 FPS cyberpunk terminal startup animation (cyan) and matching shutdown animation (crimson), packs them with mandatory `ZIP_STORED` (0 compression) and Linux `LF` line endings, and bundles both into a systemless Magisk module (`BENMASK_BootAnim_Magisk.zip`).
- **`update_speed.py`**: Repackages existing `bootanimation.zip`, `shutdownanimation.zip`, and `BENMASK_BootAnim_Magisk.zip` archives with a custom FPS in `desc.txt` without re-rendering frames.
- **`make_benmask_splash.py`**: Generates a 1080x2400 static splash screen, converts it to a strict 54-byte legacy `BITMAPINFOHEADER` 24-bit BGR BMP (`7,776,056` bytes), compresses it with Unisoc's required `4.bmp` gzip header (`FNAME` flag `0x08`), and repacks it into slot `logo_3` of a stock `GZ\x05\x00` `logo_a` partition image.

## Requirements

- Windows 10/11 (or Linux/macOS with font paths adjusted)
- Python 3.8+
- [Pillow](https://pypi.org)
- ADB & Root (Magisk) on target device

Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Generate Startup & Shutdown Animations (Magisk Module)
```bash
python make_benmask_boot.py
```
This outputs `bootanimation.zip`, `shutdownanimation.zip`, and `BENMASK_BootAnim_Magisk.zip` (targeting `/system/product/media/`).

To adjust playback speed afterward:
1. Edit `NEW_FPS` in `update_speed.py`.
2. Run:
   ```bash
   python update_speed.py
   ```

Flash on your device:
```bash
adb push BENMASK_BootAnim_Magisk.zip /sdcard/Download/
```
Open **Magisk -> Modules -> Install from storage**, select `BENMASK_BootAnim_Magisk.zip`, and reboot.

### 2. Patch Static Bootloader Splash (`logo_a`)

> **Warning:** Flashing raw partitions carries risk. Always dump and keep a backup of your stock partition first.

1. Check your active slot (`_a` or `_b`) and back up your stock `logo_a` partition:
   ```bash
   adb shell getprop ro.boot.slot_suffix
   adb shell su -c "dd if=/dev/block/by-name/logo_a of=/data/local/tmp/stock_logo_a.bin"
   adb pull /data/local/tmp/stock_logo_a.bin
   ```
2. Build `custom_logo_a.bin`:
   ```bash
   python make_benmask_splash.py
   ```
3. Flash `custom_logo_a.bin` to your active slot and reboot:
   ```bash
   adb push custom_logo_a.bin /data/local/tmp/custom_logo_a.bin
   adb shell su -c "dd if=/data/local/tmp/custom_logo_a.bin of=/dev/block/by-name/logo_a"
   adb shell rm /data/local/tmp/custom_logo_a.bin
   adb reboot
   ```

## Technical Notes (Unisoc T7300 / itel S26 Ultra)
- **Animation Path**: `/product/media/bootanimation.zip` and `/product/media/shutdownanimation.zip` (`1080 2400 25`).
- **Static Splash Container**: `logo_a` uses a `12,582,912`-byte `GZ\x05\x00` container holding 5 gzip-compressed 24-bit BMP streams. Slot index `3` (`logo_3`, `7,776,056` bytes uncompressed) is the primary boot splash screen; slots `0`, `1`, `2`, and `4` are battery-charging indicators.

## License
MIT
