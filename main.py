from blockchain import Blockchain


def main():

    print("=" * 45)
    print("   DecodeLabs — Project 1: Mini Blockchain")
    print("=" * 45 + "\n")

    # ── Step 1: Create the blockchain (auto-mines genesis block)
    bc = Blockchain(difficulty=4)

    # ── Step 2: Mine 3 transaction blocks
    print("\nAdding transactions...")
    bc.add_block({"sender": "Alice", "receiver": "Bob",   "amount": 50})
    bc.add_block({"sender": "Bob",   "receiver": "Carol", "amount": 30})
    bc.add_block({"sender": "Carol", "receiver": "Alice", "amount": 20})

    # ── Step 3: Print the full chain
    bc.print_chain()

    # ── Step 4: Validate — should pass
    result = bc.validate_chain()
    print(f"  Chain valid: {result}\n")

    # ── Step 5: Simulate a tampering attack
    print("─" * 45)
    print("Simulating tampering attack on Block 1...")
    bc.chain[1].data = {"sender": "Alice", "receiver": "Bob", "amount": 9999}
    print("  Block 1 data changed to amount=9999")

    # ── Step 6: Validate again — should FAIL and catch the tamper
    result = bc.validate_chain()
    print(f"  Chain valid: {result}\n")

    print("─" * 45)
    print("Project 1 complete!")
    print("─" * 45)


if __name__ == "__main__":
    main()
