"""AES-256-GCM encryption for secrets at rest."""
import os
import base64
import hashlib
from typing import Union
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class EncryptionService:
    """Handles encryption and decryption of secret values using AES-256-GCM."""

    def __init__(self, key: Union[str, bytes]):
        if isinstance(key, str):
            self._key = hashlib.sha256(key.encode()).digest()
        else:
            self._key = hashlib.sha256(key).digest()
        self._aesgcm = AESGCM(self._key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext string, return base64-encoded ciphertext."""
        nonce = os.urandom(12)
        ciphertext = self._aesgcm.encrypt(
            nonce,
            plaintext.encode("utf-8"),
            None
        )
        # Prepend nonce to ciphertext for storage
        combined = nonce + ciphertext
        return base64.b64encode(combined).decode("utf-8")

    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt base64-encoded ciphertext, return plaintext."""
        combined = base64.b64decode(encrypted_data.encode("utf-8"))
        nonce = combined[:12]
        ciphertext = combined[12:]
        plaintext = self._aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")

    @staticmethod
    def generate_key() -> str:
        """Generate a new 32-byte encryption key."""
        return base64.b64encode(os.urandom(32)).decode("utf-8")

    @staticmethod
    def hash_value(value: str) -> str:
        """SHA-256 hash for non-reversible operations (e.g. API key prefix)."""
        return hashlib.sha256(value.encode()).hexdigest()
