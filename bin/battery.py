
import subprocess, json
def get_level():
    try:
        res = subprocess.check_output(["termux-battery-status"])
        return json.loads(res).get("percentage", 100)
    except: return 100
