import os
import subprocess
import json
from flask import Flask, jsonify

app = Flask(__name__)

# Генерируй WireGuard конфиг для клиента
def generate_keypair():
    """Генерирует WireGuard keypair"""
    privkey = subprocess.check_output(['wg', 'genkey']).decode().strip()
    pubkey = subprocess.check_output(
        f'echo {privkey} | wg pubkey', 
        shell=True
    ).decode().strip()
    return privkey, pubkey

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "WireGuard VPN running"}), 200

@app.route('/generate-key', methods=['GET'])
def generate_key():
    try:
        privkey, pubkey = generate_keypair()
        return jsonify({
            "private_key": privkey,
            "public_key": pubkey
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
