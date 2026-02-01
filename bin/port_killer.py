
import os
def kill_ports():
    print("   [KILLER] Čištění portů 5000 a 8080...")
    os.system("pkill -f 'python.*http.server'")
    os.system("pkill -f 'python.*flask'")
    os.system("pkill -f 'omega_sentinel'")
