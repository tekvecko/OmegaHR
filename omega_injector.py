import os
import subprocess
from omega_config import config

DATA_DIR = os.path.expanduser(f"~/{config['paths']['data_dir']}")

def main():
    print("=== OMEGA INJECTOR ===")
    print("1. Load Google Code")
    print("2. Load OpenAI Code")
    choice = input("Select Source (1/2): ")
    
    filename = "genai_code.txt" if choice == "1" else "openai_code.txt"
    path = os.path.join(DATA_DIR, filename)
    
    if not os.path.exists(path):
        print("❌ File empty or missing.")
        return

    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    print("\n--- CODE PREVIEW ---")
    print(content)
    print("--------------------")
    
    if input("⚠️  EXECUTE? (y/n): ").lower() != 'y':
        print("🛑 Aborted.")
        return

    # Determine execution type
    if "import " in content or "print(" in content:
        ext, runner = ".py", "python"
    else:
        ext, runner = ".sh", "bash"
        
    temp_file = os.path.join(DATA_DIR, f"temp_exec{ext}")
    with open(temp_file, 'w') as f: f.write(content)
    
    try:
        subprocess.run([runner, temp_file], check=True)
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
