import sqlite3
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

DB = Path(__file__).with_name("expenses.db")

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("620x430")
        self.db = sqlite3.connect(DB)
        self.db.execute("""CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, amount REAL NOT NULL, category TEXT NOT NULL)""")
        self.db.commit()
        self.build_ui()
        self.refresh()

    def build_ui(self):
        tk.Label(self.root, text="Expense Tracker", font=("Arial", 20, "bold")).pack(pady=10)
        form = tk.Frame(self.root)
        form.pack(pady=5)
        self.title = tk.Entry(form, width=20)
        self.title.insert(0, "Description")
        self.title.grid(row=0, column=0, padx=4)
        self.amount = tk.Entry(form, width=12)
        self.amount.insert(0, "Amount")
        self.amount.grid(row=0, column=1, padx=4)
        self.category = tk.Entry(form, width=15)
        self.category.insert(0, "Category")
        self.category.grid(row=0, column=2, padx=4)
        tk.Button(self.root, text="Add expense", command=self.add).pack(pady=5)
        self.items = tk.Listbox(self.root, width=75, height=13)
        self.items.pack(padx=10, pady=8)
        tk.Button(self.root, text="Delete selected", command=self.delete).pack()
        self.total = tk.Label(self.root, text="Total: €0.00", font=("Arial", 12, "bold"))
        self.total.pack(pady=8)

    def add(self):
        title, category = self.title.get().strip(), self.category.get().strip()
        try:
            amount = float(self.amount.get())
            if not title or not category or amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid input", "Enter a description, category and amount greater than zero.")
            return
        self.db.execute("INSERT INTO expenses(title, amount, category) VALUES (?, ?, ?)",
                        (title, amount, category))
        self.db.commit()
        for field in (self.title, self.amount, self.category):
            field.delete(0, tk.END)
        self.refresh()

    def refresh(self):
        self.items.delete(0, tk.END)
        rows = self.db.execute("SELECT id, title, amount, category FROM expenses ORDER BY id DESC").fetchall()
        for row in rows:
            self.items.insert(tk.END, f"#{row[0]} | {row[1]} | €{row[2]:.2f} | {row[3]}")
        total = self.db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
        self.total.config(text=f"Total: €{total:.2f}")

    def delete(self):
        selected = self.items.curselection()
        if not selected:
            messagebox.showinfo("Select", "Choose an expense first.")
            return
        expense_id = int(self.items.get(selected[0]).split("|")[0].replace("#", "").strip())
        self.db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.db.commit()
        self.refresh()

    def close(self):
        self.db.close()
        self.root.destroy()

if __name__ == "__main__":
    window = tk.Tk()
    app = ExpenseTracker(window)
    window.protocol("WM_DELETE_WINDOW", app.close)
    window.mainloop()
