from __future__ import annotations
import base64
import hashlib
import json
import os
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
RSA_BITS = 3072
AES_KEY_LEN = 32
NONCE_LEN = 12
AAD = b'nono-screenshot-v1'
_OAEP = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)

def _b64e(data: bytes) -> str:
    return base64.b64encode(data).decode('ascii')

def _b64d(text: str) -> bytes:
    return base64.b64decode(text.encode('ascii'))

def generate_keypair(private_path: str | os.PathLike, public_path: str | os.PathLike, *, overwrite: bool=False) -> None:
    private_path = Path(private_path)
    public_path = Path(public_path)
    if not overwrite and (private_path.exists() or public_path.exists()):
        raise FileExistsError(f'refusing to overwrite {private_path} / {public_path}')
    key = rsa.generate_private_key(public_exponent=65537, key_size=RSA_BITS)
    private_pem = key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption())
    public_pem = key.public_key().public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)
    private_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    private_path.write_bytes(private_pem)
    _chmod_600(private_path)
    public_path.write_bytes(public_pem)

def _chmod_600(path: Path) -> None:
    try:
        os.chmod(path, 384)
    except (OSError, NotImplementedError):
        pass

def load_public_key_pem(pem: bytes | str):
    if isinstance(pem, str):
        pem = pem.encode('utf-8')
    return serialization.load_pem_public_key(pem)

def load_private_key_pem(pem: bytes | str):
    if isinstance(pem, str):
        pem = pem.encode('utf-8')
    return serialization.load_pem_private_key(pem, password=None)

def key_fingerprint(public_key) -> str:
    der = public_key.public_bytes(encoding=serialization.Encoding.DER, format=serialization.PublicFormat.SubjectPublicKeyInfo)
    return hashlib.sha256(der).hexdigest()[:16]

def encrypt_screenshot(png: bytes, public_key) -> bytes:
    aes_key = AESGCM.generate_key(bit_length=AES_KEY_LEN * 8)
    nonce = os.urandom(NONCE_LEN)
    ciphertext = AESGCM(aes_key).encrypt(nonce, png, AAD)
    wrapped_key = public_key.encrypt(aes_key, _OAEP)
    blob = {'v': 1, 'alg': 'AES-256-GCM+RSA-OAEP-SHA256', 'wrapped_key': _b64e(wrapped_key), 'nonce': _b64e(nonce), 'ciphertext': _b64e(ciphertext)}
    return json.dumps(blob, separators=(',', ':')).encode('utf-8')

def decrypt_screenshot(blob: bytes | str, private_key) -> bytes:
    if isinstance(blob, str):
        blob = blob.encode('utf-8')
    data = json.loads(blob.decode('utf-8'))
    if data.get('v') != 1 or data.get('alg') != 'AES-256-GCM+RSA-OAEP-SHA256':
        raise ValueError('unsupported screenshot blob')
    wrapped_key = _b64d(data['wrapped_key'])
    nonce = _b64d(data['nonce'])
    ciphertext = _b64d(data['ciphertext'])
    aes_key = private_key.decrypt(wrapped_key, _OAEP)
    return AESGCM(aes_key).decrypt(nonce, ciphertext, AAD)
