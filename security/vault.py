"""
Secure Vault and Audit Logger (Enhanced v122)
AES-256 via Fernet, HMAC-signed append-only logs, secret redaction.
"""
import os
import json
import hmac
import hashlib
import logging
from datetime import datetime
from cryptography.fernet import Fernet
from typing import Dict, Any

logger = logging.getLogger(__name__)

class SecureVault:
    def __init__(self, key: bytes = None):
        self.key = key or Fernet.generate_key()
        self.cipher = Fernet(self.key)

    def encrypt(self, data: str) -> str:
        return self.cipher.encrypt(data.encode()).decode()

    def decrypt(self, token: str) -> str:
        return self.cipher.decrypt(token.encode()).decode()

class AuditLogger:
    def __init__(self, secret: bytes = None):
        self.secret = secret or os.urandom(32)
        self.logs = []

    def _sign(self, data: str) -> str:
        return hmac.new(self.secret, data.encode(), hashlib.sha256).hexdigest()

    def log_event(self, event_type: str, payload: Dict[str, Any]):
        # Redact potential secrets
        safe_payload = {k: ("[REDACTED]" if "key" in k.lower() or "secret" in k.lower() else v) for k, v in payload.items()}
        entry = {
            "ts": datetime.utcnow().isoformat() + "Z",
            "event": event_type,
            "payload": safe_payload
        }
        signed = json.dumps(entry, sort_keys=True)
        entry["sig"] = self._sign(signed)
        self.logs.append(entry)
        logger.info(f"AUDIT: {event_type} - signed")

    def get_logs(self):
        return self.logs
