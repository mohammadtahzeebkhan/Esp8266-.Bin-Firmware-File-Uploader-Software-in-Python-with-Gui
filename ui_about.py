import ttkbootstrap as ttk
from tkinter.constants import BOTH, LEFT

def create_about_page(container, switch_page, main_frame):
    about_frame = ttk.Frame(container)
    about_frame.main_frame = main_frame   # store reference to main page

    ttk.Label(about_frame, text="About Developer", font=("Segoe UI", 16, "bold")).pack(pady=10)

    details = (
        "Name: Mohammad Tahzeeb Khan\n"
        "Email: mohammadtahzeebkhan@gmail.com\n"
        "Phone: +91 7486882890\n"
        "Role: Software Developer\n\n"
        "YouTube Channel:"
    )
    ttk.Label(about_frame, text=details, font=("Segoe UI", 11), justify=LEFT).pack(pady=5)

    def open_youtube():
        import webbrowser
        webbrowser.open("https://www.youtube.com/@paradise_hope")

    ttk.Button(about_frame, text="Visit YouTube Channel", bootstyle="info", command=open_youtube).pack(pady=10)
    ttk.Button(about_frame, text="Back", bootstyle="secondary",
               command=lambda: switch_page(about_frame.main_frame)).pack(pady=10)

    return about_frame
