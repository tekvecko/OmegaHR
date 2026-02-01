
import os
def inject_ggez():
    rc = os.path.expanduser("~/.bashrc")
    cmd = "alias ggez='python ~/OmegaCore/omega_orchestrator.py'"
    with open(rc, 'r+') as f:
        if "ggez" not in f.read():
            f.write(f"\n{cmd}\n")
            print("   [SETUP] Alias 'ggez' nainstalován.")
