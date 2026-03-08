import hashlib
import os
import json
import time

BASELINE_FILE = "baseline.json"
LOG_FILE = "logs.json"


# -----------------------------
# HASH GENERATION
# -----------------------------
def calculate_hash(filepath):
    sha256 = hashlib.sha256()

    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(4096):
                sha256.update(chunk)
        return sha256.hexdigest()

    except Exception:
        return None


# -----------------------------
# BASELINE CREATION
# -----------------------------
def create_baseline(folder_path):
    baseline = {}

    for root, _, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)
            file_hash = calculate_hash(full_path)

            if file_hash:
                baseline[full_path] = file_hash

    with open(BASELINE_FILE, "w") as f:
        json.dump(baseline, f, indent=4)

    return "Baseline created successfully"


# -----------------------------
# LOAD BASELINE
# -----------------------------
def load_baseline():
    if not os.path.exists(BASELINE_FILE):
        return {}

    with open(BASELINE_FILE, "r") as f:
        return json.load(f)


# -----------------------------
# LOGGING
# -----------------------------
def log_event(event):
    logs = []

    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            logs = json.load(f)

    logs.append(event)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)


# -----------------------------
# INTEGRITY CHECK
# -----------------------------
def scan_integrity(folder_path):
    baseline = load_baseline()
    current_state = {}

    results = {
        "modified": [],
        "deleted": [],
        "new": []
    }

    # scan current files
    for root, _, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)
            current_hash = calculate_hash(full_path)

            if current_hash:
                current_state[full_path] = current_hash

                # modified file
                if full_path in baseline:
                    if baseline[full_path] != current_hash:
                        results["modified"].append(full_path)
                        log_event({
                            "file": full_path,
                            "action": "MODIFIED",
                            "time": time.ctime()
                        })
                else:
                    # new file
                    results["new"].append(full_path)
                    log_event({
                        "file": full_path,
                        "action": "NEW FILE",
                        "time": time.ctime()
                    })

    # deleted files
    for file in baseline:
        if file not in current_state:
            results["deleted"].append(file)
            log_event({
                "file": file,
                "action": "DELETED",
                "time": time.ctime()
            })

    return results
