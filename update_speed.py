import zipfile

NEW_FPS = 18  # Stock is 25. Try 40 or 45 for fast/snappy, or 18 for slower

def repack_with_fps(zip_name):
    with zipfile.ZipFile(zip_name, "r") as zin:
        items = [(item.filename, zin.read(item.filename)) for item in zin.infolist()]
    with zipfile.ZipFile(zip_name, "w", compression=zipfile.ZIP_STORED) as zout:
        for fname, data in items:
            if fname == "desc.txt":
                data = f"1080 2400 {NEW_FPS}\np 1 0 folder1\np 0 0 folder2\n".encode("utf-8")
            zout.writestr(fname, data)

repack_with_fps("bootanimation.zip")
repack_with_fps("shutdownanimation.zip")

with zipfile.ZipFile("BENMASK_BootAnim_Magisk.zip", "r") as mzin:
    m_items = [(item.filename, mzin.read(item.filename)) for item in mzin.infolist()]
with zipfile.ZipFile("BENMASK_BootAnim_Magisk.zip", "w", compression=zipfile.ZIP_DEFLATED) as mzout:
    for fname, data in m_items:
        if fname == "system/product/media/bootanimation.zip":
            mzout.write("bootanimation.zip", fname)
        elif fname == "system/product/media/shutdownanimation.zip":
            mzout.write("shutdownanimation.zip", fname)
        else:
            mzout.writestr(fname, data)

print(f"Updated boot & shutdown speed to {NEW_FPS} FPS!")
