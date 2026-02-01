import os
import re
import sys
import requests
import google.generativeai as genai
from openai import OpenAI
from omega_config import config

# --- Setup ---
DATA_DIR = os.path.expanduser(f"~/{config['paths']['data_dir']}")
os.makedirs(DATA_DIR, exist_ok=True)

FILES = {
    'genai_code': os.path.join(DATA_DIR, "genai_code.txt"),
    'genai_info': os.path.join(DATA_DIR, "genai_info.txt"),
    'openai_code': os.path.join(DATA_DIR, "openai_code.txt"),
    'openai_info': os.path.join(DATA_DIR, "openai_info.txt"),
    'hf_code': os.path.join(DATA_DIR, "hf_code.txt"),
    'hf_info': os.path.join(DATA_DIR, "hf_info.txt")
}

# --- API Clients ---
def get_google_client():
    key = config['ai']['google_key']
    if not key: return None
    genai.configure(api_key=key)
    return genai.GenerativeModel(config['ai']['google_model'])

def get_openai_client():
    key = config['ai']['openai_key']
    if not key: return None
    return OpenAI(api_key=key)

def save_to_file(filepath, content):
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(str(content) + "\n")

def parse_and_distribute(source, text):
    print(f"   💾 [{source.upper()}] Ukládám data...")
    if not text: text = "No response."
    
    code_pattern = r'```(\w*)\n(.*?)```'
    code_blocks = re.findall(code_pattern, text, re.DOTALL)
    info_content = re.sub(code_pattern, '[CODE MOVED TO FILE]', text, flags=re.DOTALL)
    
    save_to_file(FILES[f'{source}_info'], info_content)
    
    if code_blocks:
        full_code = ""
        for i, (lang, code) in enumerate(code_blocks, 1):
            full_code += f"# --- BLOCK {i} [{lang}] ---\n{code.strip()}\n\n"
        save_to_file(FILES[f'{source}_code'], full_code)
    else:
        save_to_file(FILES[f'{source}_code'], "# No code detected.")

# --- Queries ---
def query_google(model, prompt):
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e: return f"ERROR: {e}"

def query_openai(client, prompt):
    try:
        response = client.chat.completions.create(
            model=config['ai']['openai_model'],
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e: return f"ERROR: {e}"

def query_hf(prompt):
    key = config['ai']['hf_key']
    if not key: return "ERROR: HF Key Missing"
    
    api_url = f"https://api-inference.huggingface.co/models/{config['ai']['hf_model']}"
    headers = {"Authorization": f"Bearer {key}"}
    payload = {
        "inputs": f"[INST] {prompt} [/INST]",
        "parameters": {"max_new_tokens": 1024, "return_full_text": False}
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=payload)
        if response.status_code == 200:
            return response.json()[0]['generated_text']
        else:
            return f"HF ERROR {response.status_code}: {response.text}"
    except Exception as e: return f"ERROR: {e}"

def session_loop(mode):
    print(f"\n🚀 REŽIM: {mode.upper()} (Napiš 'back' pro návrat)")
    print("-" * 40)
    
    g_model = get_google_client()
    o_client = get_openai_client()

    if mode in ['g', 't'] and not g_model: print("⚠️ Google Key chybí!")
    if mode in ['o', 't'] and not o_client: print("⚠️ OpenAI Key chybí!")
    if mode in ['h', 't'] and not config['ai']['hf_key']: print("⚠️ HuggingFace Key chybí!")

    while True:
        try:
            prompt = input(f"📝 {mode.upper()} > ")
        except KeyboardInterrupt: return

        if prompt.lower() in ['back', 'exit', 'quit']: return
        if not prompt.strip(): continue

        if mode in ['g', 't'] and g_model:
            print("   ⏳ Google: Generuji...")
            reply = query_google(g_model, prompt)
            parse_and_distribute("genai", reply)

        if mode in ['o', 't'] and o_client:
            print("   ⏳ OpenAI: Generuji...")
            reply = query_openai(o_client, prompt)
            parse_and_distribute("openai", reply)
        
        if mode in ['h', 't'] and config['ai']['hf_key']:
            print(f"   ⏳ HuggingFace: Generuji...")
            reply = query_hf(prompt)
            parse_and_distribute("hf", reply)
            
        print("   ✅ Hotovo.")

def main():
    print("=== OMEGA BRIDGE V3.1 (LIGHT) ===")
    while True:
        print("\nVyber jádro:")
        print(" [g] Google | [o] OpenAI | [h] Hugging Face")
        print(" [t] TRI-CORE (Vše)")
        print(" [q] Ukončit")
        choice = input("Volba > ").lower()
        if choice in ['g', 'o', 'h', 't']: session_loop(choice)
        elif choice == 'q': sys.exit(0)

if __name__ == "__main__":
    main()
