import google.generativeai as genai
from omega_config import config

def scan_models():
    # 1. Load API Key
    api_key = config['ai']['google_key']
    if not api_key:
        print("❌ ERROR: Google API Key not found in configuration.")
        return

    # 2. Configure GenAI
    try:
        genai.configure(api_key=api_key)
        print("📡 Connecting to Google API to retrieve model list...\n")
        
        print(f"{'MODEL NAME':<40} | {'DISPLAY NAME'}")
        print("-" * 70)

        # 3. List Models
        # We filter only for models that support 'generateContent' (chat/text models)
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"{m.name:<40} | {m.display_name}")

        print("\n✅ Scan complete.")
        print("Tip: Use the 'name' column in your omega_config.py")

    except Exception as e:
        print(f"❌ Connection Failed: {e}")

if __name__ == "__main__":
    scan_models()
