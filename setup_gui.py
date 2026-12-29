"""RajLipi 010 Setup — modern Windows installer. MIT license."""
from __future__ import annotations
import os
import queue
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import webbrowser
import customtkinter as ctk
from setup_core import (VERSION, GOV_PRIMARY, GOV_FALLBACK, SourceFinder,
                        assess_source, build_local, install_current_user)

SETUP_VERSION = "1.1"
BG = "#F5F7FA"
WHITE = "#FFFFFF"
NAVY = "#152D37"
NAVY_MUTED = "#ADC2C7"
INK = "#182B36"
MUTED = "#5B6C77"
TEAL = "#087D70"
TEAL_HOVER = "#06665C"
PALE_TEAL = "#E7F5F1"
BORDER = "#DCE4E9"
CARD = "#F5F8FA"

def font(size, weight="normal", family="Segoe UI"):
    return ctk.CTkFont(family=family, size=size, weight=weight)

class Setup:
    def __init__(self, root):
        self.root = root
        self.root.title("RajLipi 010 Setup")
        # CustomTkinter scales dimensions for high-DPI Windows displays.
        self.root.geometry("900x610")
        self.root.minsize(860, 585)
        self.root.configure(fg_color=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.finder = SourceFinder()
        self.messages = queue.Queue()
        self.stop = threading.Event()
        self.selected = threading.Event()
        self.generation = 0
        self.active = False
        self.scanning = False
        self.building = False
        self.poll_id = None
        self.consent = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Ready to install")
        self.detail = tk.StringVar(value="Setup will find a compatible Kruti Dev 010 font on this computer. Your existing typing settings will stay unchanged.")
        self.create_ui()
        self.root.after(125, self.tick)
        self.root.after(75, self.center_window)

    def center_window(self):
        if self.root.winfo_exists():
            self.root.update_idletasks()
            w, h = self.root.winfo_width(), self.root.winfo_height()
            x = max(0, (self.root.winfo_screenwidth() - w) // 2)
            y = max(0, (self.root.winfo_screenheight() - h) // 2)
            self.root.geometry(f"+{x}+{y}")

    def label(self, parent, text="", size=14, weight="normal", color=INK, **kwargs):
        return ctk.CTkLabel(parent, text=text, font=font(size,weight), text_color=color, anchor="w", justify="left", **kwargs)

    def primary(self, parent, text, command, **kwargs):
        return ctk.CTkButton(parent, text=text, command=command, font=font(14,"bold"),
                             height=44, corner_radius=9, fg_color=TEAL, hover_color=TEAL_HOVER,
                             text_color=WHITE, text_color_disabled="#89999E", **kwargs)

    def secondary(self, parent, text, command, **kwargs):
        return ctk.CTkButton(parent, text=text, command=command, font=font(13,"bold"),
                             height=42, corner_radius=9, fg_color=WHITE, hover_color="#EDF3F5",
                             border_width=1, border_color=BORDER, text_color=INK,
                             text_color_disabled="#9CA8AE", **kwargs)

    def create_ui(self):
        root = self.root
        root.grid_columnconfigure(1, weight=1)
        root.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(root, width=252, corner_radius=0, fg_color=NAVY)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(8, weight=1)

        logo = ctk.CTkFrame(side, width=53, height=53, corner_radius=14, fg_color=TEAL)
        logo.grid(row=0,column=0,sticky="w",padx=27,pady=(31,19))
        logo.grid_propagate(False)
        ctk.CTkLabel(logo,text="र",font=font(34,"bold","Nirmala UI"),text_color=WHITE).place(relx=.5,rely=.48,anchor="center")
        self.label(side,"RajLipi 010",26,"bold",WHITE).grid(row=1,column=0,sticky="w",padx=27)
        self.label(side,"Unicode Hindi font",13,color=NAVY_MUTED).grid(row=2,column=0,sticky="w",padx=28,pady=(3,26))
        ctk.CTkFrame(side,height=1,corner_radius=0,fg_color="#3A525A").grid(row=3,column=0,sticky="ew",padx=27,pady=(0,23))

        self.step_circles=[]
        self.step_titles=[]
        self.step_subtitles=[]
        for row, (name,desc) in enumerate((
            ("Find source font","Kruti Dev 010 Regular"),
            ("Build & verify","Unicode conversion"),
            ("Complete","Ready to use"),
        ), start=4):
            item=ctk.CTkFrame(side,fg_color="transparent",corner_radius=0)
            item.grid(row=row,column=0,sticky="ew",padx=26,pady=(0,19))
            item.grid_columnconfigure(1,weight=1)
            circle=ctk.CTkLabel(item,text=str(row-3),font=font(15,"bold"),width=31,height=31,
                               corner_radius=16,fg_color="#36515A",text_color=NAVY_MUTED)
            circle.grid(row=0,column=0,rowspan=2,sticky="n",padx=(0,12),pady=(2,0))
            title=self.label(item,name,14,"bold",NAVY_MUTED)
            title.grid(row=0,column=1,sticky="w")
            subtitle=self.label(item,desc,11,color="#8CA4AD")
            subtitle.grid(row=1,column=1,sticky="w",pady=(0,1))
            self.step_circles.append(circle)
            self.step_titles.append(title)
            self.step_subtitles.append(subtitle)
        self.label(side,"Setup "+SETUP_VERSION+"  /  Font "+VERSION,11,color=NAVY_MUTED).grid(row=9,column=0,sticky="w",padx=27,pady=(0,6))
        self.label(side,"Windows 10 / 11 · 64-bit",11,color="#8CA4AD").grid(row=10,column=0,sticky="w",padx=27,pady=(0,26))

        main=ctk.CTkFrame(root,corner_radius=0,fg_color=WHITE)
        main.grid(row=0,column=1,sticky="nsew")
        main.grid_columnconfigure(0,weight=1)
        main.grid_rowconfigure(0,weight=1)
        content=ctk.CTkFrame(main,corner_radius=0,fg_color=WHITE)
        content.grid(row=0,column=0,sticky="nsew",padx=34,pady=(27,0))
        content.grid_columnconfigure(0,weight=1)
        content.grid_rowconfigure(5,weight=1)
        self.heading=self.label(content,"Install RajLipi 010",29,"bold")
        self.heading.grid(row=0,column=0,sticky="w")
        self.label(content,"Use familiar Hindi typography with real Unicode text.",14,color=MUTED).grid(row=1,column=0,sticky="w",pady=(3,20))

        status_card=ctk.CTkFrame(content,corner_radius=14,fg_color=CARD,border_width=1,border_color=BORDER)
        status_card.grid(row=2,column=0,sticky="ew",pady=(0,16))
        status_card.grid_columnconfigure(1,weight=1)
        self.status_icon=ctk.CTkLabel(status_card,text="→",font=font(24,"bold"),width=48,height=48,
                                     corner_radius=13,fg_color=PALE_TEAL,text_color=TEAL)
        self.status_icon.grid(row=0,column=0,rowspan=2,sticky="n",padx=(20,14),pady=(21,0))
        self.status_label=self.label(status_card,size=17,weight="bold",color=INK,textvariable=self.status)
        self.status_label.grid(row=0,column=1,sticky="ew",padx=(0,19),pady=(19,2))
        self.detail_label=self.label(status_card,size=13,color=MUTED,textvariable=self.detail,wraplength=435)
        self.detail_label.grid(row=1,column=1,sticky="ew",padx=(0,19),pady=(0,13))
        self.progress=ctk.CTkProgressBar(status_card,height=7,corner_radius=4,fg_color="#DFE7EA",
                                         progress_color=TEAL,mode="determinate",determinate_speed=1)
        self.progress.set(0)
        self.progress.grid(row=2,column=0,columnspan=2,sticky="ew",padx=20,pady=(0,20))

        # Options are shown only when no compatible installed source is detected.
        self.links=ctk.CTkFrame(content,corner_radius=0,fg_color="transparent")
        self.links.grid(row=3,column=0,sticky="ew",pady=(0,15))
        self.links.grid_columnconfigure((0,1),weight=1)
        self.label(self.links,"Install Kruti Dev 010",15,"bold").grid(row=0,column=0,columnspan=2,sticky="w",pady=(0,7))
        self.download=self.primary(self.links,"Rajasthan govt. download",lambda:self.open_page(GOV_PRIMARY),state="disabled")
        self.download.grid(row=1,column=0,sticky="ew",padx=(0,7),pady=(0,6))
        self.alt=self.secondary(self.links,"Bihar govt. alternate",lambda:self.open_page(GOV_FALLBACK),state="disabled")
        self.alt.grid(row=1,column=1,sticky="ew",padx=(7,0),pady=(0,6))
        self.browse=self.secondary(self.links,"Browse for TTF…",self.browse_source,state="disabled")
        self.browse.grid(row=2,column=0,sticky="ew",padx=(0,7),pady=(4,0))
        self.retry=self.secondary(self.links,"Check now",self.check_now,state="disabled")
        self.retry.grid(row=2,column=1,sticky="ew",padx=(7,0),pady=(4,0))
        self.label(self.links,"Setup will recheck installed fonts every 2 seconds.",11,color=MUTED).grid(row=3,column=0,columnspan=2,sticky="w",pady=(5,0))
        self.links.grid_remove()

        self.permission=ctk.CTkFrame(content,corner_radius=11,border_width=1,border_color=BORDER,fg_color=WHITE)
        self.permission.grid(row=4,column=0,sticky="ew",pady=(0,12))
        self.permission.grid_columnconfigure(0,weight=1)
        self.agreement=ctk.CTkCheckBox(self.permission,text="I have permission to modify the source font for my intended use.",
            variable=self.consent,command=self.refresh_start,checkbox_width=21,checkbox_height=21,corner_radius=5,
            border_width=1,border_color="#93A6AD",fg_color=TEAL,hover_color=TEAL_HOVER,text_color=INK,font=font(12))
        self.agreement.grid(row=0,column=0,sticky="w",padx=15,pady=(14,5))
        self.label(self.permission,"MIT covers the installer code, not the original or generated font.",11,color=MUTED,wraplength=470).grid(row=1,column=0,sticky="w",padx=43,pady=(0,13))

        footer=ctk.CTkFrame(main,corner_radius=0,fg_color="#F8FAFB")
        footer.grid(row=1,column=0,sticky="ew")
        footer.grid_columnconfigure(0,weight=1)
        ctk.CTkFrame(footer,height=1,corner_radius=0,fg_color=BORDER).grid(row=0,column=0,columnspan=3,sticky="ew")
        self.cancel=self.secondary(footer,"Close",self.close,width=108)
        self.cancel.grid(row=1,column=1,padx=(0,11),pady=19)
        self.start_button=self.primary(footer,"Install RajLipi 010",self.start,width=184,state="disabled")
        self.start_button.grid(row=1,column=2,padx=(0,34),pady=19)
        self.label(footer,"For the current Windows user",11,color=MUTED).grid(row=1,column=0,sticky="w",padx=34)

        self.set_step(1)
        if os.name!="nt":
            self.status.set("Windows required")
            self.detail.set("Run this setup on Windows 10 or Windows 11.")
            self.agreement.configure(state="disabled")

    def set_step(self,step):
        for i, (circle,title,subtitle) in enumerate(zip(self.step_circles,self.step_titles,self.step_subtitles),start=1):
            current=step==i
            done=step>i
            circle.configure(text="✓" if done else str(i),fg_color=TEAL if current or done else "#36515A",
                             text_color=WHITE if current or done else NAVY_MUTED)
            title.configure(text_color=WHITE if current or done else NAVY_MUTED)

    def refresh_start(self):
        self.start_button.configure(state="normal" if self.consent.get() and os.name=="nt" and not self.active else "disabled")

    def stop_poll(self):
        if self.poll_id is not None:
            try: self.root.after_cancel(self.poll_id)
            except tk.TclError: pass
            self.poll_id=None

    def start(self):
        if not self.consent.get() or self.active or os.name!="nt": return
        self.stop.clear()
        self.selected.clear()
        self.generation+=1
        self.active=True
        self.agreement.configure(state="disabled")
        self.permission.grid_remove()
        self.start_button.configure(state="disabled")
        self.cancel.configure(text="Cancel")
        self.status.set("Finding Kruti Dev 010…")
        self.detail.set("Checking installed fonts, the font registry and common download folders.")
        self.status_icon.configure(text="⌕")
        self.set_step(1)
        self.progress.configure(mode="indeterminate")
        self.progress.start()
        self.check_now(initial=True)

    def check_now(self,initial=False):
        self.stop_poll()
        if not self.active or self.building or self.scanning or self.selected.is_set(): return
        self.scanning=True
        token=self.generation
        def search():
            try:
                self.messages.put((token,"scan",self.finder.find(include_personal=initial)))
            except Exception as e:
                self.messages.put((token,"scan_error",str(e)))
        threading.Thread(target=search,daemon=True).start()

    def browse_source(self):
        if not self.active or self.building: return
        path=filedialog.askopenfilename(title="Select compatible Kruti Dev 010 Regular font",filetypes=[("TrueType font","*.ttf")])
        if not path: return
        ok,why=assess_source(path)
        if not ok:
            messagebox.showwarning("Font not compatible",why)
            return
        self.begin_build(Path(path))

    def open_page(self,url):
        if not webbrowser.open(url,new=2):
            messagebox.showinfo("Open in your browser",url)
        self.status.set("Waiting for Kruti Dev 010…")
        self.detail.set("Download and install the Regular / Normal font. Keep this window open; setup will continue automatically.")

    def waiting(self):
        self.status.set("Kruti Dev 010 not found")
        self.detail.set("Download a compatible Regular font from a government website, install it, or select the TTF file.")
        self.status_icon.configure(text="↓",fg_color="#EAF1F4",text_color="#375F70")
        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.progress.set(0)
        self.links.grid()
        for button in (self.download,self.alt,self.browse,self.retry):
            button.configure(state="normal")
        self.stop_poll()
        self.poll_id=self.root.after(2000,self.check_now)

    def begin_build(self,source):
        if not self.active or self.building or not self.consent.get(): return
        self.stop_poll()
        self.selected.set()
        self.building=True
        self.links.grid_remove()
        self.set_step(2)
        self.status.set("Building & verifying RajLipi 010")
        self.status_icon.configure(text="↻",fg_color=PALE_TEAL,text_color=TEAL)
        self.detail.set(f"Compatible font found: {source.name}. Converting the font locally and checking the output.")
        self.progress.configure(mode="indeterminate")
        self.progress.start()
        for button in (self.download,self.alt,self.browse,self.retry,self.cancel): button.configure(state="disabled")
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
                    if self.building or not self.active: continue
                    if kind=="scan" and data: self.begin_build(data)
                    else: self.waiting()
                elif kind=="installing":
                    self.status.set("Installing RajLipi 010…")
                    self.detail.set("Registering the verified font for your Windows account.")
                elif kind=="done":
                    self.progress.stop()
                    self.progress.configure(mode="determinate")
                    self.progress.set(1)
                    path,live=data
                    self.set_step(4)
                    self.heading.configure(text="You're all set.")
                    self.status_icon.configure(text="✓",fg_color=PALE_TEAL,text_color=TEAL)
                    self.status.set("Installation successful")
                    self.detail.set("RajLipi 010 is ready to use. "+("Reopen Microsoft Word and select RajLipi 010." if live else "Restart Word; if needed, sign out and back in to refresh the font list."))
                    self.active=False
                    self.building=False
                    self.cancel.grid_remove()
                    self.start_button.configure(text="Finish",command=self.close,state="normal")
                elif kind=="error":
                    self.progress.stop()
                    self.progress.configure(mode="determinate")
                    self.progress.set(0)
                    self.active=False
                    self.building=False
                    self.status_icon.configure(text="!",fg_color="#FBEAE5",text_color="#A64332")
                    self.status.set("Installation could not be completed")
                    self.detail.set(data+"\nClose open applications if the font file is locked, then try again.")
                    self.cancel.configure(text="Close",state="normal")
                    self.permission.grid()
                    self.agreement.configure(state="normal")
                    self.refresh_start()
        except queue.Empty: pass
        self.root.after(125,self.tick)

    def close(self):
        if self.building:
            messagebox.showinfo("Please wait","Setup is building or installing the font.")
            return
        if self.active and not messagebox.askyesno("Cancel setup","Cancel searching for the source font?"):
            return
        self.stop.set()
        self.stop_poll()
        self.generation+=1
        self.root.destroy()

def create_root():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("green")
    return ctk.CTk()

def main():
    root=create_root()
    Setup(root)
    root.mainloop()

def self_test():
    """Verify bundled modules; optional UI measurement exercises states without font data."""
    import importlib.util
    import fontTools
    import verify
    assert importlib.util.find_spec("build") is not None
    assert VERSION=="0.3.1"
    assert ctk.__version__
    assert SETUP_VERSION=="1.1"

def ui_test():
    """GUI construction/layout smoke check. No font scanning or installation."""
    root=create_root()
    app=Setup(root)
    root.update_idletasks()
    root.update()
    try:
        # Verify both the ready and waiting layouts do not overlap the footer.
        assert app.heading.winfo_ismapped()
        assert app.start_button.winfo_ismapped()
        app.active=True
        app.permission.grid_remove()
        root.geometry("860x585")
        app.waiting()
        app.stop_poll()
        root.update_idletasks()
        root.update()
        for button in (app.download,app.alt,app.browse,app.retry,app.start_button):
            assert button.winfo_ismapped()
            assert button.winfo_rooty()+button.winfo_height() <= root.winfo_rooty()+root.winfo_height()+1
        assert app.retry.winfo_rooty()+app.retry.winfo_height() <= app.start_button.winfo_rooty()
        preview=os.environ.get("RAJLIPI_UI_PREVIEW")
        if preview:
            from PIL import ImageGrab
            root.update_idletasks()
            root.lift()
            root.update()
            x,y=root.winfo_rootx(),root.winfo_rooty()
            im=ImageGrab.grab(bbox=(x,y,x+root.winfo_width(),y+root.winfo_height()))
            im.save(preview)
    finally:
        root.destroy()

if __name__=="__main__":
    import sys
    if "--self-test" in sys.argv[1:]:
        self_test()
        sys.exit(0)
    if "--ui-test" in sys.argv[1:]:
        ui_test()
        sys.exit(0)
    main()
