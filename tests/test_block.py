import pytest
from blockchain.block import Block


def make_block():
    return Block(
        index=0,
        prev_hash=b"\x00" * 32,
        timestamp=123456,
        difficulty=16,
        nonce=0,
        payload_hash=b"\x11" * 32,
    )


def test_serialize_length():
    block = make_block()
    assert len(block.serialize_header()) == 96


def test_hash_discrimination():
    block = make_block()

    block.mine()
    h1 = block._hash()

    block.timestamp = 122456

    h2 = block._hash()

    assert h1 != h2


def test_width_rejects_short_bytes():
    with pytest.raises(ValueError):
        Block(
            index=0,
            prev_hash=b"\x00" * 31,
            timestamp=123456,
            difficulty=16,
            nonce=0,
            payload_hash=b"\x11" * 32,
        )


def test_width_rejects_non_bytes():
    with pytest.raises(TypeError):
        Block(
            index=0,
            prev_hash="0" * 31,
            timestamp=123456,
            difficulty=16,
            nonce=0,
            payload_hash=b"\x11" * 32,
        )


def test_meets_target_true():
    block = make_block()

    block.difficulty = 0

    assert block.meets_target()


def test_meets_target_false():
    block = make_block()

    block.difficulty = 256

    assert not block.meets_target()


def test_mine_meets_target():
    block = make_block()

    block.difficulty = 16
    block.mine()

    assert block.meets_target()


def test_guard_holds():
    block = make_block()

    with pytest.raises(ValueError):
        block.header_hash()


def test_guard_releases():
    block = make_block()
    block.mine()
    assert block.header_hash() is not None


def test_mine_deterministic():
    block_1 = make_block()
    block_2 = make_block()

    block_1.mine()
    block_2.mine()

    assert block_1.nonce == block_2.nonce
    assert block_1.header_hash() == block_2.header_hash()
