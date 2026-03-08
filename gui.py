import tkinter as tk
from tkinter import filedialog
from tkinter.scrolledtext import ScrolledText
import hashlib
import os
import json
import threading
import time
import datetime

BASELINE_FILE = "baseline.json"
LOG_FILE = "fim_logs.txt"
IGNORED_FILES = [BASELINE_FILE, LOG_FILE]  # Files to ignore from monitoring


class FIM_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("File Integrity Monitoring System")
        self.root.geometry("1500x900")
        self.root.configure(bg="#0b1120")

        self.monitoring = False
        self.baseline = {}

        # Change counters
        self.modified_count = 0
        self.new_count = 0
        self.deleted_count = 0

        self.build_gui()

    # ---------------- GUI ---------------- #
    def build_gui(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg="#111827", width=280)
        self.sidebar.pack(side="left", fill="y")

        tk.Label(self.sidebar, text="FIM TOOL", fg="#38bdf8", bg="#111827",
                 font=("Segoe UI", 28, "bold")).pack(pady=(40, 10))

        self.btn_baseline = tk.Button(self.sidebar, text="Generate Baseline", font=("Segoe UI", 14),
                                      bg="#1f2937", fg="white", bd=0, relief="flat",
                                      command=self.generate_baseline)
        self.btn_baseline.pack(fill="x", padx=20, pady=10)

        self.btn_start = tk.Button(self.sidebar, text="Start Monitoring", font=("Segoe UI", 14),
                                   bg="#1f2937", fg="white", bd=0, relief="flat",
                                   command=self.start_monitoring)
        self.btn_start.pack(fill="x", padx=20, pady=10)

        self.btn_stop = tk.Button(self.sidebar, text="Stop Monitoring", font=("Segoe UI", 14),
                                  bg="#1f2937", fg="white", bd=0, relief="flat",
                                  command=self.stop_monitoring)
        self.btn_stop.pack(fill="x", padx=20, pady=10)

        # Main area
        self.main_area = tk.Frame(self.root, bg="#0b1120")
        self.main_area.pack(side="right", fill="both", expand=True)

        # Header
        tk.Label(self.main_area, text="File Integrity Monitoring Dashboard",
                 font=("Segoe UI", 24, "bold"), fg="white", bg="#0b1120").pack(anchor="w", padx=20, pady=(20, 10))

        # Directory selection
        dir_frame = tk.Frame(self.main_area, bg="#0b1120")
        dir_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.path_var = tk.StringVar()
        entry = tk.Entry(dir_frame, textvariable=self.path_var, font=("Segoe UI", 14), width=80)
        entry.pack(side="left", fill="x", expand=True)

        tk.Button(dir_frame, text="Browse", font=("Segoe UI", 12), bg="#1f2937", fg="white",
                  bd=0, relief="flat", command=self.browse).pack(side="left", padx=10)

        # Status bar
        self.status_frame = tk.Frame(self.main_area, bg="#111827", height=40)
        self.status_frame.pack(fill="x", padx=20, pady=(0, 10))
        self.status_label = tk.Label(self.status_frame, text="Status: Ready", font=("Segoe UI", 12),
                                     bg="#111827", fg="white", anchor="w")
        self.status_label.pack(side="left", padx=10)

        # Live monitoring indicator
        self.indicator = tk.Label(self.status_frame, text="●", font=("Segoe UI", 16),
                                  bg="#111827", fg="#22c55e")
        self.indicator.pack(side="right", padx=10)

        # Change counters
        self.counter_label = tk.Label(self.status_frame,
                                      text="Modified: 0 | New: 0 | Deleted: 0",
                                      font=("Segoe UI", 12),
                                      bg="#111827", fg="white")
        self.counter_label.pack(side="right", padx=150)

        # Log area
        self.log_area = ScrolledText(self.main_area, font=("Consolas", 13), bg="#1e293b",
                                     fg="#e2e8f0", insertbackground="white")
        self.log_area.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.log_area.tag_config("SAFE", foreground="#22c55e")
        self.log_area.tag_config("WARN", foreground="#f59e0b")
        self.log_area.tag_config("ERROR", foreground="#ef4444")

    # ---------------- UTILS ---------------- #
    def timestamp(self):
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def log(self, message, tag=None):
        msg = f"[{self.timestamp()}] {message}\n"
        self.log_area.insert(tk.END, msg, tag)
        self.log_area.see(tk.END)
        with open(LOG_FILE, "a") as f:
            f.write(msg)

    def browse(self):
        folder = filedialog.askdirectory()
        if folder:
            self.path_var.set(folder)

    def hash_file(self, filepath):
        sha256 = hashlib.sha256()
        try:
            with open(filepath, "rb") as f:
                while chunk := f.read(4096):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except:
            return None

    # ---------------- BASELINE ---------------- #
    def generate_baseline(self):
        folder = self.path_var.get()
        if not folder:
            self.log("Select a directory first.", "ERROR")
            return

        self.baseline = {}
        for root, _, files in os.walk(folder):
            for file in files:
                if file in IGNORED_FILES:
                    continue
                path = os.path.join(root, file)
                self.baseline[path] = self.hash_file(path)

        with open(BASELINE_FILE, "w") as f:
            json.dump(self.baseline, f, indent=4)

        self.log("Baseline generated successfully.", "SAFE")
        self.status_label.config(text="Status: Baseline Created")
        self.indicator.config(fg="#22c55e")

        # Reset counters
        self.modified_count = 0
        self.new_count = 0
        self.deleted_count = 0
        self.update_counters()

    # ---------------- PRE-EXISTING CHECK ---------------- #
    def verify_baseline(self):
        folder = self.path_var.get()
        current_files = {}

        for root, _, files in os.walk(folder):
            for file in files:
                if file in IGNORED_FILES:
                    continue
                path = os.path.join(root, file)
                current_files[path] = self.hash_file(path)

        modified_temp = 0
        new_temp = 0
        deleted_temp = 0

        # Check modified & deleted
        for file, old_hash in self.baseline.items():
            if file not in current_files:
                self.log(f"DELETED (pre-existing): {file}", "ERROR")
                deleted_temp += 1
            elif current_files[file] != old_hash:
                self.log(f"MODIFIED (pre-existing): {file}", "WARN")
                modified_temp += 1

        # Check new files
        for file in current_files:
            if file not in self.baseline:
                self.log(f"NEW FILE (pre-existing): {file}", "WARN")
                new_temp += 1

        self.modified_count += modified_temp
        self.new_count += new_temp
        self.deleted_count += deleted_temp
        self.update_counters()

    # ---------------- MONITORING ---------------- #
    def monitor_loop(self):
        self.log("Monitoring started.", "SAFE")
        self.indicator.config(fg="#22c55e")

        while self.monitoring:
            time.sleep(5)
            current_files = {}
            folder = self.path_var.get()
            if not folder:
                continue

            for root, _, files in os.walk(folder):
                for file in files:
                    if file in IGNORED_FILES:
                        continue
                    path = os.path.join(root, file)
                    current_files[path] = self.hash_file(path)

            modified_temp = 0
            new_temp = 0
            deleted_temp = 0

            # Check modified & deleted
            for file, old_hash in self.baseline.items():
                if file not in current_files:
                    self.log(f"DELETED: {file}", "ERROR")
                    deleted_temp += 1
                elif current_files[file] != old_hash:
                    self.log(f"MODIFIED: {file}", "WARN")
                    modified_temp += 1

            # Check new files
            for file in current_files:
                if file not in self.baseline:
                    self.log(f"NEW FILE: {file}", "WARN")
                    new_temp += 1

            self.modified_count += modified_temp
            self.new_count += new_temp
            self.deleted_count += deleted_temp
            self.update_counters()

        self.log("Monitoring stopped.", "ERROR")
        self.indicator.config(fg="#22c55e")

    def update_counters(self):
        self.counter_label.config(
            text=f"Modified: {self.modified_count} | New: {self.new_count} | Deleted: {self.deleted_count}")

    def start_monitoring(self):
        if not os.path.exists(BASELINE_FILE):
            self.log("Generate baseline first.", "ERROR")
            return

        with open(BASELINE_FILE) as f:
            self.baseline = json.load(f)

        # Immediately check for pre-existing changes
        self.verify_baseline()

        if not self.monitoring:
            self.monitoring = True
            threading.Thread(target=self.monitor_loop, daemon=True).start()
            self.status_label.config(text="Status: Monitoring Running")

    def stop_monitoring(self):
        self.monitoring = False
        self.status_label.config(text="Status: Monitoring Stopped")


if __name__ == "__main__":
    root = tk.Tk()
    app = FIM_GUI(root)
    root.mainloop()
