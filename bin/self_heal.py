
import os
def check_integrity():
    req_dirs = [os.path.expanduser("~/OmegaCore/SHADOW_REALM")]
    for d in req_dirs:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"   [HEAL] Obnoven adresář: {d}")
