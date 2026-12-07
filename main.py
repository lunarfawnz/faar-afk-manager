import sys
import os
import traceback

if getattr(sys, "frozen", False):
    HERE = os.path.dirname(os.path.abspath(sys.executable))
else:
    HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def _crash(exc_text):
    try:   # don't leave the start-up picture over the error message
        import pyi_splash
        pyi_splash.close()
    except Exception:
        pass
    try:
        from app import remote
        r = remote.CURRENT
        if r is not None and r.s.get("notify_stopped", True) and r.cfg.get("subs"):
            r._send_all(list(r.cfg["subs"]), {"title": "FAAR Manager crashed",
                                              "body": exc_text.strip().splitlines()[-1][:180],
                                              "tag": "crash", "kind": "stopped"})
    except Exception:
        pass
    try:
        base = os.environ.get("LOCALAPPDATA") if sys.platform == "win32" else None
        folder = os.path.join(base, "FAAR Manager") if base else os.path.join(HERE, "data")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "crash.log"), "a", encoding="utf-8") as f:
            f.write(exc_text + "\n")
    except Exception:
        pass
    try:
        import tkinter as tk
        from tkinter import messagebox
        r = tk.Tk()
        r.withdraw()
        messagebox.showerror("FAAR Manager crashed",
                             exc_text[-1500:] + "\n\n(Saved to %LOCALAPPDATA%\\FAAR Manager\\crash.log)")
        r.destroy()
    except Exception:
        pass


def splash(step, total, what):
    """Shows what's loading on the start-up picture (exe only), with a small bar: '■■■□□□  Loading OpenCV'."""
    try:
        import pyi_splash
        n = 12
        done = round(n * step / total)
        pyi_splash.update_text("■" * done + "□" * (n - done) + "   " + what)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        splash(1, 5, "Loading OpenCV and NumPy")
        import numpy  # noqa: F401  (loaded here so the splash can say so; the app uses it)
        import cv2  # noqa: F401
        splash(2, 5, "Loading the text reader and window tools")
        from app import win
        from app import builtin  # noqa: F401
        splash(3, 5, "Loading the app")
        from app.gui import main
        splash(4, 5, "Opening the window")
        main()
    except ImportError:
        _crash(traceback.format_exc() + "\nSomething the app needs isn't installed: double-click run.bat once.")
        sys.exit(1)
    except Exception:
        _crash(traceback.format_exc())
        sys.exit(1)
