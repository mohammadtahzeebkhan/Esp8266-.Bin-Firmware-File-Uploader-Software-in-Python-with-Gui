import threading
from tkinter import filedialog
import ttkbootstrap as ttk
from flash_utils import get_ports, flash_firmware, get_chip_id
import tkinter as tk   # for log_box.insert(tk.END,...)

# globals for tracking
current_ports = []
is_flashing = False

def create_main_page(app, container, switch_page, about_frame):
    main_frame = ttk.Frame(container)

    # ===== File Selection =====
    file_frame = ttk.LabelFrame(main_frame, text="Firmware File", padding=10)
    file_frame.pack(fill="x", padx=20, pady=10)

    file_entry = ttk.Entry(file_frame, width=50)
    file_entry.pack(side="left", padx=5)

    def browse_file():
        filename = filedialog.askopenfilename(filetypes=[("BIN files", "*.bin")])
        if filename:
            file_entry.delete(0, "end")
            file_entry.insert(0, filename)

    ttk.Button(file_frame, text="Browse", command=browse_file).pack(side="left", padx=5)

    # ===== Port Selection =====
    port_frame = ttk.LabelFrame(main_frame, text="Connection", padding=10)
    port_frame.pack(fill="x", padx=20, pady=10)

    ttk.Label(port_frame, text="Port:").pack(side="left", padx=5)
    port_combo = ttk.Combobox(port_frame, values=get_ports(), width=20, state="readonly")
    port_combo.pack(side="left", padx=5)

    ttk.Label(port_frame, text="Baud:").pack(side="left", padx=5)
    baud_entry = ttk.Entry(port_frame, width=10)
    baud_entry.insert(0, "115200")
    baud_entry.pack(side="left", padx=5)

    # ===== Chip ID Display =====
    chipid_label = ttk.Label(main_frame, text="🔎 Chip ID: Not Detected", font=("Segoe UI", 10, "bold"))
    chipid_label.pack(pady=5)

    # ===== Flash & About Buttons =====
    btn_frame = ttk.Frame(main_frame)
    btn_frame.pack(pady=10)

    progress = ttk.Progressbar(main_frame, mode="determinate")
    progress.pack(fill="x", padx=20, pady=10)

    log_box = ttk.Text(main_frame, height=12)
    log_box.pack(fill="both", expand=True, padx=20, pady=10)

    status_bar = ttk.Label(main_frame, text="⚡ Ready", anchor="w", bootstyle="inverse-light")
    status_bar.pack(fill="x", side="bottom")

    # ===== Detect COM port changes =====
    def detect_port_change():
        global current_ports, is_flashing
        if not is_flashing:
            ports = get_ports()
            if ports != current_ports:
                # update list
                current_ports = ports
                port_combo['values'] = ports
                log_box.insert(tk.END, "🔄 COM ports changed: " + (", ".join(ports) if ports else "None") + "\n")
                log_box.see(tk.END)

                # try detecting chip
                detected = False
                baud = baud_entry.get()
                for port in ports:
                    if get_chip_id(port, baud, log_box, chipid_label):
                        port_combo.set(port)
                        detected = True
                        break
                if not detected:
                    chipid_label.config(text="🔎 Chip ID: Not Detected")

        # run again in 2s
        app.after(2000, detect_port_change)

    # start port change watcher
    detect_port_change()

    # ===== Flash firmware =====
    def start_flash():
        global is_flashing
        is_flashing = True
        status_bar.config(text="⏳ Uploading firmware...", bootstyle="info")

        def run_flash():
            success = flash_firmware(port_combo.get(), baud_entry.get(), file_entry.get(),
                                     progress, log_box, flash_btn)

            # re-enable auto detect after flash
            is_flashing = False

            # update status bar
            if success:
                status_bar.config(text="✅ Flash completed successfully", bootstyle="success")
            else:
                status_bar.config(text="❌ Flash failed. Check log.", bootstyle="danger")

        threading.Thread(target=run_flash, daemon=True).start()

    flash_btn = ttk.Button(btn_frame, text="⚡ Flash Firmware", bootstyle="success", command=start_flash)
    flash_btn.grid(row=0, column=0, padx=15)

    about_btn = ttk.Button(btn_frame, text="ℹ️ About", bootstyle="info", command=lambda: switch_page(about_frame))
    about_btn.grid(row=0, column=1, padx=15)

    return main_frame
