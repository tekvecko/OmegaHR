
from datetime import datetime
def log(msg, file_path):
    with open(file_path, 'a') as f:
        f.write(f"[{datetime.now()}] {msg}\n")
