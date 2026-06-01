from block import Block


class Blockchain:
    """
    The full blockchain — a linked list of Block objects.
    Handles creating the genesis block, adding new blocks,
    balance checking, and validating the chain.
    """

    def __init__(self, difficulty=4):
        self.difficulty = difficulty  # Number of leading zeros required for PoW
        self.chain      = []          # The list that holds all blocks

        # Every blockchain starts with the Genesis Block
        self._create_genesis_block()

    # ─────────────────────────────────────────────
    # INTERNAL HELPERS
    # ─────────────────────────────────────────────

    def _create_genesis_block(self):
        """
        Block 0 has no parent, so prev_hash is hardcoded to "0".
        It is mined just like any other block.
        """
        print("Creating Genesis Block...")
        genesis = Block(index=0, data="Genesis Block", prev_hash="0")
        genesis.mine(self.difficulty)
        self.chain.append(genesis)

    def _get_last_block(self):
        return self.chain[-1]

    # ─────────────────────────────────────────────
    # BALANCE CHECKING
    # ─────────────────────────────────────────────

    def get_balance(self, person):
        """
        Scans every block in the chain and calculates someone's balance.

        Logic:
          - Every time 'person' is the RECEIVER  → add the amount  (money coming IN)
          - Every time 'person' is the SENDER    → subtract amount (money going OUT)

        Returns the net balance as a float.
        """
        balance = 0.0

        for block in self.chain:
            if isinstance(block.data, dict):
                if block.data.get("receiver") == person:
                    balance += block.data.get("amount", 0)
                if block.data.get("sender") == person:
                    balance -= block.data.get("amount", 0)

        return balance

    def get_all_balances(self):
        """
        Returns a dictionary of {name: balance} for every
        person who has ever appeared in any transaction.
        """
        people = set()

        for block in self.chain:
            if isinstance(block.data, dict):
                people.add(block.data.get("sender"))
                people.add(block.data.get("receiver"))

        people.discard(None)

        return {person: self.get_balance(person) for person in sorted(people)}

    # ─────────────────────────────────────────────
    # PUBLIC METHODS
    # ─────────────────────────────────────────────

    def add_block(self, data):
        """
        Validates the sender's balance BEFORE mining.
        If the sender can't afford it → reject the transaction.
        If balance is fine → mine and add the block.

        Returns (True, "") on success.
        Returns (False, reason) on rejection.
        """
        sender = data.get("sender")
        amount = data.get("amount", 0)

        # Check sender has enough balance
        # "Network" is a special sender used for giving people starting funds
        if sender != "Network":
            balance = self.get_balance(sender)
            if balance < amount:
                reason = f"{sender} has {balance:.2f}, tried to send {amount:.2f}"
                print(f"  ✗ Transaction REJECTED — {reason}")
                return False, reason

        # Balance is fine — mine the block
        prev_hash = self._get_last_block().hash
        new_index = len(self.chain)
        new_block = Block(index=new_index, data=data, prev_hash=prev_hash)
        new_block.mine(self.difficulty)
        self.chain.append(new_block)
        return True, ""

    def validate_chain(self):
        """
        Dual-check validation — iterates through every block and runs two checks:

        Check 1 — Stored Hash Integrity:
            Re-computes the block's hash and compares it to the stored hash.
            If they differ, the block's data was tampered with.

        Check 2 — Prev Hash Linkage:
            Checks that current_block.prev_hash == previous_block.hash.
            If they differ, a block was removed, inserted, or reordered.

        Does NOT stop at first failure — checks every block and reports all issues.
        """
        print("\nValidating chain...")
        is_valid = True

        for i in range(1, len(self.chain)):
            current  = self.chain[i]
            previous = self.chain[i - 1]

            # Check 1: does the stored hash still match the block's data?
            recalculated_hash = current.calculate_hash()
            if current.hash != recalculated_hash:
                print(f"  ✗ Block {i} INVALID — hash mismatch (data was tampered!)")
                is_valid = False

            # Check 2: does this block correctly point to the previous block?
            if current.prev_hash != previous.hash:
                print(f"  ✗ Block {i} INVALID — prev_hash linkage broken!")
                is_valid = False

        if is_valid:
            print("  ✓ Chain is valid — all blocks passed dual-check.")

        return is_valid

    def print_chain(self):
        """Pretty-prints the entire blockchain."""
        print("\n========== BLOCKCHAIN ==========")
        for block in self.chain:
            print(block)
        print("=================================")
