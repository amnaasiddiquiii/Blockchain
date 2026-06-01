import hashlib
import time


class Block:
    """
    A single block in the blockchain.
    Each block stores transaction data and is linked to the previous block via prev_hash.
    """

    def __init__(self, index, data, prev_hash):
        self.index     = index           # Position of this block in the chain
        self.timestamp = time.time()     # Time when block was created
        self.data      = data            # Transaction payload: {sender, receiver, amount}
        self.prev_hash = prev_hash       # Hash of the previous block (the "chain link")
        self.nonce     = 0               # Will be incremented during mining
        self.hash      = ""              # Will be set after mining

    def calculate_hash(self):
        """
        Combines all block fields into one string and runs it through SHA-256.
        Formula: SHA256(index + timestamp + data + prev_hash + nonce)
        """
        content = (
            str(self.index)
            + str(self.timestamp)
            + str(self.data)
            + str(self.prev_hash)
            + str(self.nonce)
        )
        return hashlib.sha256(content.encode()).hexdigest()

    def mine(self, difficulty):
        """
        Proof of Work mining loop.
        Keeps incrementing the nonce until the hash starts with enough leading zeros.
        e.g. difficulty=4 means hash must start with "0000"
        """
        target = "0" * difficulty  # e.g. "0000"

        print(f"  Mining block {self.index}...", end=" ", flush=True)

        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

        print(f"MINED! nonce={self.nonce} | hash={self.hash[:20]}...")

    def __repr__(self):
        return (
            f"\n--- Block #{self.index} ---\n"
            f"  Data      : {self.data}\n"
            f"  Nonce     : {self.nonce}\n"
            f"  Prev Hash : {self.prev_hash[:20]}...\n"
            f"  Hash      : {self.hash[:20]}...\n"
        )
