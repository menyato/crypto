from flask import Flask, request, jsonify
import threading
import cv2
import numpy as np
import zlib
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import base64
import time

app = Flask(__name__)

# --- In-memory RSA keys ---
private_key = rsa.generate_private_key(public_exponent=65537, key_size=4096)
public_key = private_key.public_key()

# Store AES keys per client
aes_key_store = {}

# Global variable to store latest frame
latest_frame = None
frame_lock = threading.Lock()

# --- Public key endpoint ---
@app.route("/get_public_key", methods=["GET"])
def get_public_key():
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return jsonify({"public_key": pem.decode()}), 200

# --- AES key endpoint ---
@app.route("/send_aes_key", methods=["POST"])
def send_aes_key():
    data = request.json
    encrypted_aes_key = base64.b64decode(data["encrypted_aes_key"])
    client_id = data.get("client_id", "default")

    # Decrypt AES key
    aes_key = private_key.decrypt(
        encrypted_aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    aes_key_store[client_id] = aes_key
    return jsonify({"status": "AES key stored"}), 200

# --- Frame endpoint ---
@app.route("/send_frame", methods=["POST"])
def send_frame():
    global latest_frame
    data = request.json
    client_id = data.get("client_id", "default")
    nonce = base64.b64decode(data["nonce"])
    encrypted_frame = base64.b64decode(data["encrypted_frame"])

    aes_key = aes_key_store.get(client_id)
    if not aes_key:
        return jsonify({"error": "AES key not found"}), 400

    # AES-CTR decrypt
    cipher = Cipher(algorithms.AES(aes_key), modes.CTR(nonce))
    decryptor = cipher.decryptor()
    decrypted_compressed = decryptor.update(encrypted_frame) + decryptor.finalize()

    # Decompress
    frame_bytes = zlib.decompress(decrypted_compressed)
    frame_array = np.frombuffer(frame_bytes, dtype=np.uint8).reshape((480, 640, 3))

    # Update the latest frame (thread-safe)
    with frame_lock:
        latest_frame = frame_array

    return jsonify({"status": "Frame received"}), 200

# --- Thread to display live frames ---
def display_frames():
    global latest_frame
    while True:
        with frame_lock:
            frame_to_show = latest_frame.copy() if latest_frame is not None else None
        if frame_to_show is not None:
            cv2.imshow("Server Live Feed", frame_to_show)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        time.sleep(0.01)  # small sleep to reduce CPU usage
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Start display thread
    threading.Thread(target=display_frames, daemon=True).start()
    app.run(host="0.0.0.0", port=5001)
