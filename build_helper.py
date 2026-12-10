import os
import shutil
import sys

DROP = ("opencv_videoio_ffmpeg", "opencv_videoio_msmf")


def tessdeps(src, dst):
    os.makedirs(dst, exist_ok=True)
    local = {f.lower(): f for f in os.listdir(src) if f.lower().endswith(".dll")}
    try:
        import pefile
    except ImportError:
        pefile = None
    if pefile is None:
        need = set(local)
    else:
        need, todo = set(), ["tesseract.exe"]
        while todo:
            name = todo.pop()
            try:
                pe = pefile.PE(os.path.join(src, local.get(name, name)), fast_load=True)
                pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
                                                       pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"]])
            except Exception:
                continue
            for attr in ("DIRECTORY_ENTRY_IMPORT", "DIRECTORY_ENTRY_DELAY_IMPORT"):
                for imp in getattr(pe, attr, []):
                    dll = imp.dll.decode(errors="ignore").lower()
                    if dll in local and dll not in need:
                        need.add(dll)
                        todo.append(dll)
            pe.close()
    shutil.copy2(os.path.join(src, "tesseract.exe"), dst)
    size = 0
    for dll in sorted(need):
        shutil.copy2(os.path.join(src, local[dll]), dst)
        size += os.path.getsize(os.path.join(src, local[dll]))
    print(f"Tesseract: packed {len(need)} of {len(local)} DLLs ({size / 1e6:.0f} MB).")


def patchspec(spec):
    with open(spec, "r", encoding="utf-8") as f:
        text = f.read()
    if "FAAR_DROP" in text:
        return
    line = ("\nFAAR_DROP = %r\na.binaries = [b for b in a.binaries if not any(d in b[0].lower() for d in FAAR_DROP)]\n"
            % (DROP,))
    import re
    text = re.sub(r"text_pos=None", "text_pos=(24, 218)", text)
    text = re.sub(r"text_size=\d+", "text_size=10", text)
    if "text_color" not in text:
        text = text.replace("text_pos=(24, 218)", "text_pos=(24, 218), text_color='#9a9ab4'")
    i = text.index("pyz = PYZ(")
    text = text[:i] + line + "\n" + text[i:]
    with open(spec, "w", encoding="utf-8") as f:
        f.write(text)
    print("Left OpenCV's video DLLs out of the build.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "tessdeps":
        tessdeps(sys.argv[2], sys.argv[3])
    elif cmd == "patchspec":
        patchspec(sys.argv[2])
    else:
        print("usage: build_helper.py tessdeps <tesseract folder> <out folder> | patchspec <file.spec>")
