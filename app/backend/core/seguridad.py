import hashlib
import hmac
import secrets

# scrypt viene con Python. Es lento a propósito, para que adivinar contraseñas cueste mucho.
_N, _R, _P = 2**14, 8, 5


def _scrypt(password: str, sal: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=sal, n=_N, r=_R, p=_P)


def crear_hash(password: str) -> str:
    # La sal es distinta en cada usuario: dos contraseñas iguales dan hashes distintos.
    sal = secrets.token_bytes(16)
    return f"scrypt${sal.hex()}${_scrypt(password, sal).hex()}"


def verificar_password(password: str, password_hash: str) -> bool:
    _, sal, esperado = password_hash.split("$")
    return hmac.compare_digest(_scrypt(password, bytes.fromhex(sal)).hex(), esperado)


def crear_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    # El token ya es largo y aleatorio, así que basta un hash rápido.
    return hashlib.sha256(token.encode()).hexdigest()
