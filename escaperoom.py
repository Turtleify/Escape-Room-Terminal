#!/usr/bin/env python3

import tkinter as tk
import re
from dataclasses import dataclass

# ====== Configuration ======
SECRET_CODE = (12, 80, 53)   # Edit as needed; any length supported
MAX_ATTEMPTS = 3
# ===========================

INT_PATTERN = re.compile(r"-?\d+$")

# Theme
BLACK = "#000000"
GREEN = "#00ff5f"   # bright green
GREEN_DIM = "#48ff88"

TITLE_FONT = ("Consolas", 22, "bold")
TEXT_FONT = ("Consolas", 13)
MONO_FONT = ("Consolas", 15)

@dataclass
class GameState:
    attempts_used: int = 0

class GuessingGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Escape Terminal")
        self.root.geometry("640x500")
        self.root.minsize(600, 460)
        self.root.configure(bg=BLACK)

        # Root container
        self.container = tk.Frame(root, padx=18, pady=18, bg=BLACK)
        self.container.pack(fill="both", expand=True)

        self.state = GameState()
        self.build_main_screen()

    # ---------- UI Builders ----------
    def build_main_screen(self):
        # Clear container if rebuilding
        for w in self.container.winfo_children():
            w.destroy()

        title = tk.Label(
            self.container,
            text="ESCAPE TERMINAL",
            font=TITLE_FONT,
            fg=GREEN,
            bg=BLACK
        )
        title.pack(pady=(0, 10))

        subtitle = tk.Label(
            self.container,
            text=(
                f"Make sure to enter all numbers before submitting. \n"
                f"Property of Heisenberg LLC"
            ),
            wraplength=560,
            justify="center",
            fg=GREEN_DIM,
            bg=BLACK,
            font=TEXT_FONT
        )
        subtitle.pack(pady=(0, 12))

        # Grid for prompts
        self.grid = tk.Frame(self.container, bg=BLACK)
        self.grid.pack(pady=(8, 12), fill="x")

        self.entries = []
        for i in range(len(SECRET_CODE)):
            row = tk.Frame(self.grid, bg=BLACK)
            row.pack(fill="x", pady=6)

            lbl = tk.Label(
                row,
                text=f"CODE[{i+1}] >",
                font=TEXT_FONT,
                width=14,
                anchor="w",
                fg=GREEN,
                bg=BLACK
            )
            lbl.pack(side="left")

            ent = tk.Entry(
                row,
                font=MONO_FONT,
                width=12,
                fg=GREEN,
                bg=BLACK,
                insertbackground=GREEN,   # caret color
                highlightthickness=1,
                highlightbackground=GREEN,
                highlightcolor=GREEN,
                disabledbackground=BLACK,
                disabledforeground=GREEN_DIM,
                relief="flat"
            )
            ent.pack(side="left", padx=(8, 0))
            ent.bind("<Return>", self.on_submit)  # Pressing Enter anywhere submits
            self.entries.append(ent)

            

        # Buttons under grid
        btn_row = tk.Frame(self.container, bg=BLACK)
        btn_row.pack(pady=(4, 0))

        self.submit_btn = tk.Button(
            btn_row, text="SUBMIT", command=self.on_submit, width=14,
            fg=GREEN, bg=BLACK, activeforeground=BLACK, activebackground=GREEN,
            highlightthickness=1, highlightbackground=GREEN, relief="flat", font=TEXT_FONT
        )
        self.submit_btn.pack(side="left", padx=6)

        self.clear_btn = tk.Button(
            btn_row, text="CLEAR", command=self.clear_all_entries, width=14,
            fg=GREEN, bg=BLACK, activeforeground=BLACK, activebackground=GREEN,
            highlightthickness=1, highlightbackground=GREEN, relief="flat", font=TEXT_FONT
        )
        self.clear_btn.pack(side="left", padx=6)

        # Status + attempts
        self.status_var = tk.StringVar(value=">> Fill all boxes with whole numbers (e.g., 1, 0, 17).")
        self.status_label = tk.Label(
            self.container,
            textvariable=self.status_var,
            wraplength=560,
            justify="left",
            fg=GREEN,
            bg=BLACK,
            font=TEXT_FONT
        )
        self.status_label.pack(pady=(12, 6), anchor="w")

        self.attempts_var = tk.StringVar()
        self.attempts_label = tk.Label(
            self.container,
            textvariable=self.attempts_var,
            fg=GREEN_DIM,
            bg=BLACK,
            font=TEXT_FONT
        )
        self.attempts_label.pack(pady=(2, 0), anchor="w")

        self.update_attempts_label()
        if self.entries:
            self.entries[0].focus_set()

    def build_celebration_screen(self):
        self.container.destroy()
        self.container = tk.Frame(self.root, padx=18, pady=18, bg=BLACK)
        self.container.pack(fill="both", expand=True)

        msg = tk.Label(
            self.container,
            text="DOORS UNLOCKED\nYOU HAVE COMPLETED THIS\nESCAPE ROOM",
            font=("Consolas", 40, "bold"),
            fg=GREEN,
            bg=BLACK
        )
        msg.pack(expand=True)

        sub = tk.Label(
            self.container,
            text="ACCESS GRANTED",
            font=("Consolas", 18),
            fg=GREEN_DIM,
            bg=BLACK
        )
        sub.pack(pady=(0, 24))

    def build_failure_screen(self):
        self.container.destroy()
        self.container = tk.Frame(self.root, padx=18, pady=18, bg=BLACK)
        self.container.pack(fill="both", expand=True)

        msg = tk.Label(
            self.container,
            text="ACCESS DENIED",
            font=("Consolas", 40, "bold"),
            fg="#ff4d4d",
            bg=BLACK
        )
        msg.pack(expand=True)

        sub = tk.Label(
            self.container,
            text="You failed to escape.",
            font=("Consolas", 18),
            fg=GREEN_DIM,
            bg=BLACK
        )
        sub.pack(pady=(0, 24))

    # ---------- Helpers ----------
    def set_status(self, msg, *, error=False):
        self.status_var.set(("!! " + msg) if error else msg)
        self.status_label.configure(fg=(GREEN if not error else "#ff4d4d"))

    def clear_all_entries(self):
        for ent in self.entries:
            ent.delete(0, "end")
        if self.entries:
            self.entries[0].focus_set()

    def update_attempts_label(self):
        remaining = MAX_ATTEMPTS - self.state.attempts_used
        self.attempts_var.set(f"LOGIN ATTEMPTS: {self.state.attempts_used}/{MAX_ATTEMPTS}  |  REMAINING: {remaining}")

    # ---------- Event handler ----------
    def on_submit(self, event=None):
        # Read all entries
        raw_values = [ent.get().strip() for ent in self.entries]

        # First check if ALL boxes are filled; if any empty/invalid, NO attempt used
        # and show a friendly message
        for idx, s in enumerate(raw_values):
            if not INT_PATTERN.fullmatch(s):
                self.set_status("Enter a number for each field (whole numbers only).", error=True)
                self.entries[idx].focus_set()
                self.entries[idx].selection_range(0, "end")
                return "break"

        # Now we have all valid integers
        guesses = tuple(int(s) for s in raw_values)

        # If correct -> celebrate (no attempt consumed on success)
        if guesses == SECRET_CODE:
            self.build_celebration_screen()
            return "break"

        # Incorrect -> consume an attempt
        self.state.attempts_used += 1
        self.update_attempts_label()

        if self.state.attempts_used >= MAX_ATTEMPTS:
            # Out of attempts -> failure screen
            self.build_failure_screen()
            return "break"

        # Not out yet -> show error and clear inputs
        self.set_status("Wrong code! Try again.", error=True)
        self.clear_all_entries()
        return "break"


def main():
    root = tk.Tk()
    app = GuessingGameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
