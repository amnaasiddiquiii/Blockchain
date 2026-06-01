# Mini Blockchain — DecodeLabs Project 1

A fully functional Mini Blockchain built from scratch in Python — no blockchain libraries used. Implements SHA-256 cryptographic hashing, Proof of Work mining, balance validation, dual-check chain integrity, and a complete Tkinter GUI.

---

## Project Structure

```
mini_blockchain/
│
├── block.py         ← Block class — data structure, SHA-256 hashing, PoW mining
├── blockchain.py    ← Blockchain class — chain management, balance checking, validation
├── gui.py           ← Tkinter GUI — mine blocks, tamper, validate, view balances live
├── main.py          ← Terminal demo — runs full pipeline + tampering simulation
└── README.md
```

---

## How to Run

### Terminal demo
```bash
python main.py
```

### GUI (recommended)
```bash
python gui.py
```

No external libraries needed — only Python built-ins (`hashlib`, `time`, `tkinter`).

---

## How It Works

### Block (`block.py`)

Each block is an object with 6 attributes:

| Attribute   | Description |
|-------------|-------------|
| `index`     | Position in the chain (block height) |
| `timestamp` | Unix time when the block was created |
| `data`      | Transaction payload `{sender, receiver, amount}` |
| `prev_hash` | Hash of the previous block — the cryptographic chain link |
| `nonce`     | Counter incremented during Proof of Work mining |
| `hash`      | Final valid hash produced after mining |

Hash formula:
```
hash = SHA256(index + timestamp + data + prev_hash + nonce)
```

---

### Proof of Work — Mining (`block.mine()`)

The mining loop brute-forces a valid hash by incrementing the nonce:

```python
target = "0" * difficulty      # e.g. "0000" for difficulty=4

while not self.hash.startswith(target):
    self.nonce += 1
    self.hash = self.calculate_hash()
```

- **Difficulty 4** → hash must start with `0000` → ~65,000 attempts on average
- Every extra zero makes it **16× harder**
- SHA-256's avalanche effect means changing the nonce by 1 completely changes the output — there is no shortcut, only brute force

---

### Blockchain (`blockchain.py`)

#### Genesis Block
Block 0 has no parent. Its `prev_hash` is hardcoded to `"0"`. Every blockchain starts here.

#### Adding Blocks — `add_block(data)`
1. Checks the sender's balance before mining
2. If balance is sufficient → creates a new Block, mines it, appends to chain
3. If insufficient → rejects the transaction without mining anything

#### Balance Checking — `get_balance(person)`
Scans the entire chain to compute a person's net balance:
- Every time they are the **receiver** → add amount
- Every time they are the **sender** → subtract amount

```python
balance = received_total - sent_total
```

#### Chain Validation — `validate_chain()`
Iterates through every block and runs two checks:

| Check | Condition | Failure means |
|-------|-----------|---------------|
| 1 — Hash Integrity | `recalculate(block) == block.stored_hash` | Block data was tampered |
| 2 — Prev Hash Linkage | `block.prev_hash == previous_block.hash` | Block was removed, inserted, or reordered |

A single failure on any block invalidates the entire chain. All blocks are checked — it does not stop at the first failure.

---

### Cascading Failure of Tampering

If an attacker changes even one character in Block 1:

1. Block 1's hash changes completely (SHA-256 avalanche effect)
2. Block 2's `prev_hash` no longer matches Block 1's new hash → **Check 2 fails**
3. Block 3's `prev_hash` no longer matches Block 2's hash → **Check 2 fails**
4. Every block after the tampered one breaks

To successfully tamper, the attacker must re-mine every block from the tampered point onward faster than the entire network — computationally infeasible. This is the root of blockchain immutability.

---

## GUI Features

- **Mine panel** — enter sender, receiver, amount; adjust difficulty (1–6); mine in a background thread
- **Balance panel** — live wallet balances for every participant, updated after each transaction
- **Tamper panel** — select any block, inject corrupted data, hit validate to watch it fail
- **Blockchain ledger** — scrollable list of all blocks with full hash, prev_hash, nonce, and data
- **System log** — timestamped colour-coded event log

Alice, Bob, and Carol each start with **100 coins** issued by "Network" (equivalent to a coinbase/mining reward in real Bitcoin).

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| SHA-256 | Deterministic one-way hash — same input always gives same output, impossible to reverse |
| Avalanche Effect | Changing one character in input completely changes the hash output |
| Nonce | The mining variable — incremented until hash meets difficulty target |
| Proof of Work | Brute-force loop converting computation into a cryptographic seal |
| Difficulty | Number of leading zeros required — every +1 zero is 16× harder |
| Genesis Block | Block 0, `prev_hash = "0"`, the hardcoded starting point |
| Prev Hash | The cryptographic link that turns isolated blocks into a chain |
| Dual-Check Validation | Hash integrity check + prev_hash linkage check on every block |
| Balance Validation | Scans chain history to verify sender has sufficient funds before mining |
| Cascading Failure | Tampering one block breaks every block after it |

---

## Expected Terminal Output

```
Creating Genesis Block...
  Mining block 0... MINED! nonce=43271 | hash=0000ab3f...

Adding transactions...
  Mining block 1... MINED! nonce=12094 | hash=00003d7a...
  Mining block 2... MINED! nonce=61832 | hash=00001c9b...
  Mining block 3... MINED! nonce=28471 | hash=0000f44e...

Validating chain...
  ✓ Chain is valid — all blocks passed dual-check.

Simulating tampering attack on Block 1...
  Block 1 data changed to amount=9999

Validating chain...
  ✗ Block 1 INVALID — hash mismatch (data was tampered!)
  ✗ Block 2 INVALID — prev_hash linkage broken!
  ✗ Block 3 INVALID — prev_hash linkage broken!

Chain valid: False
```

---

## Requirements

- Python 3.8+
- No external libraries — `hashlib` and `tkinter` are Python built-ins
