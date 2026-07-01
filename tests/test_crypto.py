from blockchain.crypto import (
    generate_keypair,
    derive_address,
    derive_public_key_from_private_key,
    sign,
    verify,
)

PRIVATE_KEY = bytes.fromhex(
    "13eef0ef6a9044da85b12199371b1f2ffebbd2b702d1879e6b68c8d166b7430a"
)

EXPECTED_ADDRESS = "a5f10ac5dd36954405120b485693b27279f16032"

MESSAGE = b"hello blockchain"


def test_address_deterministic():

    public_key = derive_public_key_from_private_key(PRIVATE_KEY)

    address = derive_address(public_key)

    assert address == EXPECTED_ADDRESS


def test_keypair_consistency():

    kp = generate_keypair()

    derived = derive_public_key_from_private_key(kp.private_key)

    assert derived == kp.public_key


def test_sign_verify_roundtrip():

    kp = generate_keypair()

    signature = sign(MESSAGE, kp.private_key)

    assert verify(MESSAGE, signature, kp.public_key) is True


def test_verify_rejects_tampered_message():

    kp = generate_keypair()

    signature = sign(MESSAGE, kp.private_key)

    assert verify(b"modified", signature, kp.public_key) is False


def test_verify_rejects_wrong_key():

    kp1 = generate_keypair()
    kp2 = generate_keypair()

    signature = sign(MESSAGE, kp1.private_key)

    assert verify(MESSAGE, signature, kp2.public_key) is False


def test_verify_rejects_garbage():

    kp = generate_keypair()

    assert verify(MESSAGE, b"abc", kp.public_key) is False
