import subprocess
import sys
import os
from omega_config import config
import Mid_inout as bridge

LOG_DIR = os.path.expanduser(f"~/{config['paths']['logs']}")
SNAPSHOT = os.path.join(LOG_DIR, "snapshot.txt")

def main():
    if len(sys.argv) < 2:
        print("Usage: python omega_observer.py \"<command>\" [g/o]")
        sys.exit(1)
        
    cmd = sys.argv[1]
    target = sys.argv[2].lower() if len(sys.argv) > 2 else 'g'
    
    print(f"👁️  OBSERVING: {cmd}")
    
    try:
        process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        output = []
        for line in process.stdout:
            print(line, end='')
            output.append(line)
        process.wait()
        
        full_log = "".join(output)
        with open(SNAPSHOT, 'w') as f:
            f.write(f"CMD: {cmd}\nCODE: {process.returncode}\nOUTPUT:\n{full_log}")
            
        if process.returncode != 0:
            print("\n⚠️  FAILURE DETECTED.")
            if input("🚀 Analyze Failure? (y/n): ").lower() == 'y':
                prompt = f"Analyze this Termux error logs and FIX the code:\n\n{full_log}"
                if target == 'g':
                    bridge.parse_and_distribute("genai", bridge.query_google(prompt))
                else:
                    bridge.parse_and_distribute("openai", bridge.query_openai(prompt))
                print("✅ Analysis sent to Bridge.")
        else:
            print("\n✅ SUCCESS.")

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")

if __name__ == "__main__":
    main()
