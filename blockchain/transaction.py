from typing import NamedTuple, Optional
from crypto import sign


class Transaction(NamedTuple):
    sender: str
    recipient: str
    amount: int
    nonce: int
    pubkey: bytes
    signature: Optional[bytes] = None

    def serialize(self):
        sender_bytes = bytes.fromhex(self.sender)
        recipient_bytes = bytes.fromhex(self.recipient)
        return (
            sender_bytes
            + recipient_bytes
            + self.amount.to_bytes(8, "big")
            + self.nonce.to_bytes(8, "big")
        )

    def sign(self, private_key):
        message = self.serialize()
        signature = sign(message, private_key)
        return self._replace(signature=signature)


if __name__ == "__main__":
    import crypto

    sender_kp = crypto.generate_keypair()
    sender_address = crypto.derive_address(sender_kp.public_key)

    recipient_kp = crypto.generate_keypair()
    recipient_address = crypto.derive_address(recipient_kp.public_key)

    amount = 100
    nonce = 0

    tx = Transaction(
        sender_address, recipient_address, amount, nonce, sender_kp.public_key
    )

    serialized_tx = tx.serialize()
    new_serialized_tx = tx.serialize()

    assert serialized_tx == new_serialized_tx

    signed_tx = tx.sign(sender_kp.private_key)

    assert isinstance(signed_tx.signature, bytes)
    assert tx.signature is None

    assert signed_tx.sender == tx.sender
    assert signed_tx.recipient == tx.recipient
    assert signed_tx.amount == tx.amount
    assert signed_tx.nonce == tx.nonce
    assert signed_tx.pubkey == tx.pubkey

    serialized_signed_tx = signed_tx.serialize()
    assert signed_tx.signature is not None

    verified = crypto.verify(
        signed_tx.serialize(),
        signed_tx.signature,
        signed_tx.pubkey,
    )
    assert verified

    tampered_tx = signed_tx._replace(amount=tx.amount + 1)

    assert tampered_tx.signature is not None

    tampered_verified = crypto.verify(
        tampered_tx.serialize(),
        tampered_tx.signature,
        tampered_tx.pubkey,
    )

    assert not tampered_verified
