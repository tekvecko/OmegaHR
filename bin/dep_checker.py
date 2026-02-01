
import os
def install_deps():
    # Tichá instalace klíčových balíků
    libs = ["flask", "requests", "termux-api"]
    for lib in libs:
        try:
            __import__(lib.replace("-","_"))
        except ImportError:
            print(f"   [DEP] Instaluji {lib}...")
            os.system(f"pip install {lib} > /dev/null 2>&1")
