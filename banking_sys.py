import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import json
import os
import hashlib

class BankAccount:
    def __init__(self, acc_num, name, password, balance=0):
        self.acc_num = acc_num
        self.name = name
        self.password = self.hash_password(password)
        self.balance = balance
        self.transactions = []
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password):
        return self.password == self.hash_password(password)
    
    def deposit(self, amount):
        if amount > 0:
            self.balance += amount
            self.transactions.append({
                'type': 'Deposit',
                'amount': amount,
                'balance': self.balance,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            return True
        return False
    
    def withdraw(self, amount):
        if amount > 0 and amount <= self.balance:
            self.balance -= amount
            self.transactions.append({
                'type': 'Withdrawal',
                'amount': amount,
                'balance': self.balance,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            return True
        return False
    
    def transfer(self, amount, target_account):
        if amount > 0 and amount <= self.balance:
            self.balance -= amount
            target_account.balance += amount
            self.transactions.append({
                'type': f'Transfer to {target_account.acc_num}',
                'amount': amount,
                'balance': self.balance,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            target_account.transactions.append({
                'type': f'Transfer from {self.acc_num}',
                'amount': amount,
                'balance': target_account.balance,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            return True
        return False
    
    def to_dict(self):
        return {
            'acc_num': self.acc_num,
            'name': self.name,
            'password': self.password,
            'balance': self.balance,
            'transactions': self.transactions
        }

class BankingSystem:
    def __init__(self):
        self.accounts = {}
        self.banker_username = "banker"
        self.banker_password = self.hash_password("banker123")  # Default banker password
        self.load_data()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_banker(self, username, password):
        return (username == self.banker_username and 
                self.hash_password(password) == self.banker_password)
    
    def create_account(self, name, password, initial_deposit=0):
        acc_num = f"ACC{len(self.accounts) + 1001}"
        account = BankAccount(acc_num, name, password, initial_deposit)
        if initial_deposit > 0:
            account.transactions.append({
                'type': 'Initial Deposit',
                'amount': initial_deposit,
                'balance': initial_deposit,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        self.accounts[acc_num] = account
        self.save_data()
        return acc_num
    
    def get_account(self, acc_num):
        return self.accounts.get(acc_num)
    
    def get_all_accounts(self):
        return list(self.accounts.values())
    
    def save_data(self):
        data = {
            'banker_password': self.banker_password,
            'accounts': {acc_num: acc.to_dict() for acc_num, acc in self.accounts.items()}
        }
        with open('bank_data.json', 'w') as f:
            json.dump(data, f, indent=4)
    
    def load_data(self):
        if os.path.exists('bank_data.json'):
            try:
                with open('bank_data.json', 'r') as f:
                    data = json.load(f)
                    if 'banker_password' in data:
                        self.banker_password = data['banker_password']
                    if 'accounts' in data:
                        for acc_num, acc_data in data['accounts'].items():
                            account = BankAccount(
                                acc_data['acc_num'],
                                acc_data['name'],
                                ""  # Password already hashed
                            )
                            account.password = acc_data['password']
                            account.balance = acc_data['balance']
                            account.transactions = acc_data['transactions']
                            self.accounts[acc_num] = account
            except:
                pass

class BankingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Banking Management System")
        self.root.geometry("900x650")
        self.root.configure(bg='#2c3e50')
        
        self.bank = BankingSystem()
        self.current_account = None
        self.is_banker = False
        
        self.create_main_menu()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_main_menu(self):
        self.clear_window()
        self.current_account = None
        self.is_banker = False
        
        # Title
        title = tk.Label(self.root, text="🏦 Banking System", font=('Arial', 28, 'bold'),
                        bg='#2c3e50', fg='#ecf0f1')
        title.pack(pady=30)
        
        # Button Frame
        btn_frame = tk.Frame(self.root, bg='#2c3e50')
        btn_frame.pack(pady=20)
        
        # Buttons
        btn_style = {'font': ('Arial', 14), 'width': 20, 'height': 2,
                    'bg': '#3498db', 'fg': 'white', 'cursor': 'hand2'}
        
        tk.Button(btn_frame, text="Create Account", command=self.create_account_screen,
                 **btn_style).pack(pady=10)
        tk.Button(btn_frame, text="Customer Login", command=self.customer_login_screen,
                 **btn_style).pack(pady=10)
        tk.Button(btn_frame, text="Banker Login", command=self.banker_login_screen,
                 bg='#f39c12', fg='white', font=('Arial', 14), width=20, height=2, cursor='hand2').pack(pady=10)
        tk.Button(btn_frame, text="Exit", command=self.root.quit,
                 bg='#e74c3c', fg='white', font=('Arial', 14), width=20, height=2).pack(pady=10)
        
        # Info label
        tk.Label(self.root, text="Default Banker Credentials - Username: banker | Password: banker123",
                font=('Arial', 9, 'italic'), bg='#2c3e50', fg='#95a5a6').pack(pady=10)
    
    def create_account_screen(self):
        self.clear_window()
        
        tk.Label(self.root, text="Create New Account", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=30)
        
        frame = tk.Frame(self.root, bg='#34495e', padx=30, pady=30)
        frame.pack(pady=20)
        
        tk.Label(frame, text="Account Holder Name:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=0, column=0, pady=10, sticky='w')
        name_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        name_entry.grid(row=0, column=1, pady=10)
        
        tk.Label(frame, text="Set Password:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=1, column=0, pady=10, sticky='w')
        password_entry = tk.Entry(frame, font=('Arial', 12), width=25, show='*')
        password_entry.grid(row=1, column=1, pady=10)
        
        tk.Label(frame, text="Confirm Password:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=2, column=0, pady=10, sticky='w')
        confirm_entry = tk.Entry(frame, font=('Arial', 12), width=25, show='*')
        confirm_entry.grid(row=2, column=1, pady=10)
        
        tk.Label(frame, text="Initial Deposit ($):", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=3, column=0, pady=10, sticky='w')
        deposit_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        deposit_entry.grid(row=3, column=1, pady=10)
        
        def submit():
            name = name_entry.get().strip()
            password = password_entry.get()
            confirm = confirm_entry.get()
            deposit = deposit_entry.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Please enter account holder name")
                return
            
            if not password:
                messagebox.showerror("Error", "Please enter a password")
                return
            
            if password != confirm:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            try:
                deposit = float(deposit) if deposit else 0
                if deposit < 0:
                    messagebox.showerror("Error", "Deposit cannot be negative")
                    return
                
                acc_num = self.bank.create_account(name, password, deposit)
                messagebox.showinfo("Success", f"Account created successfully!\nAccount Number: {acc_num}\nPlease remember your password!")
                self.create_main_menu()
            except ValueError:
                messagebox.showerror("Error", "Invalid deposit amount")
        
        tk.Button(frame, text="Create Account", command=submit, bg='#27ae60', fg='white',
                 font=('Arial', 12, 'bold'), width=15).grid(row=4, column=0, columnspan=2, pady=20)
        
        tk.Button(self.root, text="← Back", command=self.create_main_menu,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def customer_login_screen(self):
        self.clear_window()
        
        tk.Label(self.root, text="Customer Login", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=30)
        
        frame = tk.Frame(self.root, bg='#34495e', padx=30, pady=30)
        frame.pack(pady=20)
        
        tk.Label(frame, text="Account Number:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=0, column=0, pady=10, sticky='w')
        acc_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        acc_entry.grid(row=0, column=1, pady=10)
        
        tk.Label(frame, text="Password:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=1, column=0, pady=10, sticky='w')
        pass_entry = tk.Entry(frame, font=('Arial', 12), width=25, show='*')
        pass_entry.grid(row=1, column=1, pady=10)
        
        def submit():
            acc_num = acc_entry.get().strip()
            password = pass_entry.get()
            
            account = self.bank.get_account(acc_num)
            
            if account and account.verify_password(password):
                self.current_account = account
                self.is_banker = False
                self.account_dashboard()
            else:
                messagebox.showerror("Error", "Invalid account number or password")
        
        tk.Button(frame, text="Login", command=submit, bg='#27ae60', fg='white',
                 font=('Arial', 12, 'bold'), width=15).grid(row=2, column=0, columnspan=2, pady=20)
        
        tk.Button(self.root, text="← Back", command=self.create_main_menu,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def banker_login_screen(self):
        self.clear_window()
        
        tk.Label(self.root, text="🏛️ Banker Login", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=30)
        
        frame = tk.Frame(self.root, bg='#34495e', padx=30, pady=30)
        frame.pack(pady=20)
        
        tk.Label(frame, text="Username:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=0, column=0, pady=10, sticky='w')
        user_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        user_entry.grid(row=0, column=1, pady=10)
        
        tk.Label(frame, text="Password:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=1, column=0, pady=10, sticky='w')
        pass_entry = tk.Entry(frame, font=('Arial', 12), width=25, show='*')
        pass_entry.grid(row=1, column=1, pady=10)
        
        def submit():
            username = user_entry.get().strip()
            password = pass_entry.get()
            
            if self.bank.verify_banker(username, password):
                self.is_banker = True
                self.banker_dashboard()
            else:
                messagebox.showerror("Error", "Invalid banker credentials")
        
        tk.Button(frame, text="Login", command=submit, bg='#f39c12', fg='white',
                 font=('Arial', 12, 'bold'), width=15).grid(row=2, column=0, columnspan=2, pady=20)
        
        tk.Button(self.root, text="← Back", command=self.create_main_menu,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def banker_dashboard(self):
        self.clear_window()
        
        # Header
        header = tk.Frame(self.root, bg='#f39c12', pady=15)
        header.pack(fill='x')
        
        tk.Label(header, text="🏛️ Banker Dashboard",
                font=('Arial', 22, 'bold'), bg='#f39c12', fg='white').pack()
        tk.Label(header, text=f"Total Accounts: {len(self.bank.accounts)}",
                font=('Arial', 12), bg='#f39c12', fg='white').pack()
        
        # Search Frame
        search_frame = tk.Frame(self.root, bg='#2c3e50')
        search_frame.pack(pady=15)
        
        tk.Label(search_frame, text="Search Account:", font=('Arial', 11),
                bg='#2c3e50', fg='#ecf0f1').pack(side='left', padx=5)
        search_entry = tk.Entry(search_frame, font=('Arial', 11), width=20)
        search_entry.pack(side='left', padx=5)
        
        def search_account():
            acc_num = search_entry.get().strip()
            if acc_num:
                account = self.bank.get_account(acc_num)
                if account:
                    self.view_customer_details(account)
                else:
                    messagebox.showerror("Error", "Account not found")
        
        tk.Button(search_frame, text="Search", command=search_account,
                 bg='#3498db', fg='white', font=('Arial', 10)).pack(side='left', padx=5)
        
        # Accounts List
        tk.Label(self.root, text="All Customer Accounts", font=('Arial', 16, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=10)
        
        frame = tk.Frame(self.root, bg='#2c3e50')
        frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        tree = ttk.Treeview(frame, columns=('Account', 'Name', 'Balance', 'Transactions'), 
                           show='headings', height=15)
        tree.heading('Account', text='Account Number')
        tree.heading('Name', text='Account Holder')
        tree.heading('Balance', text='Balance ($)')
        tree.heading('Transactions', text='Total Transactions')
        
        tree.column('Account', width=150)
        tree.column('Name', width=250)
        tree.column('Balance', width=150)
        tree.column('Transactions', width=150)
        
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Add accounts to tree
        total_balance = 0
        for account in self.bank.get_all_accounts():
            tree.insert('', 'end', values=(
                account.acc_num,
                account.name,
                f"{account.balance:.2f}",
                len(account.transactions)
            ))
            total_balance += account.balance
        
        def on_double_click(event):
            item = tree.selection()[0]
            acc_num = tree.item(item, 'values')[0]
            account = self.bank.get_account(acc_num)
            if account:
                self.view_customer_details(account)
        
        tree.bind('<Double-1>', on_double_click)
        
        # Total balance
        tk.Label(self.root, text=f"Total Bank Balance: ${total_balance:.2f}",
                font=('Arial', 14, 'bold'), bg='#2c3e50', fg='#2ecc71').pack(pady=10)
        
        tk.Label(self.root, text="Double-click on any account to view details",
                font=('Arial', 9, 'italic'), bg='#2c3e50', fg='#95a5a6').pack()
        
        tk.Button(self.root, text="← Logout", command=self.create_main_menu,
                 bg='#e74c3c', fg='white', font=('Arial', 10), width=10).pack(pady=15)
    
    def view_customer_details(self, account):
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"Account Details - {account.acc_num}")
        detail_window.geometry("700x600")
        detail_window.configure(bg='#34495e')
        
        # Header
        tk.Label(detail_window, text="Customer Account Details", font=('Arial', 20, 'bold'),
                bg='#34495e', fg='#ecf0f1').pack(pady=15)
        
        # Details Frame
        details_frame = tk.Frame(detail_window, bg='#2c3e50', padx=20, pady=20)
        details_frame.pack(pady=10, padx=20, fill='x')
        
        details = [
            ("Account Number:", account.acc_num),
            ("Account Holder:", account.name),
            ("Current Balance:", f"${account.balance:.2f}"),
            ("Total Transactions:", len(account.transactions))
        ]
        
        for i, (label, value) in enumerate(details):
            tk.Label(details_frame, text=label, font=('Arial', 12, 'bold'),
                    bg='#2c3e50', fg='#bdc3c7').grid(row=i, column=0, sticky='w', pady=5)
            tk.Label(details_frame, text=value, font=('Arial', 12),
                    bg='#2c3e50', fg='#ecf0f1').grid(row=i, column=1, sticky='w', pady=5, padx=20)
        
        # Transaction History
        tk.Label(detail_window, text="Transaction History", font=('Arial', 14, 'bold'),
                bg='#34495e', fg='#ecf0f1').pack(pady=10)
        
        tree_frame = tk.Frame(detail_window, bg='#34495e')
        tree_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        tree = ttk.Treeview(tree_frame, columns=('Date', 'Type', 'Amount', 'Balance'), 
                           show='headings', height=12)
        tree.heading('Date', text='Date & Time')
        tree.heading('Type', text='Type')
        tree.heading('Amount', text='Amount ($)')
        tree.heading('Balance', text='Balance ($)')
        
        tree.column('Date', width=180)
        tree.column('Type', width=180)
        tree.column('Amount', width=120)
        tree.column('Balance', width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        for trans in reversed(account.transactions):
            tree.insert('', 'end', values=(
                trans['date'],
                trans['type'],
                f"{trans['amount']:.2f}",
                f"{trans['balance']:.2f}"
            ))
        
        tk.Button(detail_window, text="Close", command=detail_window.destroy,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def account_dashboard(self):
        self.clear_window()
        
        # Header
        header = tk.Frame(self.root, bg='#34495e', pady=15)
        header.pack(fill='x')
        
        tk.Label(header, text=f"Welcome, {self.current_account.name}",
                font=('Arial', 20, 'bold'), bg='#34495e', fg='#ecf0f1').pack()
        tk.Label(header, text=f"Account: {self.current_account.acc_num}",
                font=('Arial', 12), bg='#34495e', fg='#bdc3c7').pack()
        tk.Label(header, text=f"Balance: ${self.current_account.balance:.2f}",
                font=('Arial', 16, 'bold'), bg='#34495e', fg='#2ecc71').pack()
        
        # Buttons
        btn_frame = tk.Frame(self.root, bg='#2c3e50')
        btn_frame.pack(pady=30)
        
        btn_style = {'font': ('Arial', 12), 'width': 18, 'height': 2,
                    'bg': '#3498db', 'fg': 'white'}
        
        tk.Button(btn_frame, text="Deposit", command=self.deposit_screen, **btn_style).grid(row=0, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text="Withdraw", command=self.withdraw_screen, **btn_style).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(btn_frame, text="Transfer", command=self.transfer_screen, **btn_style).grid(row=1, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text="Transaction History", command=self.transaction_history, **btn_style).grid(row=1, column=1, padx=10, pady=10)
        
        tk.Button(self.root, text="← Logout", command=self.create_main_menu,
                 bg='#e74c3c', fg='white', font=('Arial', 10), width=10).pack(pady=20)
    
    def deposit_screen(self):
        self.clear_window()
        
        tk.Label(self.root, text="Deposit Money", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=30)
        
        tk.Label(self.root, text=f"Current Balance: ${self.current_account.balance:.2f}",
                font=('Arial', 14), bg='#2c3e50', fg='#2ecc71').pack(pady=10)
        
        frame = tk.Frame(self.root, bg='#34495e', padx=30, pady=30)
        frame.pack(pady=20)
        
        tk.Label(frame, text="Amount ($):", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=0, column=0, pady=10)
        amount_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        amount_entry.grid(row=0, column=1, pady=10)
        
        def submit():
            try:
                amount = float(amount_entry.get())
                if self.current_account.deposit(amount):
                    self.bank.save_data()
                    messagebox.showinfo("Success", f"${amount:.2f} deposited successfully!")
                    self.account_dashboard()
                else:
                    messagebox.showerror("Error", "Invalid amount")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number")
        
        tk.Button(frame, text="Deposit", command=submit, bg='#27ae60', fg='white',
                 font=('Arial', 12, 'bold'), width=15).grid(row=1, column=0, columnspan=2, pady=20)
        
        tk.Button(self.root, text="← Back", command=self.account_dashboard,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def withdraw_screen(self):
        self.clear_window()
        
        tk.Label(self.root, text="Withdraw Money", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=30)
        
        tk.Label(self.root, text=f"Current Balance: ${self.current_account.balance:.2f}",
                font=('Arial', 14), bg='#2c3e50', fg='#2ecc71').pack(pady=10)
        
        frame = tk.Frame(self.root, bg='#34495e', padx=30, pady=30)
        frame.pack(pady=20)
        
        tk.Label(frame, text="Amount ($):", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=0, column=0, pady=10)
        amount_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        amount_entry.grid(row=0, column=1, pady=10)
        
        def submit():
            try:
                amount = float(amount_entry.get())
                if self.current_account.withdraw(amount):
                    self.bank.save_data()
                    messagebox.showinfo("Success", f"${amount:.2f} withdrawn successfully!")
                    self.account_dashboard()
                else:
                    messagebox.showerror("Error", "Insufficient balance or invalid amount")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number")
        
        tk.Button(frame, text="Withdraw", command=submit, bg='#e67e22', fg='white',
                 font=('Arial', 12, 'bold'), width=15).grid(row=1, column=0, columnspan=2, pady=20)
        
        tk.Button(self.root, text="← Back", command=self.account_dashboard,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def transfer_screen(self):
        self.clear_window()
        
        tk.Label(self.root, text="Transfer Money", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=30)
        
        tk.Label(self.root, text=f"Current Balance: ${self.current_account.balance:.2f}",
                font=('Arial', 14), bg='#2c3e50', fg='#2ecc71').pack(pady=10)
        
        frame = tk.Frame(self.root, bg='#34495e', padx=30, pady=30)
        frame.pack(pady=20)
        
        tk.Label(frame, text="To Account Number:", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=0, column=0, pady=10)
        acc_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        acc_entry.grid(row=0, column=1, pady=10)
        
        tk.Label(frame, text="Amount ($):", font=('Arial', 12),
                bg='#34495e', fg='#ecf0f1').grid(row=1, column=0, pady=10)
        amount_entry = tk.Entry(frame, font=('Arial', 12), width=25)
        amount_entry.grid(row=1, column=1, pady=10)
        
        def submit():
            try:
                target_acc = acc_entry.get().strip()
                amount = float(amount_entry.get())
                
                target = self.bank.get_account(target_acc)
                if not target:
                    messagebox.showerror("Error", "Target account not found")
                    return
                
                if target_acc == self.current_account.acc_num:
                    messagebox.showerror("Error", "Cannot transfer to same account")
                    return
                
                if self.current_account.transfer(amount, target):
                    self.bank.save_data()
                    messagebox.showinfo("Success", f"${amount:.2f} transferred to {target_acc}")
                    self.account_dashboard()
                else:
                    messagebox.showerror("Error", "Insufficient balance or invalid amount")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
        
        tk.Button(frame, text="Transfer", command=submit, bg='#9b59b6', fg='white',
                 font=('Arial', 12, 'bold'), width=15).grid(row=2, column=0, columnspan=2, pady=20)
        
        tk.Button(self.root, text="← Back", command=self.account_dashboard,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)
    
    def transaction_history(self):
        self.clear_window()
        
        tk.Label(self.root, text="Transaction History", font=('Arial', 24, 'bold'),
                bg='#2c3e50', fg='#ecf0f1').pack(pady=20)
        
        # Create Treeview
        frame = tk.Frame(self.root, bg='#2c3e50')
        frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        tree = ttk.Treeview(frame, columns=('Date', 'Type', 'Amount', 'Balance'), show='headings', height=15)
        tree.heading('Date', text='Date & Time')
        tree.heading('Type', text='Transaction Type')
        tree.heading('Amount', text='Amount ($)')
        tree.heading('Balance', text='Balance ($)')
        
        tree.column('Date', width=180)
        tree.column('Type', width=200)
        tree.column('Amount', width=120)
        tree.column('Balance', width=120)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Add transactions
        for trans in reversed(self.current_account.transactions):
            tree.insert('', 'end', values=(
                trans['date'],
                trans['type'],
                f"{trans['amount']:.2f}",
                f"{trans['balance']:.2f}"
            ))
        
        tk.Button(self.root, text="← Back", command=self.account_dashboard,
                 bg='#95a5a6', fg='white', font=('Arial', 10), width=10).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = BankingGUI(root)
    root.mainloop()