import hashlib
from typing import NamedTuple
from ecdsa import SigningKey, SECP256k1, VerifyingKey

# keys are compressed bytes throughout; addresses are hex strings; serialization to hex happens at the M3 transaction boundary, not inside crypto


class KeyPair(NamedTuple):
    private_key: bytes
    public_key: bytes


def generate_keypair() -> KeyPair:

    signing_key = SigningKey.generate(curve=SECP256k1)
    verifiying_key = signing_key.verifying_key

    private_key_bytes = signing_key.to_string()
    compressed_public = verifiying_key.to_string("compressed")  # type: ignore

    return KeyPair(private_key_bytes, compressed_public)


def derive_address(public_key: bytes) -> str:
    identifier = hashlib.sha256(public_key).digest()[:20].hex()
    return identifier


def derive_public_key_from_private_key(private_key: bytes) -> bytes:

    signing_key = SigningKey.from_string(private_key, curve=SECP256k1)

    verifying_key = signing_key.verifying_key

    compressed = verifying_key.to_string("compressed")  # type: ignore

    return compressed


def sign(message: bytes, private_key: bytes) -> bytes:

    signing_key = SigningKey.from_string(private_key, curve=SECP256k1)

    signature = signing_key.sign_deterministic(message, hashfunc=hashlib.sha256)

    return signature


def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:

    try:
        verifying_key = VerifyingKey.from_string(public_key, curve=SECP256k1)
        verifying_key.verify(signature, message, hashfunc=hashlib.sha256)
        return True

    except Exception:
        return False
