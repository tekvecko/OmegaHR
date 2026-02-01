
import sys, os, time
sys.path.append(os.path.expanduser("~/OmegaCore/bin"))
import port_killer, self_heal, dep_checker, alias_injector, model_hunter

def main():
    print("\033[96m╔════════════════════════════════╗")
    print("║   OMEGA GGEZ: SYSTEM START     ║")
    print("╚════════════════════════════════╝\033[0m")
    
    # 1. Support Phase
    alias_injector.inject_ggez()
    port_killer.kill_ports()
    self_heal.check_integrity()
    dep_checker.install_deps()
    
    # 2. AI Check
    model = model_hunter.get_best_model()
    print(f"🧠 AI MODEL LOKALIZOVÁN: \033[92m{model}\033[0m")
    
    # 3. Launch Sentinel (The Ultimate UI)
    print("🚀 SPOUŠTÍM SENTINEL UI (God Mode)...")
    time.sleep(1)
    os.system("python ~/OmegaCore/omega_sentinel.py")

if __name__ == "__main__":
    main()
