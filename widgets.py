import tkinter as tk

# ===== Logger to redirect stdout/stderr to Text widget =====
class TextRedirector:
    def __init__(self, widget):
        self.widget = widget

    def write(self, string):
        self.widget.insert(tk.END, string, "log")
        self.widget.see(tk.END)
        self.widget.update_idletasks()

    def flush(self):
        pass

