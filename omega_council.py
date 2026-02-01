import os
import requests
import re
import google.generativeai as genai
from openai import OpenAI
from omega_config import config

# --- KONFIGURACE ---
DATA_DIR = os.path.expanduser(f"~/{config['paths']['data_dir']}")
OUTPUT_FILE = os.path.join(DATA_DIR, "genai_code.txt") # Ukládáme sem, aby to Injektor viděl jako "Google Code"

# --- KLIENTI ---
def get_google_plan(topic):
    print(f"\n🧠 [1/3] GOOGLE GEMINI: Navrhuji architekturu pro '{topic}'...")
    key = config['ai']['google_key']
    genai.configure(api_key=key)
    model = genai.GenerativeModel(config['ai']['google_model'])
    
    prompt = (
        f"Jsi Senior Web Architect. Uživatel chce Landing Page na téma: '{topic}'. "
        "Vytvoř detailní strukturu stránky (Hero sekce, Features, Testimonials, Footer). "
        "Navrhni barevnou paletu (CSS proměnné) a moderní styl (např. Glassmorphism nebo Cyberpunk). "
        "NEPIŠ KÓD, jen strukturu a designový plán."
    )
    return model.generate_content(prompt).text

def get_hf_content(plan):
    print(f"\n🗣️ [2/3] HUGGING FACE: Píšu marketingové texty...")
    key = config['ai']['hf_key']
    api_url = f"https://api-inference.huggingface.co/models/{config['ai']['hf_model']}"
    headers = {"Authorization": f"Bearer {key}"}
    
    # Zkrátíme plán pro HF, aby se vešel do kontextu
    short_plan = plan[:500] 
    prompt = (
        f"[INST] Jsi profesionální Copywriter. Zde je plán webu: {short_plan}. "
        "Napiš 3 úderné nadpisy (H1, H2) a krátký popis pro Hero sekci. "
        "Texty musí být prodejní a atraktivní. [/INST]"
    )
    
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": 500, "return_full_text": False}}
    try:
        response = requests.post(api_url, headers=headers, json=payload)
        return response.json()[0]['generated_text']
    except:
        return "Obsah se nepodařilo vygenerovat, použij Lorem Ipsum."

def get_openai_code(plan, content):
    print(f"\n👨‍💻 [3/3] OPENAI GPT: Programuji finální kód...")
    key = config['ai']['openai_key']
    client = OpenAI(api_key=key)
    
    prompt = (
        "Jsi Senior Frontend Developer. Tvým úkolem je napsat kompletní, funkční 'Single File' HTML stránku.\n"
        "1. Musí obsahovat CSS (v <style>) a JS (v <script>).\n"
        "2. Použij tento architektonický plán od architekta:\n"
        f"--- PLAN ---\n{plan}\n"
        "3. Použij tyto texty od copywritera:\n"
        f"--- TEXTY ---\n{content}\n"
        "4. Kód musí být moderní, responzivní a profesionální. Žádné placeholder texty, použij dodané.\n"
        "5. Výstup musí být POUZE kód v bloku ```html."
    )
    
    response = client.chat.completions.create(
        model=config['ai']['openai_model'],
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def save_result(text):
    # Extrakce kódu pomocí Regexu (stejně jako v Bridge)
    code_pattern = r'```(?:html)?\n(.*?)```'
    code_blocks = re.findall(code_pattern, text, re.DOTALL)
    
    final_content = ""
    if code_blocks:
        for code in code_blocks:
            final_content += code + "\n"
    else:
        final_content = text # Pokud AI zapomene backticks, uložíme vše
        
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(final_content)
    
    print(f"\n✅ HOTOVO. Kód uložen do: {OUTPUT_FILE}")
    print("➡️  Nyní spusť 'python omega_injector.py' a vyber možnost 1.")

def main():
    print("=== OMEGA COUNCIL: AUTONOMNÍ VÝVOJ ===")
    topic = input("Zadej téma Landing Page (např. 'Prodej luxusních hodinek'): ")
    
    if not topic: return

    # 1. Krok: Google vymyslí plán
    plan = get_google_plan(topic)
    
    # 2. Krok: HF napíše texty
    content = get_hf_content(plan)
    
    # 3. Krok: OpenAI to napíše
    full_response = get_openai_code(plan, content)
    
    # 4. Uložení pro Injektor
    save_result(full_response)

if __name__ == "__main__":
    main()
