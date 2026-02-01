import google.generativeai as genai
from omega_config import config
import sys

def main():
    key = config['ai']['google_key']
    if "YOUR_" in key: 
        print("❌ Set API Key in omega_config.py first!")
        return
        
    genai.configure(api_key=key)
    model = genai.GenerativeModel(config['ai']['google_model'])
    chat = model.start_chat(history=[])
    
    print("=== OMEGA NEXUS (Direct Chat) ===")
    print("Type 'exit' to quit.")
    
    while True:
        user = input("YOU > ")
        if user in ['exit', 'quit']: break
        try:
            response = chat.send_message(user, stream=True)
            print("OMEGA > ", end="")
            for chunk in response: print(chunk.text, end="", flush=True)
            print("\n")
        except Exception as e: print(f"Error: {e}")

if __name__ == "__main__":
    main()
