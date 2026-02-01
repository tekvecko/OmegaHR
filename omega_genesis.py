import os
import requests
import re
import sys
import time
import google.generativeai as genai
from openai import OpenAI
from omega_config import config

# --- SETUP ---
WEB_DIR = os.path.expanduser(f"~/{config['paths']['root']}/templates")
LOG_FILE = os.path.expanduser(f"~/{config['paths']['root']}/logs/genesis_log.txt")
os.makedirs(WEB_DIR, exist_ok=True)

# --- AI WRAPPERS ---
def get_google_plan(topic):
    print(f"\n🧠 [1/4] GOOGLE: Navrhuji architekturu pro '{topic}'...")
    genai.configure(api_key=config['ai']['google_key'])
    model = genai.GenerativeModel(config['ai']['google_model'])
    return model.generate_content(f"Navrhni strukturu moderní One-Page Landing Page pro téma: '{topic}'. Jen body.").text

def get_hf_content(plan):
    print(f"🗣️ [2/4] HUGGING FACE: Píšu obsah...")
    key = config['ai']['hf_key']
    if not key: return "Lorem Ipsum text (HF Key missing)"
    
    try:
        api_url = f"https://api-inference.huggingface.co/models/{config['ai']['hf_model']}"
        headers = {"Authorization": f"Bearer {key}"}
        payload = {"inputs": f"[INST] Napiš 3 marketingové nadpisy pro tento web: {plan[:300]} [/INST]", "parameters": {"max_new_tokens": 300}}
        response = requests.post(api_url, headers=headers, json=payload)
        return response.json()[0]['generated_text']
    except:
        return "Marketingový text se nepodařilo vygenerovat."

def get_openai_code(plan, content):
    print(f"👨‍💻 [3/4] OPENAI: Programuji HTML/CSS...")
    client = OpenAI(api_key=config['ai']['openai_key'])
    prompt = (
        f"Vytvoř kompletní HTML5 soubor (včetně CSS v <style>) pro landing page.\n"
        f"PLAN: {plan}\nOBSAH: {content}\n"
        "Použij tmavý 'Cyberpunk' design (Neonové barvy). Kód musí být validní."
    )
    response = client.chat.completions.create(
        model=config['ai']['openai_model'],
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def analyze_result(code):
    print(f"🕵️ [4/4] ANALÝZA: Kontroluji kvalitu kódu...")
    genai.configure(api_key=config['ai']['google_key'])
    model = genai.GenerativeModel(config['ai']['google_model'])
    
    prompt = (
        "Jsi Senior Code Reviewer. Zde je vygenerovaný HTML kód.\n"
        "1. Zhodnoť jeho kvalitu (1-10).\n"
        "2. Najdi případné chyby (chybějící tagy, špatné CSS).\n"
        "3. Pokud je to v pořádku, napiš 'DEPLOYMENT SUCCESSFUL'.\n\n"
        f"--- KÓD ---\n{code[:5000]}"
    )
    return model.generate_content(prompt).text

# --- MAIN LOOP ---
def main():
    print("=== OMEGA GENESIS: AUTONOMOUS LOOP ===")
    
    # 1. Získání zadání
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("Zadej téma projektu: ")

    # 2. Spuštění Rady (Council)
    plan = get_google_plan(topic)
    content = get_hf_content(plan)
    raw_code = get_openai_code(plan, content)

    # 3. Extrakce a Čištění kódu
    code_pattern = r'```(?:html)?\n(.*?)```'
    matches = re.findall(code_pattern, raw_code, re.DOTALL)
    final_html = matches[0] if matches else raw_code

    # 4. Auto-Injection (Nasazení na server)
    target_file = os.path.join(WEB_DIR, "genesis_page.html")
    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(final_html)
    
    print(f"\n🚀 NASAZENO: {target_file}")
    print(f"🌍 URL: http://localhost:5000/genesis_page.html")

    # 5. Zpětná vazba (Analýza)
    analysis = analyze_result(final_html)
    
    print("\n--- VÝSLEDEK ANALÝZY ---")
    print(analysis)
    print("------------------------")

    # Uložení logu
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M')}] TEMA: {topic}\nANALYSIS: {analysis}\n")

if __name__ == "__main__":
    main()
