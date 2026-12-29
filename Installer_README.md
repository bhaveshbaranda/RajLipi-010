# RajLipi 010 Windows Setup 1.1

A modern Windows 10/11 x64 setup executable for locally building RajLipi 010 v0.3.1 from a compatible, authorized Kruti Dev 010 Regular file. The setup and its build scripts are MIT-licensed; the external source and resulting font are not licensed by this project. No font data is bundled or automatically downloaded.

1. Launch Setup and confirm that you have the necessary rights to modify the source font for your intended use.
2. Click **Install RajLipi 010**. Setup checks Windows Fonts, the current user's fonts, relevant registry entries, Downloads, Desktop and Documents.
3. If no compatible source is present, open one of the government font download pages. Download/Install the Regular/Normal font. Keep Setup open: it rechecks installed fonts every two seconds and automatically proceeds on detection. You can also browse for a compatible TTF without installing it.
4. Setup builds, verifies and installs the resulting font in your current Windows user's Fonts folder. No administrator rights required. Restart Word and choose **RajLipi 010**.

Only the tested source font or a source with matching relevant font tables will be accepted. Other Kruti Dev faces or incompatible versions are rejected instead of silently generating broken glyphs. The listed government download pages are not the source publisher's website and do not establish modification or distribution rights; no direct download or licensing claim is made.

## Build installer on Windows x64
From the repository root:
```powershell
py -3.12 -m pip install -r installer-requirements.txt
py -3.12 -m PyInstaller --noconfirm --clean --onefile --windowed --name RajLipi_010_Setup --hidden-import build --collect-submodules fontTools --collect-all customtkinter --add-data "LICENSE;." --add-data "FONT-LICENSE-STATUS.md;." setup_gui.py
```
The self-contained executable is in dist/. The Windows GitHub Actions workflow builds the executable, runs packaged module and GUI layout smoke checks (without a third-party font), and packages license notices with it. Real Windows font installation and Microsoft Word rendering must still be acceptance-tested on a physical Windows computer. The EXE is unsigned.
