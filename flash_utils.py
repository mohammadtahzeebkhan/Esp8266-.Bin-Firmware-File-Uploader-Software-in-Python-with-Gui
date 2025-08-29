import subprocess
import sys
import serial.tools.list_ports
from tkinter import messagebox

# ===== Get available COM ports =====
def get_ports():
    return [p.device for p in serial.tools.list_ports.comports()]

# ===== Flash firmware =====
def flash_firmware(port, baud, firmware, progress, log_box, btn):
    try:
        log_box.insert("end", f"🚀 Starting flash on {port} at {baud} baud...\n")
        btn.config(state="disabled")
        cmd = [sys.executable, "-m", "esptool",
               "--chip", "esp8266", "--port", port, "--baud", str(baud),
               "write_flash", "-z", "0x00000", firmware]

        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            log_box.insert("end", line)
            log_box.see("end")
        process.wait()

        if process.returncode == 0:
            log_box.insert("end", "✅ Flash completed successfully!\n")
            messagebox.showinfo("Success", "Firmware flashed successfully!")
        else:
            log_box.insert("end", "❌ Flash failed!\n")
            messagebox.showerror("Error", "Firmware flashing failed!")
    except Exception as e:
        log_box.insert("end", f"❌ Error: {e}\n")
        messagebox.showerror("Error", str(e))
    finally:
        btn.config(state="normal")
        progress["value"] = 0

# ===== Get Chip ID =====
def get_chip_id(port, baud, log_box, chipid_label):
    try:
        cmd = [sys.executable, "-m", "esptool",
               "--chip", "esp8266", "--port", port, "--baud", str(baud),
               "chip_id"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        output = result.stdout.strip()
        log_box.insert("end", output + "\n")
        for line in output.splitlines():
            if "Chip ID" in line:
                chipid_label.config(text=f"🔎 {line}")
                return True
        return False
    except Exception as e:
        log_box.insert("end", f"❌ Error: {e}\n")
        return False
