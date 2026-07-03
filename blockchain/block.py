import hashlib


class Block:

    def __init__(
        self, index, prev_hash, timestamp, difficulty, nonce, payload_hash
    ) -> None:
        self.index = index
        self.prev_hash = prev_hash
        self.timestamp = timestamp
        self.difficulty = difficulty
        self.nonce = nonce
        self.payload_hash = payload_hash

        if not isinstance(self.prev_hash, bytes) or not isinstance(
            self.payload_hash, bytes
        ):
            raise TypeError("prev_hash and payload_hash must be bytes objects")

        if len(self.prev_hash) != 32 or len(self.payload_hash) != 32:
            raise ValueError(
                f"Hashes must be 32 bytes. prev_hash: {len(self.prev_hash)}, payload_hash: {len(self.payload_hash)}"
            )

        self.finalized = False

    def serialize_header(self) -> bytes:
        return (
            self.index.to_bytes(8, "big")
            + self.prev_hash
            + self.timestamp.to_bytes(8, "big")
            + self.difficulty.to_bytes(8, "big")
            + self.nonce.to_bytes(8, "big")
            + self.payload_hash
        )

    def _hash(self) -> str:
        return hashlib.sha256(self.serialize_header()).hexdigest()

    def header_hash(self) -> str:
        if not self.finalized:
            raise ValueError("Block not finalized")
        return self._hash()

    def meets_target(self):
        target = 2 ** (256 - self.difficulty)

        hash_int = int(self._hash(), 16)
        if hash_int < target:
            return True

        else:
            return False

    def mine(self):
        if self.finalized:
            return

        self.nonce = 0

        while True:
            if self.meets_target():
                self.finalized = True
                return

            self.nonce += 1


if __name__ == "__main__":
    prev_hash = b"\x00" * 32
    payload_hash = b"\x11" * 32

    block = Block(
        index=1,
        prev_hash=prev_hash,
        timestamp=123456,
        difficulty=16,
        nonce=0,
        payload_hash=payload_hash,
    )

    # mined = block.mine()
    # print(block.meets_target())
    # print(block.header_hash())
    block.timestamp = 999
