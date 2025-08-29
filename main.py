import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH
from PIL import Image, ImageTk   # pip install pillow

from ui_main import create_main_page
from ui_about import create_about_page


def show_splash(app, load_main_ui):
    app.withdraw()  # hide main window

    splash = ttk.Toplevel()
    splash.overrideredirect(True)

    # --- Center splash on screen ---
    w, h = 500, 500
    ws, hs = splash.winfo_screenwidth(), splash.winfo_screenheight()
    x, y = (ws // 2 - w // 2), (hs // 2 - h // 2)
    splash.geometry(f"{w}x{h}+{x}+{y}")

    frame = ttk.Frame(splash, padding=20)
    frame.pack(fill="both", expand=True)

    # --- Logo image ---
    try:
        img = Image.open("tahzeeb.png")
        img = img.resize((250, 250))
        splash.img = ImageTk.PhotoImage(img)
        ttk.Label(frame, image=splash.img).pack(pady=10)
    except Exception as e:
        ttk.Label(frame, text="⚡ ESP8266 Uploader", font=("Segoe UI", 16, "bold")).pack(pady=40)

    # --- Title + tagline ---
    ttk.Label(frame, text="🔌 ESP8266 Firmware Uploader", font=("Segoe UI", 14, "bold")).pack(pady=10)
    ttk.Label(frame, text="Loading, please wait...").pack(pady=5)

    # --- Progressbar ---
    progress = ttk.Progressbar(frame, mode="indeterminate")
    progress.pack(fill="x", padx=20, pady=15)
    progress.start(10)

    # --- Footer ---
    ttk.Label(frame, text="Made by Mohammad Tahzeeb Khan", font=("Segoe UI", 9, "italic")).pack(side="bottom", pady=5)

    def close_splash():
        splash.destroy()
        app.deiconify()
        load_main_ui()

    app.after(2500, close_splash)


def main():
    app = ttk.Window(themename="cyborg")
    app.title("⚡ ESP8266 Firmware Uploader")
    app.geometry("900x600")

    container = ttk.Frame(app)
    container.pack(fill=BOTH, expand=True)

    frames = {}

    def switch_page(target_frame):
        for f in frames.values():
            f.pack_forget()
        target_frame.pack(fill=BOTH, expand=True)

    def load_main_ui():
        about_frame = create_about_page(container, switch_page, None)
        main_frame = create_main_page(app, container, switch_page, about_frame)

        about_frame.main_frame = main_frame  # allow "back" button to return
        frames["main"] = main_frame
        frames["about"] = about_frame

        switch_page(main_frame)

    # show splash before loading UI
    show_splash(app, load_main_ui)

    app.mainloop()


if __name__ == "__main__":
    main()
