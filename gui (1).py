import customtkinter as ctk
import tkinter as tk
import threading
import hashlib
import random
import time

from blockchain import Blockchain

# ============================================================
# THEME
# ============================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG = "#0B0F19"
PANEL = "#111827"
CARD = "#1F2937"
CARD2 = "#273549"

ACCENT = "#F7931A"
GREEN = "#00FF9D"
CYAN = "#00F5FF"
RED = "#FF4D6D"
PURPLE = "#7C3AED"

TEXT = "#F8FAFC"
MUTED = "#94A3B8"
BORDER = "#334155"

TITLE_FONT = ("Segoe UI", 28, "bold")
HEAD_FONT = ("Segoe UI Semibold", 15)
BODY_FONT = ("Consolas", 11)
HASH_FONT = ("Consolas", 9)


# ============================================================
# MAIN APP
# ============================================================

class BlockchainApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("₿ Blockchain Node")
        self.geometry("1450x900")
        self.minsize(1200, 800)

        self.configure(fg_color=BG)

        self.bc = Blockchain(difficulty=4)

        self._give_starting_funds()

        self._build_ui()

        self.refresh_chain()
        self.refresh_balances()

        self.log("SYSTEM INITIALIZED", GREEN)
        self.log("GENESIS BLOCK CREATED", CYAN)

    # ========================================================
    # STARTING FUNDS
    # ========================================================

    def _give_starting_funds(self):

        for person in ["Alice", "Bob", "Carol"]:
            self.bc.add_block({
                "sender": "Network",
                "receiver": person,
                "amount": 100
            })

    # ========================================================
    # UI
    # ========================================================

    def _build_ui(self):

        # ================= HEADER =================

        top = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=0,
            height=90
        )
        top.pack(fill="x")

        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", padx=25, pady=15)

        ctk.CTkLabel(
            left,
            text="₿ BLOCKCHAIN NODE",
            font=TITLE_FONT,
            text_color=ACCENT
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text="SHA-256 • PROOF OF WORK • DISTRIBUTED LEDGER",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(anchor="w", pady=(2, 0))

        # network status

        right = ctk.CTkFrame(top, fg_color="transparent")
        right.pack(side="right", padx=25)

        self.status_label = ctk.CTkLabel(
            right,
            text="● NETWORK ACTIVE",
            font=("Consolas", 12, "bold"),
            text_color=GREEN
        )
        self.status_label.pack(pady=30)

        # ================= BODY =================

        body = ctk.CTkFrame(self, fg_color=BG)
        body.pack(fill="both", expand=True, padx=15, pady=15)

        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        self.left_panel = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=18,
            width=320
        )
        self.left_panel.grid(row=0, column=0, sticky="nsw", padx=(0, 15))

        self.center_panel = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=18
        )
        self.center_panel.grid(row=0, column=1, sticky="nsew")

        self.right_panel = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=18,
            width=280
        )
        self.right_panel.grid(row=0, column=2, sticky="nse", padx=(15, 0))

        self.build_controls()
        self.build_chain_view()
        self.build_balances()

    # ========================================================
    # LEFT PANEL
    # ========================================================

    def build_controls(self):

        title = ctk.CTkLabel(
            self.left_panel,
            text="⚡ START MINING",
            font=("Segoe UI", 20, "bold"),
            text_color=ACCENT
        )
        title.pack(anchor="w", padx=20, pady=(20, 15))

        self.sender = self.make_entry("Sender", "Alice")
        self.receiver = self.make_entry("Receiver", "Bob")
        self.amount = self.make_entry("Amount", "25")

        # difficulty

        ctk.CTkLabel(
            self.left_panel,
            text="Mining Difficulty",
            font=HEAD_FONT,
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=(20, 5))

        self.diff = ctk.CTkSlider(
            self.left_panel,
            from_=1,
            to=6,
            number_of_steps=5,
            progress_color=ACCENT,
            button_color=ACCENT
        )
        self.diff.set(4)
        self.diff.pack(fill="x", padx=20)

        self.diff_label = ctk.CTkLabel(
            self.left_panel,
            text="Difficulty: 4",
            font=BODY_FONT,
            text_color=MUTED
        )
        self.diff_label.pack(anchor="w", padx=20)

        self.diff.configure(
            command=lambda v: self.diff_label.configure(
                text=f"Difficulty: {int(v)}"
            )
        )

        # mine button

        self.mine_btn = ctk.CTkButton(
            self.left_panel,
            text="⚡ START MINING",
            height=45,
            fg_color=ACCENT,
            hover_color="#ffae42",
            text_color="black",
            font=("Segoe UI", 15, "bold"),
            corner_radius=12,
            command=self.start_mining
        )
        self.mine_btn.pack(fill="x", padx=20, pady=25)

        # progress bar

        self.progress = ctk.CTkProgressBar(
            self.left_panel,
            progress_color=GREEN
        )
        self.progress.pack(fill="x", padx=20)
        self.progress.set(0)

        # live hash

        self.hashing = ctk.CTkLabel(
            self.left_panel,
            text="Awaiting mining request...",
            font=HASH_FONT,
            text_color=CYAN
        )
        self.hashing.pack(anchor="w", padx=20, pady=15)

        # logs

        ctk.CTkLabel(
            self.left_panel,
            text="SYSTEM LOG",
            font=("Segoe UI", 18, "bold"),
            text_color=CYAN
        ).pack(anchor="w", padx=20, pady=(25, 10))

        self.log_box = tk.Text(
            self.left_panel,
            bg="#050816",
            fg=GREEN,
            font=("Consolas", 9),
            relief="flat",
            height=18,
            insertbackground=GREEN
        )

        self.log_box.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ========================================================
    # ENTRY MAKER
    # ========================================================

    def make_entry(self, label, placeholder):

        ctk.CTkLabel(
            self.left_panel,
            text=label,
            font=HEAD_FONT,
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=(10, 4))

        entry = ctk.CTkEntry(
            self.left_panel,
            height=40,
            corner_radius=10,
            fg_color=CARD,
            border_color=BORDER,
            text_color=TEXT,
            font=BODY_FONT
        )

        entry.insert(0, placeholder)
        entry.pack(fill="x", padx=20)

        return entry

    # ========================================================
    # BALANCES
    # ========================================================

    def build_balances(self):

        title = ctk.CTkLabel(
            self.right_panel,
            text="💰 WALLET BALANCES",
            font=("Segoe UI", 20, "bold"),
            text_color=GREEN
        )
        title.pack(anchor="w", padx=20, pady=20)

        self.balance_frame = ctk.CTkFrame(
            self.right_panel,
            fg_color="transparent"
        )

        self.balance_frame.pack(fill="x", padx=20)

    # ========================================================
    # CHAIN VIEW
    # ========================================================

    def build_chain_view(self):

        title = ctk.CTkLabel(
            self.center_panel,
            text="⛓ BLOCKCHAIN LEDGER",
            font=("Segoe UI", 22, "bold"),
            text_color=CYAN
        )
        title.pack(anchor="w", padx=25, pady=20)

        self.chain_scroll = ctk.CTkScrollableFrame(
            self.center_panel,
            fg_color="transparent"
        )

        self.chain_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ========================================================
    # BLOCK CARD
    # ========================================================

    def create_block_card(self, block, valid=True):

        border = GREEN if valid else RED

        card = ctk.CTkFrame(
            self.chain_scroll,
            fg_color=CARD,
            border_color=border,
            border_width=1,
            corner_radius=16
        )

        card.pack(fill="x", pady=10)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(15, 5))

        title = f"BLOCK #{block.index}"

        if block.index == 0:
            title = "GENESIS BLOCK"

        ctk.CTkLabel(
            top,
            text=title,
            font=("Segoe UI", 18, "bold"),
            text_color=ACCENT
        ).pack(side="left")

        status = "VALID ✓" if valid else "INVALID ✗"

        ctk.CTkLabel(
            top,
            text=status,
            font=("Consolas", 11, "bold"),
            text_color=border
        ).pack(side="right")

        data = block.data

        if isinstance(data, dict):
            tx = f"{data['sender']}  →  {data['receiver']}   :   {data['amount']} BTC"
        else:
            tx = str(data)

        self.add_info(card, "TRANSACTION", tx, TEXT)
        self.add_info(card, "NONCE", str(block.nonce), ACCENT)
        self.add_info(card, "HASH", block.hash[:45] + "...", GREEN)
        self.add_info(card, "PREVIOUS", block.prev_hash[:45] + "...", MUTED)

    # ========================================================
    # INFO ROW
    # ========================================================

    def add_info(self, parent, key, value, color):

        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=3)

        ctk.CTkLabel(
            row,
            text=f"{key}:",
            width=120,
            anchor="w",
            font=("Consolas", 10, "bold"),
            text_color=MUTED
        ).pack(side="left")

        ctk.CTkLabel(
            row,
            text=value,
            font=HASH_FONT,
            text_color=color
        ).pack(side="left")

    # ========================================================
    # REFRESH CHAIN
    # ========================================================

    def refresh_chain(self):

        for w in self.chain_scroll.winfo_children():
            w.destroy()

        validity = {}

        for i, b in enumerate(self.bc.chain):

            content = (
                str(b.index)
                + str(b.timestamp)
                + str(b.data)
                + str(b.prev_hash)
                + str(b.nonce)
            )

            rehash = hashlib.sha256(content.encode()).hexdigest()

            link_ok = (
                i == 0 or
                b.prev_hash == self.bc.chain[i - 1].hash
            )

            validity[i] = rehash == b.hash and link_ok

        for i, block in enumerate(self.bc.chain):

            self.create_block_card(
                block,
                validity[i]
            )

    # ========================================================
    # BALANCES
    # ========================================================

    def refresh_balances(self):

        for w in self.balance_frame.winfo_children():
            w.destroy()

        balances = self.bc.get_all_balances()

        for person, amount in balances.items():

            if person == "Network":
                continue

            row = ctk.CTkFrame(
                self.balance_frame,
                fg_color=CARD2,
                corner_radius=12
            )

            row.pack(fill="x", pady=6)

            ctk.CTkLabel(
                row,
                text=person,
                font=("Segoe UI", 14, "bold"),
                text_color=TEXT
            ).pack(side="left", padx=15, pady=12)

            col = GREEN if amount >= 0 else RED

            ctk.CTkLabel(
                row,
                text=f"{amount:.2f} BTC",
                font=("Consolas", 12, "bold"),
                text_color=col
            ).pack(side="right", padx=15)

    # ========================================================
    # MINING
    # ========================================================

    def start_mining(self):

        self.mine_btn.configure(state="disabled")

        threading.Thread(
            target=self.mine_block,
            daemon=True
        ).start()

        self.animate_hash()

    def animate_hash(self):

        if self.mine_btn.cget("state") == "disabled":

            fake = "".join(
                random.choice("0123456789abcdef")
                for _ in range(64)
            )

            self.hashing.configure(
                text=f"Hashing: {fake[:38]}..."
            )

            self.progress.set(
                min(self.progress.get() + 0.03, 0.95)
            )

            self.after(70, self.animate_hash)

    def mine_block(self):

        sender = self.sender.get()
        receiver = self.receiver.get()

        try:
            amount = float(self.amount.get())
        except:
            amount = 0

        self.bc.difficulty = int(self.diff.get())

        balance = self.bc.get_balance(sender)

        if sender != "Network" and balance < amount:

            self.after(0, lambda:
                self.log("TRANSACTION REJECTED — INSUFFICIENT FUNDS", RED)
            )

            self.after(0, lambda:
                self.mine_btn.configure(state="normal")
            )

            self.after(0, lambda:
                self.progress.set(0)
            )

            return

        self.log("MINING NEW BLOCK...", ACCENT)

        success, reason = self.bc.add_block({
            "sender": sender,
            "receiver": receiver,
            "amount": amount
        })

        if success:

            last = self.bc.chain[-1]

            self.after(0, lambda:
                self.log(
                    f"BLOCK #{last.index} SUCCESSFULLY MINED",
                    GREEN
                )
            )

            self.after(0, self.refresh_chain)
            self.after(0, self.refresh_balances)

        else:

            self.after(0, lambda:
                self.log(reason, RED)
            )

        self.after(0, lambda:
            self.mine_btn.configure(state="normal")
        )

        self.after(0, lambda:
            self.progress.set(1)
        )

        self.after(500, lambda:
            self.progress.set(0)
        )

    # ========================================================
    # LOG
    # ========================================================

    def log(self, message, color=GREEN):

        timestamp = time.strftime("%H:%M:%S")

        self.log_box.insert(
            "end",
            f"[{timestamp}] {message}\n"
        )

        self.log_box.see("end")

    # ========================================================


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    app = BlockchainApp()

    app.mainloop()