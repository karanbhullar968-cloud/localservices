from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

DATA_FILE = 'providers.json'

def load_providers():
    """Load all providers"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def save_providers(providers):
    """Save providers"""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(providers, f, indent=2)
        return True
    except:
        return False

@app.route('/api/providers', methods=['GET'])
def get_all_providers():
    providers = load_providers()
    return jsonify(providers)

@app.route('/api/register', methods=['POST'])
def register_provider():
    data = request.json
    
    providers = load_providers()
    provider_id = f"p{len(providers)}_{int(datetime.now().timestamp())}"
    
    provider = {
        '_id': provider_id,
        **data
    }
    
    providers.append(provider)
    save_providers(providers)
    
    return jsonify({
        'success': True,
        'id': provider_id
    })

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'providers': len(load_providers())})

if not os.path.exists(DATA_FILE):
    save_providers([])

if __name__ == '__main__':
    print("🐍 Backend running on http://localhost:5000")
    app.run(debug=True, port=5000)