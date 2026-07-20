import crypto


def validate_block(block):
    return block.finalized and block.meets_target()


def validate_link(parent, block):
    return (
        block.prev_hash == bytes.fromhex(parent.header_hash())
        and block.index == parent.index + 1
    )


def validate_genesis(block):
    return block.prev_hash == b"\x00" * 32 and block.index == 0


def validate_chain(chain):
    if not chain:
        return False

    genesis = chain[0]

    if not (validate_block(genesis) and validate_genesis(genesis)):
        return False

    for i in range(1, len(chain)):
        if not validate_block(chain[i]):
            return False
        if not validate_link(chain[i - 1], chain[i]):
            return False

    return True


def validate_tx_pubkey_equals_tx_sender(tx) -> bool:
    identifier = crypto.derive_address(tx.pubkey)
    return identifier == tx.sender


def validate_signature(tx) -> bool:
    serialized_tx = tx.serialize()
    verified = crypto.verify(serialized_tx, tx.signature, tx.pubkey)
    return verified


def validate_transaction(tx) -> bool:
    return validate_tx_pubkey_equals_tx_sender(tx) and validate_signature(tx)


if __name__ == "__main__":
    from transaction import Transaction

    sender_kp = crypto.generate_keypair()
    sender_address = crypto.derive_address(sender_kp.public_key)

    recipient_kp = crypto.generate_keypair()
    recipient_address = crypto.derive_address(recipient_kp.public_key)

    amount = 100
    nonce = 0

    unsigned_tx = Transaction(
        sender_address,
        recipient_address,
        amount,
        nonce,
        sender_kp.public_key,
    )

assert unsigned_tx.signature is None

verified = crypto.verify(
    unsigned_tx.serialize(),
    unsigned_tx.signature,  # type: ignore
    unsigned_tx.pubkey,
)

assert verified is False
