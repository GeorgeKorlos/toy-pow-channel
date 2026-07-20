import copy
from enum import Enum, auto


class Code(Enum):
    OK = auto()
    INSUFFICIENT_FUNDS = auto()
    BAD_NONCE = auto()


class Ledger:

    def __init__(self, seed_map):
        self._accounts = dict(seed_map)

    def balance(self, addr):
        if addr not in self._accounts:
            return (0, 0)
        return self._accounts[addr]

    def copy(self):
        return Ledger(copy.deepcopy(self._accounts))

    def apply(self, tx):
        sender = tx.sender
        recipient = tx.recipient
        amount = tx.amount
        nonce = tx.nonce

        balance, current_nonce = self.balance(sender)
        r_balance, r_nonce = self.balance(recipient)

        if balance < amount:
            return Code.INSUFFICIENT_FUNDS
        elif current_nonce != nonce:
            return Code.BAD_NONCE
        else:
            self._accounts[sender] = (balance - amount, current_nonce + 1)
            self._accounts[recipient] = (r_balance + amount, r_nonce)
            return Code.OK
