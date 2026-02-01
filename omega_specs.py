import google.generativeai as genai
from omega_config import config

# --- ZNALOSTNÍ BÁZE OPENAI (Manuální data, API je neposkytuje) ---
OPENAI_SPECS = {
    "gpt-4o":           {"in": "128,000", "out": "4,096"},
    "gpt-4o-mini":      {"in": "128,000", "out": "16,384"},
    "gpt-4-turbo":      {"in": "128,000", "out": "4,096"},
    "gpt-3.5-turbo":    {"in": "16,385",  "out": "4,096"},
    "o1-preview":       {"in": "128,000", "out": "32,768"},
    "o1-mini":          {"in": "128,000", "out": "65,536"}
}

def check_specs():
    print("\n📊 OMEGA SYSTEM: DUAL CORE SPECIFICATIONS")
    print("=" * 75)
    print(f"{'MODEL NAME':<35} | {'INPUT (Context)':<15} | {'OUTPUT (Max)'}")
    print("=" * 75)

    # --- 1. GOOGLE (Dynamický Scan) ---
    api_key = config['ai']['google_key']
    if api_key:
        try:
            genai.configure(api_key=api_key)
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    # Clean names
                    name = m.name.replace('models/', '')
                    in_limit = getattr(m, 'input_token_limit', 'N/A')
                    out_limit = getattr(m, 'output_token_limit', 'N/A')
                    print(f"🔹 {name:<33} | {in_limit:<15} | {out_limit}")
        except Exception as e:
            print(f"❌ Google Error: {e}")
    else:
        print("❌ Google API Key chybí.")

    print("-" * 75)

    # --- 2. OPENAI (Statická Data) ---
    # Jen vypíšeme známá data, protože API to neumí říct samo
    for model, limits in OPENAI_SPECS.items():
        print(f"🔸 {model:<33} | {limits['in']:<15} | {limits['out']}")

    print("=" * 75)
    print("ℹ️  Vysvětlivky:")
    print("   🔹 Google data jsou živá (přímo z API).")
    print("   🔸 OpenAI data jsou statická (dle dokumentace).")

if __name__ == "__main__":
    check_specs()
