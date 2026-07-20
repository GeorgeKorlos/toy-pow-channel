from blockchain.block import Block
from blockchain.validate import (
    validate_block,
    validate_link,
    validate_genesis,
    validate_chain,
)


def make_block():
    return Block(
        index=0,
        prev_hash=b"\x00" * 32,
        timestamp=123456,
        difficulty=16,
        nonce=0,
        payload_hash=b"\x11" * 32,
    )


def test_validate_block_accepts():
    block = make_block()
    block.mine()
    assert validate_block(block)


def test_validate_block_rejects_unmined():
    block = make_block()
    assert not validate_block(block)


def test_validate_block_rejects_tampered():
    block = make_block()
    block.mine()
    block.timestamp = 122456
    assert not validate_block(block)


def test_validate_link_accepts():
    parent = make_block()
    parent.mine()
    block = make_block()
    block.prev_hash = bytes.fromhex(parent.header_hash())
    block.index = 1
    assert validate_link(parent, block)


def test_validate_link_rejects_wrong_parent():
    parent = make_block()
    parent.mine()

    block = make_block()
    block.index = 1
    assert not validate_link(parent, block)


def test_validate_link_rejects_bad_index():
    parent = make_block()
    parent.mine()

    block = make_block()
    block.prev_hash = bytes.fromhex(parent.header_hash())
    block.index = 2
    assert not validate_link(parent, block)


def test_validate_genesis_accepts():
    parent = make_block()
    parent.mine()
    assert validate_genesis(parent)


def test_validate_genesis_rejects_bad_index():
    parent = make_block()
    parent.index = 1
    assert not validate_genesis(parent)


def test_validate_genesis_rejects_non_sentinel():
    parent = make_block()
    parent.mine()

    block = make_block()
    block.index = 1
    assert not validate_genesis(block)


def test_validate_chain_accepts():

    chain = []

    parent = make_block()
    parent.mine()

    block = make_block()
    block.index = 1
    block.prev_hash = bytes.fromhex(parent.header_hash())
    block.mine()

    block_n = make_block()
    block_n.index = 2
    block_n.prev_hash = bytes.fromhex(block.header_hash())
    block_n.mine()

    chain.extend([parent, block, block_n])

    assert validate_chain(chain)


def test_validate_chain_rejects_empty():
    chain = []
    assert not validate_chain(chain)


def test_validate_chain_rejects_bad_genesis():
    chain = []

    parent = make_block()
    parent.index = 1
    parent.mine()

    block = make_block()
    block.index = 2
    block.prev_hash = bytes.fromhex(parent.header_hash())
    block.mine()

    chain.extend([parent, block])

    assert not validate_chain(chain)


def test_validate_chain_rejects_bad_link():

    chain = []

    parent = make_block()
    parent.mine()

    child = make_block()
    child.index = 1
    child.prev_hash = b"\x00" * 32
    child.mine()

    chain.extend([parent, child])

    assert not validate_chain(chain)


def test_validate_chain_rejects_bad_index():

    chain = []

    parent = make_block()
    parent.mine()

    child = make_block()
    child.index = 99
    child.prev_hash = bytes.fromhex(parent.header_hash())
    child.mine()

    chain.extend([parent, child])

    assert not validate_chain(chain)
