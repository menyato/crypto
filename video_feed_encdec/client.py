import requests
import cv2
import os
import zlib
import numpy as np
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import base64

SERVER_URL = "http://127.0.0.1:5001"
CLIENT_ID = "client1"

# --- Get server public key ---
resp = requests.get(f"{SERVER_URL}/get_public_key")
server_public_pem = resp.json()["public_key"].encode()
from cryptography.hazmat.primitives.serialization import load_pem_public_key
server_public_key = load_pem_public_key(server_public_pem)

# --- Generate AES key ---
aes_key = os.urandom(32)

# --- Encrypt AES key with RSA ---
encrypted_aes_key = server_public_key.encrypt(
    aes_key,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

# --- Send AES key to server ---
requests.post(f"{SERVER_URL}/send_aes_key", json={
    "client_id": CLIENT_ID,
    "encrypted_aes_key": base64.b64encode(encrypted_aes_key).decode()
})

# --- Capture webcam and send frames ---
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Flatten frame
        frame_bytes = frame.tobytes()

        # Compress
        compressed_frame = zlib.compress(frame_bytes)

        # AES-CTR encrypt
        nonce = os.urandom(16)
        cipher = Cipher(algorithms.AES(aes_key), modes.CTR(nonce))
        encryptor = cipher.encryptor()
        encrypted_frame = encryptor.update(compressed_frame) + encryptor.finalize()

        # Send frame
        requests.post(f"{SERVER_URL}/send_frame", json={
            "client_id": CLIENT_ID,
            "nonce": base64.b64encode(nonce).decode(),
            "encrypted_frame": base64.b64encode(encrypted_frame).decode()
        })

        cv2.imshow("Client Webcam", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
