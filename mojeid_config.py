import os
from dotenv import load_dotenv

# Načtení proměnných z .env souboru (pokud existuje)
load_dotenv()

MOJEID_CONFIG = {
    "CLIENT_ID": os.getenv("MOJEID_CLIENT_ID"),
    "CLIENT_SECRET": os.getenv("MOJEID_CLIENT_SECRET"),
    "REDIRECT_URI": os.getenv("MOJEID_REDIRECT_URI"),
    
    # Tyto URL jsou veřejné, mohou zůstat v kódu (nebo se také dají do .env)
    "AUTH_URI": "https://mojeid.regtest.nic.cz/oidc/authorization/",
    "TOKEN_URI": "https://mojeid.regtest.nic.cz/oidc/token/",
    "USERINFO_URI": "https://mojeid.regtest.nic.cz/oidc/userinfo/",
    "SCOPES": "openid profile email phone address birthdate"
}

if not MOJEID_CONFIG["CLIENT_ID"]:
    raise ValueError("CRITICAL: Chybí konfigurace v .env souboru!")
