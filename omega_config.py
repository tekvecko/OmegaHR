import os
from dotenv import load_dotenv

# Načtení proměnných z .env
load_dotenv(os.path.expanduser("~/OmegaCore/.env"))

config = {
    "ai": {
        "google_key": os.getenv("GOOGLE_API_KEY"),
        "openai_key": os.getenv("OPENAI_API_KEY"),
        "hf_key": os.getenv("HUGGINGFACE_API_KEY"),  # Tento řádek ti chyběl
        
        # Modely
        "google_model": "gemini-2.0-flash",
        "openai_model": "gpt-4o-mini",
        "hf_model": "mistralai/Mistral-7B-Instruct-v0.3"
    },
    "paths": {
        "root": "OmegaCore",
        "data_dir": "OmegaCore/BRIDGE_DATA",
        "logs": "OmegaCore/logs",
        "shadow_realm": "OmegaCore/SHADOW_REALM"
    },
    "system": {
        "version": "3.3.0 (Tri-Core Fixed)",
        "language": "cz"
    }
}
