import json, os, datetime

MEMORY_FILE = "omega_ltm.json"

class OmegaMemory:
    def __init__(self):
        if not os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, 'w') as f: json.dump([], f)
    
    def remember(self, text, tags=[]):
        try:
            with open(MEMORY_FILE, 'r+') as f:
                try:
                    mem = json.load(f)
                except json.JSONDecodeError:
                    mem = [] # Fallback if file is corrupted
                
                entry = {
                    "timestamp": str(datetime.datetime.now()),
                    "content": text,
                    "tags": tags
                }
                mem.append(entry)
                f.seek(0)
                json.dump(mem, f, indent=4)
                f.truncate()
            return "ULOŽENO DO PAMĚTI."
        except Exception as e:
            return f"CHYBA PAMĚTI: {e}"

    def recall(self, query):
        # --- UPGRADE: KEYWORD SEARCH ---
        # Rozdělíme dotaz na slova a zahodíme ta krátká (pod 3 znaky)
        keywords = [w.lower() for w in query.split() if len(w) > 3]
        
        results = []
        try:
            with open(MEMORY_FILE, 'r') as f:
                mem = json.load(f)
            
            for entry in mem:
                content_lower = entry['content'].lower()
                # Pokud záznam obsahuje JAKÉKOLIV klíčové slovo z dotazu
                if any(k in content_lower for k in keywords):
                    results.append(entry)
                    
            if not results:
                return "V paměti nebyla nalezena žádná data odpovídající klíčovým slovům."
            return json.dumps(results[-3:], indent=2) # Vrať 3 nejnovější nálezy
        except Exception as e:
            return f"CHYBA ČTENÍ PAMĚTI: {e}"

if __name__ == "__main__":
    # Rychlý test
    brain = OmegaMemory()
    print("TEST HLEDÁNÍ 'MOJEID':")
    print(brain.recall("Co víš o MojeID?"))
