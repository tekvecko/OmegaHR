
import os, time
def clean():
    for f in os.listdir(os.path.expanduser("~/OmegaCore/SHADOW_REALM")):
        if f.endswith('.log'): os.remove(f)
