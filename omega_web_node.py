import os
import requests
from flask import Flask, render_template, request, jsonify
from omega_config import config
import google.generativeai as genai
from openai import OpenAI

app = Flask(__name__)

# --- AI LOGIC ---
def get_google_response(prompt):
    key = config['ai']['google_key']
    if not key: return "❌ Google Key Missing"
    try:
        genai.configure(api_key=key)
        model = genai.GenerativeModel(config['ai']['google_model'])
        return model.generate_content(prompt).text
    except Exception as e: return f"Error: {e}"

def get_openai_response(prompt):
    key = config['ai']['openai_key']
    if not key: return "❌ OpenAI Key Missing"
    try:
        client = OpenAI(api_key=key)
        response = client.chat.completions.create(
            model=config['ai']['openai_model'],
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e: return f"Error: {e}"

def get_hf_response(prompt):
    key = config['ai']['hf_key']
    if not key: return "❌ HF Key Missing"
    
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
            return f"HF API Error: {response.text}"
    except Exception as e: return f"Error: {e}"

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    prompt = data.get('prompt')
    target = data.get('target')
    
    response_data = {}
    
    if target in ['g', 'all']: response_data['google'] = get_google_response(prompt)
    if target in ['o', 'all']: response_data['openai'] = get_openai_response(prompt)
    if target in ['h', 'all']: response_data['hf'] = get_hf_response(prompt)
    
    return jsonify(response_data)

if __name__ == '__main__':
    print("🌐 OMEGA WEB NODE ONLINE")
    print("🔗 Jdi na: http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000)
