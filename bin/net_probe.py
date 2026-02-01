
import requests
def is_online():
    try:
        requests.get("http://clients3.google.com/generate_204", timeout=2)
        return True
    except: return False
