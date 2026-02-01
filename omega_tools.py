import requests
import json
import os
import subprocess
from bs4 import BeautifulSoup
from datetime import datetime

# --- WEB TOOLS (Light Mode) ---
def search_web(query):
    print(f"\033[1;33m[WEB] Hledám: {query}...\033[0m")
    url = "https://html.duckduckgo.com/html/"
    headers = {"User-Agent": "Mozilla/5.0 (Android 10; Mobile; rv:90.0) Gecko/90.0"}
    try:
        res = requests.post(url, data={'q': query}, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        results = []
        for result in soup.find_all('div', class_='result', limit=3):
            title_tag = result.find('a', class_='result__a')
            if title_tag:
                results.append(f"TITLE: {title_tag.get_text(strip=True)}\nURL: {title_tag['href']}")
        return "\n\n".join(results) if results else "Nic nenalezeno."
    except Exception as e: return f"CHYBA: {e}"

# --- IDENTITY TOOLS (FULL PROFILE) ---
IDENTITY_FILE = "omega_identity.json"

def get_identity():
    """Přečte kompletní identitu (včetně adresy a věku)."""
    if os.path.exists(IDENTITY_FILE):
        with open(IDENTITY_FILE, 'r') as f:
            data = json.load(f)
            
            # Základ
            name = data.get('name', 'Neznámé')
            email = data.get('email', 'Neznámý')
            phone = data.get('phone_number', 'Neuveden')
            
            # Věk / Narození
            birthdate = data.get('birthdate', 'Neznámé')
            age_info = ""
            if birthdate != 'Neznámé':
                try:
                    b_year = int(birthdate.split('-')[0])
                    current_year = datetime.now().year
                    age = current_year - b_year
                    age_info = f"(Věk cca: {age} let)"
                except: pass

            # Adresa
            addr_obj = data.get('address', {})
            address = "Neuvedena"
            if addr_obj:
                address = addr_obj.get('formatted', 
                          f"{addr_obj.get('street_address', '')}, {addr_obj.get('locality', '')}")

            # Status
            verified = data.get('email_verified', False)
            
            return (
                f"🆔 IDENTITA UŽIVATELE:\n"
                f"   Jméno: {name}\n"
                f"   Email: {email} {'✅' if verified else '⚠️'}\n"
                f"   Telefon: {phone}\n"
                f"   Narození: {birthdate} {age_info}\n"
                f"   Adresa: {address}"
            )
    else:
        return "IDENTITY_MISSING"

def start_auth_process():
    subprocess.Popen(["python3", "mojeid_login.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return "SERVER_STARTED: http://localhost:8080"
