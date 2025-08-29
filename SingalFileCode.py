import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import subprocess
import sys
import serial.tools.list_ports
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# ===== Global variables =====
current_ports = []
is_flashing = False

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

# ===== Browse BIN file =====
def browse_file(entry):
    file_path = filedialog.askopenfilename(filetypes=[("BIN files", "*.bin")])
    if file_path:
        entry.delete(0, tk.END)
        entry.insert(0, file_path)

# ===== Get available COM ports =====
def get_ports():
    return [p.device for p in serial.tools.list_ports.comports()]

# ===== Flash firmware =====
def flash_firmware(port, baud, firmware, progress, log_box, btn):
    global is_flashing
    try:
        is_flashing = True
        log_box.insert(tk.END, f"🚀 Starting flash on {port} at {baud} baud...\n")
        btn.config(state=DISABLED)

        cmd = [sys.executable, "-m", "esptool",
               "--chip", "esp8266", "--port", port, "--baud", str(baud),
               "write_flash", "-z", "0x00000", firmware]

        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            log_box.insert(tk.END, line)
            log_box.see(tk.END)
        process.wait()

        if process.returncode == 0:
            log_box.insert(tk.END, "✅ Flash completed successfully!\n")
            messagebox.showinfo("Success", "Firmware flashed successfully!")
        else:
            log_box.insert(tk.END, "❌ Flash failed!\n")
            messagebox.showerror("Error", "Firmware flashing failed!")
    except Exception as e:
        log_box.insert(tk.END, f"❌ Error: {e}\n")
        messagebox.showerror("Error", str(e))
    finally:
        is_flashing = False
        btn.config(state=NORMAL)
        progress["value"] = 0

# ===== Get Chip ID =====
def get_chip_id(port, baud, log_box, chipid_label):
    try:
        cmd = [sys.executable, "-m", "esptool",
               "--chip", "esp8266", "--port", port, "--baud", str(baud),
               "chip-id"]  # use 'chip-id' as recommended
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        output = result.stdout.strip()
        log_box.insert(tk.END, output + "\n")
        for line in output.splitlines():
            if "Chip ID" in line:
                chipid_label.config(text=f"🔎 Chip ID: {line}")
                return True
        return False
    except Exception as e:
        log_box.insert(tk.END, f"❌ Error: {e}\n")
        return False

# ===== Detect USB plug/unplug =====
def detect_port_change(port_combo, baud_entry, log_box, chipid_label, app):
    global current_ports, is_flashing
    if not is_flashing:
        ports = get_ports()
        if ports != current_ports:
            current_ports = ports
            port_combo['values'] = ports
            log_box.insert(tk.END, "🔄 COM ports changed: " + ", ".join(ports) + "\n")
            detected = False
            baud = baud_entry.get()
            for port in ports:
                if get_chip_id(port, baud, log_box, chipid_label):
                    port_combo.set(port)
                    detected = True
                    break
            if not detected:
                chipid_label.config(text="🔎 Chip ID: Not Detected")
    app.after(2000, lambda: detect_port_change(port_combo, baud_entry, log_box, chipid_label, app))

# ===== Start flash thread =====
def start_flash_thread(port_combo, baud_entry, file_entry, progress, log_box, flash_btn):
    port = port_combo.get()
    baud = baud_entry.get()
    firmware = file_entry.get()
    if not port or not firmware:
        messagebox.showerror("Error", "Please select a port and firmware file.")
        return
    threading.Thread(target=flash_firmware, args=(port, baud, firmware, progress, log_box, flash_btn)).start()

# ===== Main UI =====
def main():
    app = ttk.Window(themename="cyborg")
    app.title("⚡ ESP8266 Firmware Uploader")
    app.geometry("900x600")

    container = ttk.Frame(app)
    container.pack(fill=BOTH, expand=True)

    main_frame = ttk.Frame(container)
    main_frame.pack(fill=BOTH, expand=True)

    about_frame = ttk.Frame(container)
    about_frame.pack_forget()

    # ===== Main Page Content =====
    ttk.Label(main_frame, text="⚡ ESP8266 Firmware Uploader", font=("Segoe UI", 18, "bold")).pack(pady=10)

    chipid_frame = ttk.Frame(main_frame)
    chipid_frame.pack(pady=5)

    chipid_label = ttk.Label(chipid_frame, text="🔎 Chip ID: Not Detected", font=("Segoe UI", 12), bootstyle=INFO)
    chipid_label.pack(side=LEFT, padx=(0, 10))

    def copy_chip_id():
        chip_text = chipid_label.cget("text").replace("🔎 Chip ID: ", "")
        if chip_text and chip_text != "Not Detected":
            app.clipboard_clear()
            app.clipboard_append(chip_text)
            messagebox.showinfo("Copied", f"Chip ID {chip_text} copied to clipboard")
        else:
            messagebox.showwarning("Warning", "No Chip ID to copy")

    copy_btn = ttk.Button(chipid_frame, text="📋 Copy", bootstyle=SECONDARY, command=copy_chip_id)
    copy_btn.pack(side=LEFT)

    frame = ttk.Frame(main_frame, padding=10)
    frame.pack(fill=X, pady=5)

    ttk.Label(frame, text="🔌 COM Port:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky=W, pady=5)
    port_combo = ttk.Combobox(frame, values=get_ports(), bootstyle=PRIMARY)
    port_combo.grid(row=0, column=1, padx=10)

    ttk.Label(frame, text="📶 Baud Rate:", font=("Segoe UI", 11)).grid(row=1, column=0, sticky=W, pady=5)
    baud_entry = ttk.Entry(frame, bootstyle=SUCCESS)
    baud_entry.insert(0, "115200")
    baud_entry.grid(row=1, column=1, padx=10)

    ttk.Label(frame, text="📂 Firmware File:", font=("Segoe UI", 11)).grid(row=2, column=0, sticky=W, pady=5)
    file_entry = ttk.Entry(frame, width=40, bootstyle=INFO)
    file_entry.grid(row=2, column=1, padx=10)
    ttk.Button(frame, text="Browse", bootstyle=SECONDARY, command=lambda: browse_file(file_entry)).grid(row=2, column=2, padx=5)

    progress = ttk.Progressbar(main_frame, orient=HORIZONTAL, length=500, mode="determinate", bootstyle=STRIPED)
    progress.pack(pady=15)

    log_box = tk.Text(main_frame, height=8, bg="#1e1e1e", fg="lime", insertbackground="white")
    log_box.pack(fill=BOTH, expand=True, padx=15, pady=5)
    sys.stdout = TextRedirector(log_box)
    sys.stderr = TextRedirector(log_box)

    # ===== Buttons =====
    btn_frame = ttk.Frame(main_frame, padding=10)
    btn_frame.pack()

    flash_btn = ttk.Button(btn_frame, text="⚡ Flash Firmware", bootstyle=SUCCESS,
                           command=lambda: start_flash_thread(port_combo, baud_entry, file_entry, progress, log_box, flash_btn))
    flash_btn.grid(row=0, column=0, padx=15)

    chipid_btn = ttk.Button(btn_frame, text="🔍 Get Chip ID", bootstyle=INFO,
                            command=lambda: get_chip_id(port_combo.get(), baud_entry.get(), log_box, chipid_label))
    chipid_btn.grid(row=0, column=1, padx=15)

    refresh_btn = ttk.Button(btn_frame, text="🔄 Refresh Ports", bootstyle=INFO,
                             command=lambda: detect_port_change(port_combo, baud_entry, log_box, chipid_label, app))
    refresh_btn.grid(row=0, column=2, padx=15)

    about_btn = ttk.Button(btn_frame, text="ℹ️ About", bootstyle=INFO,
                           command=lambda: switch_page(main_frame, about_frame))
    about_btn.grid(row=0, column=3, padx=15)

    # ===== About Page =====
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

    ttk.Button(about_frame, text="Visit YouTube Channel", bootstyle=INFO, command=open_youtube).pack(pady=10)
    ttk.Button(about_frame, text="Back", bootstyle=SECONDARY, command=lambda: switch_page(about_frame, main_frame)).pack(pady=10)

    # ===== Page Switch Function =====
    def switch_page(hide_frame, show_frame):
        hide_frame.pack_forget()
        show_frame.pack(fill=BOTH, expand=True)

    # ===== Start auto-detect =====
    detect_port_change(port_combo, baud_entry, log_box, chipid_label, app)

    app.mainloop()


if __name__ == "__main__":
    main()
