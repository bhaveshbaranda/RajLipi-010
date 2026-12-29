"""RajLipi 010 Setup: source-only Windows installer, MIT license."""
from __future__ import annotations
import os
import queue
import tempfile
import threading
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import webbrowser
from setup_core import (VERSION, GOV_PRIMARY, GOV_FALLBACK, SourceFinder,
                        assess_source, build_local, install_current_user)

class Setup:
    def __init__(self, root):
        self.root=root
        self.root.title("RajLipi 010 Setup")
        self.root.geometry("760x550")
        self.root.minsize(710,530)
        self.root.configure(background="#f0f4f8")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.finder=SourceFinder()
        self.messages=queue.Queue()
        self.stop=threading.Event()
        self.selected=threading.Event()
        self.generation=0
        self.active=False
        self.scanning=False
        self.building=False
        self.found=None
        self.consent=tk.BooleanVar(value=False)
        self.status=tk.StringVar(value="Ready to install")
        self.detail=tk.StringVar(value="Setup will find a compatible Kruti Dev 010 font on this computer.")
        self.create_ui()
        self.root.after(125,self.tick)

    def create_ui(self):
        root=self.root
        style=ttk.Style(root)
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("TFrame",background="#ffffff")
        style.configure("TLabel",background="#ffffff",foreground="#172b40",font=("Segoe UI",11))
        style.configure("Title.TLabel",font=("Segoe UI Semibold",24),foreground="#ffffff",background="#123857")
        style.configure("Sub.TLabel",font=("Segoe UI",11),foreground="#dae9f3",background="#123857")
        style.configure("Action.TButton",font=("Segoe UI Semibold",11),foreground="#ffffff",background="#006e5b",padding=(15,10))
        style.map("Action.TButton",background=[("disabled","#9eb5b1"),("active","#005a4a")])
        style.configure("TButton",font=("Segoe UI",10),padding=(10,7))
        style.configure("TCheckbutton",background="#ffffff",font=("Segoe UI",10),foreground="#172b40")
        style.configure("Horizontal.TProgressbar",troughcolor="#e7edf2",background="#008574",borderwidth=0)
        header=tk.Frame(root,bg="#123857",padx=30,pady=22)
        header.pack(fill="x")
        ttk.Label(header,text="RajLipi 010",style="Title.TLabel").pack(anchor="w")
        ttk.Label(header,text=f"Unicode Hindi • Windows setup • Font version {VERSION}",style="Sub.TLabel").pack(anchor="w",pady=(3,0))
        panel=ttk.Frame(root,padding=(26,20))
        panel.pack(fill="both",expand=True,padx=20,pady=18)
        ttk.Label(panel,text="Install RajLipi 010",font=("Segoe UI Semibold",17)).pack(anchor="w")
        ttk.Label(panel,textvariable=self.status,font=("Segoe UI Semibold",12),foreground="#006e5b").pack(anchor="w",pady=(14,3))
        ttk.Label(panel,textvariable=self.detail,wraplength=640,justify="left").pack(anchor="w",fill="x")
        self.progress=ttk.Progressbar(panel,mode="indeterminate")
        self.progress.pack(fill="x",pady=(14,12))
        self.links=ttk.Frame(panel)
        self.links.pack(fill="x",pady=(0,7))
        self.download=ttk.Button(self.links,text="Rajasthan govt. font download",command=lambda:self.open_page(GOV_PRIMARY),state="disabled")
        self.download.pack(side="left",padx=(0,8))
        self.alt=ttk.Button(self.links,text="Bihar govt. alternate",command=lambda:self.open_page(GOV_FALLBACK),state="disabled")
        self.alt.pack(side="left",padx=(0,8))
        self.browse=ttk.Button(self.links,text="Browse for TTF…",command=self.browse_source,state="disabled")
        self.browse.pack(side="left")
        ttk.Label(panel,text="Source font is not bundled. Download pages are maintained by their respective governments.",wraplength=640,font=("Segoe UI",9),foreground="#607082").pack(anchor="w")
        ttk.Separator(panel).pack(fill="x",pady=12)
        self.agreement=ttk.Checkbutton(panel,text="I have permission to modify the source font for my intended use.",variable=self.consent,command=self.refresh_start)
        self.agreement.pack(anchor="w")
        ttk.Label(panel,text="MIT covers installer code only. It does not license the original or generated font.",font=("Segoe UI",9),foreground="#536579",wraplength=640).pack(anchor="w",pady=(3,0))
        bottom=ttk.Frame(panel); bottom.pack(fill="x",side="bottom",pady=(10,0))
        self.start_button=ttk.Button(bottom,text="Install RajLipi 010",style="Action.TButton",command=self.start,state="disabled")
        self.start_button.pack(side="right")
        self.cancel=ttk.Button(bottom,text="Close",command=self.close)
        self.cancel.pack(side="right",padx=(0,10))
        self.retry=ttk.Button(bottom,text="Check now",command=self.check_now,state="disabled")
        self.retry.pack(side="left")
        if os.name!="nt":
            self.status.set("Windows required")
            self.detail.set("Run this setup on Windows 10 or Windows 11.")
            self.agreement.configure(state="disabled")

    def refresh_start(self):
        self.start_button.configure(state="normal" if self.consent.get() and os.name=="nt" and not self.active else "disabled")

    def start(self):
        if not self.consent.get() or self.active or os.name!="nt": return
        self.active=True
        self.stop.clear()
        self.selected.clear()
        self.generation+=1
        self.agreement.configure(state="disabled")
        self.start_button.configure(state="disabled")
        self.cancel.configure(text="Cancel")
        self.browse.configure(state="normal")
        self.status.set("Searching for Kruti Dev 010…")
        self.detail.set("Checking installed fonts and common download folders. Please wait.")
        self.progress.start(12)
        self.check_now(initial=True)

    def check_now(self,initial=False):
        if not self.active or self.building or self.scanning or self.selected.is_set(): return
        self.scanning=True
        token=self.generation
        def search():
            try:
                result=self.finder.find(include_personal=initial)
                self.messages.put((token,"scan",result))
            except Exception as e:
                self.messages.put((token,"scan_error",str(e)))
        threading.Thread(target=search,daemon=True).start()

    def browse_source(self):
        if not self.active or self.building: return
        path=filedialog.askopenfilename(title="Select compatible Kruti Dev 010 Regular font",filetypes=[("TrueType font","*.ttf")])
        if not path:return
        ok,why=assess_source(path)
        if not ok:
            messagebox.showwarning("Font not compatible",why)
            return
        self.begin_build(Path(path))

    def open_page(self,url):
        if not webbrowser.open(url,new=2):
            messagebox.showinfo("Open in your browser",url)
        self.status.set("Waiting for Kruti Dev 010 installation…")
        self.detail.set("Download the Regular (Normal) font and install it. Keep this setup open. It will check again automatically every 2 seconds.")

    def waiting(self):
        self.status.set("Compatible Kruti Dev 010 not found")
        self.detail.set("Open a government font-download page and install Kruti Dev 010 Regular, or select the TTF manually. Setup will continue automatically when it detects a compatible installed font.")
        self.progress.stop()
        self.download.configure(state="normal")
        self.alt.configure(state="normal")
        self.retry.configure(state="normal")
        self.browse.configure(state="normal")
        self.root.after(2000,self.check_now)

    def begin_build(self,source):
        if not self.active or self.building or not self.consent.get(): return
        self.selected.set()
        self.building=True
        self.status.set("Building and verifying RajLipi 010…")
        self.detail.set(f"Compatible font found: {source.name}. The source stays on this computer; the generated font is checked before installation.")
        self.progress.start(12)
        for button in (self.download,self.alt,self.browse,self.retry,self.cancel):
            button.configure(state="disabled")
        token=self.generation
        def work():
            try:
                with tempfile.TemporaryDirectory(prefix="rajlipi-setup-") as td:
                    out=Path(td)/"RajLipi_010.ttf"
                    build_local(source,out)
                    self.messages.put((token,"installing",None))
                    target,live=install_current_user(out)
                self.messages.put((token,"done",(str(target),live)))
            except Exception as e:
                self.messages.put((token,"error",str(e) or type(e).__name__))
        threading.Thread(target=work,daemon=True).start()

    def tick(self):
        try:
            while True:
                token,kind,data=self.messages.get_nowait()
                if token!=self.generation: continue
                if kind in ("scan","scan_error"):
                    self.scanning=False
                    if self.building or not self.active:continue
                    if kind=="scan" and data:
                        self.begin_build(data)
                    else:self.waiting()
                elif kind=="installing":
                    self.status.set("Installing font for the current Windows user…")
                elif kind=="done":
                    self.progress.stop()
                    self.progress.configure(mode="determinate",value=100)
                    path,live=data
                    self.status.set("Installation successful")
                    self.detail.set("RajLipi 010 is installed for your Windows account. "+("Reopen Microsoft Word and select RajLipi 010." if live else "Restart Word; if needed, sign out and back in to refresh the Windows font list.")+f"\n{path}")
                    self.active=False
                    self.building=False
                    self.cancel.configure(text="Finish",state="normal")
                elif kind=="error":
                    self.progress.stop()
                    self.active=False
                    self.building=False
                    self.status.set("Installation could not be completed")
                    self.detail.set(data+"\nClose open applications if the font file is locked, then try again.")
                    self.cancel.configure(text="Close",state="normal")
                    self.agreement.configure(state="normal")
                    self.refresh_start()
        except queue.Empty:
            pass
        self.root.after(125,self.tick)

    def close(self):
        if self.building:
            messagebox.showinfo("Please wait","Setup is building or installing the font.")
            return
        if self.active and not messagebox.askyesno("Cancel setup","Cancel searching for the source font?"):
            return
        self.stop.set()
        self.generation+=1
        self.root.destroy()

def main():
    root=tk.Tk()
    Setup(root)
    root.mainloop()

if __name__=="__main__":
    # Safe packaged smoke check without GUI or third-party input font.
    import sys
    if len(sys.argv)>1 and sys.argv[1]=="--self-test":
        import importlib.util
        import fontTools
        import verify
        assert importlib.util.find_spec("build") is not None
        assert VERSION=="0.3.1"
        sys.exit(0)
    main()
