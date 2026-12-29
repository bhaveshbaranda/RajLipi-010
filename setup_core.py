"""Source-only RajLipi 010 installer support. No font binaries are shipped."""
from __future__ import annotations
import ctypes
import hashlib
import os
import re
import sys
import tempfile
from pathlib import Path
from fontTools.ttLib import TTFont

VERSION = "0.3.1"
SOURCE_NAME = "Kruti Dev 010"
FONT_NAME = "RajLipi 010"
SOURCE_SHA256 = "ae22159585c7cd0c47f763e12701396a979d9945cc594999056097d7e7ab88e4"
# Fingerprint of the tested source's layout/outline/metric tables; this is
# a hash, not embedded source font data. Ignore filename and naming metadata.
FINGERPRINT_TABLES = ("cmap","glyf","loca","hmtx","hhea","maxp","fpgm","prep","cvt ","OS/2")
SOURCE_SIGNATURE = "f093be335bb7ca08ed2332a300d5be903cedef195134cb9ea4c2595409e33c34"
GOV_PRIMARY = "https://rajsmsa.nic.in/public/HindiFont.aspx"
GOV_FALLBACK = "https://bpssc.bihar.gov.in/HFonts.htm"
FONT_REG = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
FONT_FILE = "RajLipi_010.ttf"
MAX_FILE_SIZE = 20 * 1024 * 1024

def signature(font):
    h = hashlib.sha256()
    for tag in FINGERPRINT_TABLES:
        data = font.getTableData(tag)
        h.update(tag.encode("ascii"))
        h.update(len(data).to_bytes(8, "big"))
        h.update(data)
    h.update(font["head"].unitsPerEm.to_bytes(4,"big"))
    return h.hexdigest()

def assess_source(path):
    """Return (compatible, reason). Do not execute or open arbitrary font files."""
    try:
        path = Path(path)
        if path.suffix.lower() != ".ttf" or not path.is_file():
            return False, "Select a TrueType (.ttf) font file."
        if path.stat().st_size > MAX_FILE_SIZE:
            return False, "The selected font exceeds the safe size limit."
        if hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE_SHA256:
            return True, "Exact tested font (SHA-256)"
        with path.open("rb") as stream, TTFont(stream, lazy=True) as font:
            names = {re.sub(r"[^a-z0-9]", "", (font["name"].getDebugName(i) or "").lower())
                     for i in (1, 4, 16)}
            if "krutidev010" not in names:
                return False, "This is not Kruti Dev 010 Regular."
            if signature(font) != SOURCE_SIGNATURE:
                return False, "Kruti Dev 010 found, but this variant is not compatible with the tested mapping."
        return True, "Compatible tested font tables"
    except Exception as e:
        return False, f"Unable to read this font: {type(e).__name__}"

def user_fonts_dir():
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Microsoft" / "Windows" / "Fonts"

def system_fonts_dir():
    return Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"

def registry_font_paths():
    if os.name != "nt":
        return []
    import winreg
    paths = []
    for hive, base in ((winreg.HKEY_CURRENT_USER, user_fonts_dir()), (winreg.HKEY_LOCAL_MACHINE, system_fonts_dir())):
        try:
            with winreg.OpenKey(hive, FONT_REG) as key:
                count = winreg.QueryInfoKey(key)[1]
                for i in range(count):
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        if isinstance(value,str) and "kruti" in name.lower():
                            p = Path(os.path.expandvars(value.strip('"')))
                            paths.append(p if p.is_absolute() else base / p)
                    except OSError:
                        continue
        except OSError:
            pass
    return paths

def download_dirs():
    """Search common personal folders; honor redirected Known Folder registry paths."""
    values = [Path.home() / p for p in ("Downloads","Desktop","Documents")]
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
                for name in ("{374DE290-123F-4565-9164-39C4925E467B}", "Desktop", "Personal"):
                    try:
                        v, _ = winreg.QueryValueEx(key,name)
                        if isinstance(v,str):
                            values.append(Path(os.path.expandvars(v)))
                    except OSError:
                        pass
        except OSError:
            pass
    return values

def iter_ttf(directory, recursive=False, max_depth=2, max_dirs=120):
    """Only scan a bounded number of directories. Do not follow symlinks."""
    pending = [(Path(directory),0)]
    visits = 0
    while pending and visits < max_dirs:
        current, level = pending.pop()
        visits += 1
        try:
            with os.scandir(current) as children:
                for item in children:
                    try:
                        if item.is_file(follow_symlinks=False) and item.name.lower().endswith(".ttf"):
                            yield Path(item.path)
                        elif recursive and level < max_depth and item.is_dir(follow_symlinks=False):
                            pending.append((Path(item.path),level + 1))
                    except OSError:
                        pass
        except OSError:
            pass

class SourceFinder:
    def __init__(self):
        self.cache = {}
    def find(self, include_personal=False):
        candidates = list(registry_font_paths())
        for p in (system_fonts_dir(),user_fonts_dir()):
            candidates.extend(iter_ttf(p))
        if include_personal:
            for p in download_dirs():
                candidates.extend(iter_ttf(p,recursive=True))
        def priority(p):
            n = re.sub(r"[^a-z0-9]","",p.name.lower())
            return (0 if "kruti" in n or "krdev" in n or "krdv" in n or n.startswith("k010") else 1, n)
        seen = set()
        for p in sorted(candidates,key=priority):
            try:
                st = p.stat()
                key = (os.path.normcase(os.path.abspath(p)), st.st_size, st.st_mtime_ns)
                if key in seen:
                    continue
                seen.add(key)
                if key not in self.cache:
                    self.cache[key] = assess_source(p)
                if self.cache[key][0]:
                    return p
            except OSError:
                continue
        if len(self.cache) > 10000:
            self.cache.clear()
        return None

def installed_target():
    return user_fonts_dir() / FONT_FILE

def is_target_font(p):
    try:
        with Path(p).open("rb") as stream, TTFont(stream,lazy=True) as f:
            return f["name"].getDebugName(1)==FONT_NAME and {0x0915,0x093F,0x0964}.issubset(f.getBestCmap())
    except Exception:
        return False

def install_current_user(generated):
    """Install only the locally generated font. No elevation, no unrelated font changes."""
    if os.name != "nt":
        raise RuntimeError("Installation is only supported on Windows.")
    import winreg
    import shutil
    target = installed_target()
    target.parent.mkdir(parents=True,exist_ok=True)
    if not is_target_font(generated):
        raise ValueError("Generated font failed validation.")
    if target.exists() and not is_target_font(target):
        raise RuntimeError("A different file already uses the target path; no files were changed.")
    # Copy atomically; leave any installed font unchanged if the file is locked.
    temp = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".rajlipi-",suffix=".tmp",dir=target.parent,delete=False) as f:
            temp = Path(f.name)
        shutil.copyfile(generated,temp)
        os.replace(temp,target)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,FONT_REG,0,winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key,"RajLipi 010 (TrueType)",0,winreg.REG_SZ,str(target))
    gdi = ctypes.WinDLL("gdi32",use_last_error=True)
    add = gdi.AddFontResourceExW
    add.argtypes = [ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_void_p]
    add.restype = ctypes.c_int
    live = bool(add(str(target),0,None))
    user32 = ctypes.WinDLL("user32",use_last_error=True)
    # WM_FONTCHANGE is broadcast so open apps can refresh their list.
    notify = user32.SendMessageTimeoutW
    notify.argtypes = [ctypes.c_void_p,ctypes.c_uint,ctypes.c_size_t,ctypes.c_ssize_t,ctypes.c_uint,ctypes.c_uint,ctypes.c_void_p]
    notify.restype = ctypes.c_ssize_t
    notify(ctypes.c_void_p(0xFFFF),0x001D,0,0,0x0002,1000,None)
    return target,live

def build_local(source,out):
    """Use the unchanged source-only RajLipi build and verify scripts."""
    compatible,reason=assess_source(source)
    if not compatible:
        raise ValueError(reason)
    import runpy
    import contextlib
    import io
    from verify import verify
    old_argv=sys.argv
    try:
        sys.argv=["build",str(source),str(out)]
        # PyInstaller includes build as a hidden import.
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_module("build", run_name="__main__")
            verify(str(source),str(out))
        if not is_target_font(out):
            raise RuntimeError("The locally generated font failed its final check.")
    finally:
        sys.argv=old_argv
