import os, sys, subprocess, re, time
import google.generativeai as genai
from omega_brain import OmegaMemory
# Importujeme i nové nástroje
from omega_tools import search_web, get_identity, start_auth_process

API_KEY_FILE = "api_key.txt"
MODEL_NAME = "gemini-2.0-flash"

# Barvy
G = "\033[1;32m"; Y = "\033[1;33m"; C = "\033[1;36m"; M = "\033[1;35m"; X = "\033[0m"

class OmegaNexus:
    def __init__(self):
        self.memory = OmegaMemory()
        with open(API_KEY_FILE, "r") as f: self.api_key = f.read().strip()
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(MODEL_NAME)
        self.chat = self.model.start_chat(history=[])
        print(f"{G}[SYSTEM] NEXUS v3.1 (IDENTITY AWARE) ONLINE{X}")

    def think(self, user_input, context=""):
        # Zjistíme aktuální stav identity
        identity_status = get_identity()
        
        system_prompt = f"""
        Jsi OMEGA (v3.1) v Termuxu.
        
        [STAV IDENTITY]: {identity_status}
        [EXTERNÍ KONTEXT]: {context}
        
        Máš k dispozici tyto speciální příkazy (generuj je přesně):
        1. SEARCH: "dotaz" (pro hledání na webu)
        2. LOGIN_MOJEID (pokud uživatel chce ověřit identitu a stav je IDENTITY_MISSING)
        3. ```bash (pro příkazy terminálu)
        
        UŽIVATEL: {user_input}
        """
        try:
            return self.chat.send_message(system_prompt).text
        except Exception as e: return f"AI_ERROR: {e}"

def main():
    nexus = OmegaNexus()
    exec = OmegaExecutor() # (Používáme Executor z minula, definice níže pro jistotu)

    print(f"{C}Čekám na příkazy...{X}")

    while True:
        try:
            user_input = input(f"\n{C}OMEGA > {X}")
            if user_input.lower() in ["exit", "quit"]: break
            
            # 1. Analýza
            response = nexus.think(user_input)
            
            # 2. Detekce akcí
            if "SEARCH:" in response:
                query = response.split("SEARCH:", 1)[1].split("\n")[0].strip().replace('"','')
                web_data = search_web(query)
                print(f"{M}[WEB] Data stažena. Analyzuji...{X}")
                print(f"{G}OMEGA:{X} {nexus.think(user_input, context=web_data)}")
                
            elif "LOGIN_MOJEID" in response:
                print(f"{Y}[AUTH] Spouštím autentizační protokol...{X}")
                link = start_auth_process()
                print(f"{G}⚠️ KLIKNI PRO PŘIHLÁŠENÍ: http://localhost:8080 {X}")
                print(f"(Po přihlášení napiš 'HOTOVO')")
                
            elif "```bash" in response:
                # Jednoduchý extraktor kódu
                code = response.split("```bash")[1].split("```")[0].strip()
                os.system(code)
                print(f"{G}✔ Provedeno.{X}")
                
            else:
                print(f"{G}OMEGA:{X} {response}")

        except KeyboardInterrupt: break
        except Exception as e: print(f"ERROR: {e}")

# Executor class (zjednodušená pro tento soubor)
class OmegaExecutor: pass 

if __name__ == "__main__":
    main()
