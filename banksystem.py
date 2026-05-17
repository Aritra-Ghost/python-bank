import json
import os
import hashlib
from datetime import datetime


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
    
    def get_balance(self):
        return self.balance
    
    def get_transaction_history(self):
        return self.transactions
    
    def display_details(self):
        print(f"\nAccount Number: {self.acc_num}")
        print(f"Account Holder: {self.name}")
        print(f"Balance: ${self.balance:.2f}")
        print(f"Total Transactions: {len(self.transactions)}")
    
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
        self.banker_password = self.hash_password("banker123")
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
    
    def display_all_accounts(self):
        if not self.accounts:
            print("\nNo accounts found.")
            return
        
        print("\n" + "="*80)
        print(f"{'Account Number':<15} {'Name':<25} {'Balance':<15} {'Transactions':<15}")
        print("="*80)
        
        total_balance = 0
        for account in self.accounts.values():
            print(f"{account.acc_num:<15} {account.name:<25} ${account.balance:<14.2f} {len(account.transactions):<15}")
            total_balance += account.balance
        
        print("="*80)
        print(f"Total Bank Balance: ${total_balance:.2f}")
        print("="*80)
    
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
                                ""
                            )
                            account.password = acc_data['password']
                            account.balance = acc_data['balance']
                            account.transactions = acc_data['transactions']
                            self.accounts[acc_num] = account
            except:
                pass


class CustomerInterface:
    def __init__(self, bank, account):
        self.bank = bank
        self.account = account
    
    def display_menu(self):
        while True:
            print("\n" + "="*50)
            print(f"Welcome, {self.account.name}")
            print(f"Account: {self.account.acc_num}")
            print(f"Balance: ${self.account.balance:.2f}")
            print("="*50)
            print("1. Deposit")
            print("2. Withdraw")
            print("3. Transfer")
            print("4. Transaction History")
            print("5. Account Details")
            print("6. Logout")
            print("="*50)
            
            choice = input("Enter choice: ").strip()
            
            if choice == '1':
                self.deposit()
            elif choice == '2':
                self.withdraw()
            elif choice == '3':
                self.transfer()
            elif choice == '4':
                self.transaction_history()
            elif choice == '5':
                self.account.display_details()
            elif choice == '6':
                print("Logged out successfully!")
                break
            else:
                print("Invalid choice!")
    
    def deposit(self):
        try:
            amount = float(input("Enter amount to deposit: $"))
            if self.account.deposit(amount):
                self.bank.save_data()
                print(f"${amount:.2f} deposited successfully!")
                print(f"New balance: ${self.account.balance:.2f}")
            else:
                print("Invalid amount!")
        except ValueError:
            print("Please enter a valid number!")
    
    def withdraw(self):
        try:
            amount = float(input("Enter amount to withdraw: $"))
            if self.account.withdraw(amount):
                self.bank.save_data()
                print(f"${amount:.2f} withdrawn successfully!")
                print(f"New balance: ${self.account.balance:.2f}")
            else:
                print("Insufficient balance or invalid amount!")
        except ValueError:
            print("Please enter a valid number!")
    
    def transfer(self):
        target_acc = input("Enter target account number: ").strip()
        target = self.bank.get_account(target_acc)
        
        if not target:
            print("Target account not found!")
            return
        
        if target_acc == self.account.acc_num:
            print("Cannot transfer to same account!")
            return
        
        try:
            amount = float(input("Enter amount to transfer: $"))
            if self.account.transfer(amount, target):
                self.bank.save_data()
                print(f"${amount:.2f} transferred to {target_acc} successfully!")
                print(f"New balance: ${self.account.balance:.2f}")
            else:
                print("Insufficient balance or invalid amount!")
        except ValueError:
            print("Please enter a valid number!")
    
    def transaction_history(self):
        transactions = self.account.get_transaction_history()
        if not transactions:
            print("\nNo transactions found.")
            return
        
        print("\n" + "="*100)
        print(f"{'Date & Time':<20} {'Type':<30} {'Amount':<15} {'Balance':<15}")
        print("="*100)
        
        for trans in reversed(transactions):
            print(f"{trans['date']:<20} {trans['type']:<30} ${trans['amount']:<14.2f} ${trans['balance']:<14.2f}")
        
        print("="*100)


class BankerInterface:
    def __init__(self, bank):
        self.bank = bank
    
    def display_menu(self):
        while True:
            print("\n" + "="*50)
            print("BANKER DASHBOARD")
            print(f"Total Accounts: {len(self.bank.accounts)}")
            print("="*50)
            print("1. View All Accounts")
            print("2. Search Account")
            print("3. View Customer Details")
            print("4. Logout")
            print("="*50)
            
            choice = input("Enter choice: ").strip()
            
            if choice == '1':
                self.bank.display_all_accounts()
            elif choice == '2':
                self.search_account()
            elif choice == '3':
                self.view_customer_details()
            elif choice == '4':
                print("Logged out successfully!")
                break
            else:
                print("Invalid choice!")
    
    def search_account(self):
        acc_num = input("Enter account number: ").strip()
        account = self.bank.get_account(acc_num)
        if account:
            account.display_details()
        else:
            print("Account not found!")
    
    def view_customer_details(self):
        acc_num = input("Enter account number: ").strip()
        account = self.bank.get_account(acc_num)
        
        if not account:
            print("Account not found!")
            return
        
        account.display_details()
        
        print("\nTransaction History:")
        transactions = account.get_transaction_history()
        if not transactions:
            print("No transactions found.")
            return
        
        print("\n" + "="*100)
        print(f"{'Date & Time':<20} {'Type':<30} {'Amount':<15} {'Balance':<15}")
        print("="*100)
        
        for trans in reversed(transactions):
            print(f"{trans['date']:<20} {trans['type']:<30} ${trans['amount']:<14.2f} ${trans['balance']:<14.2f}")
        
        print("="*100)


class BankingApp:
    def __init__(self):
        self.bank = BankingSystem()
    
    def run(self):
        while True:
            print("\n" + "="*50)
            print("BANKING MANAGEMENT SYSTEM")
            print("="*50)
            print("1. Create Account")
            print("2. Customer Login")
            print("3. Banker Login")
            print("4. Exit")
            print("="*50)
            
            choice = input("Enter choice: ").strip()
            
            if choice == '1':
                self.create_account()
            elif choice == '2':
                self.customer_login()
            elif choice == '3':
                self.banker_login()
            elif choice == '4':
                print("Thank you for using Banking System!")
                break
            else:
                print("Invalid choice!")
    
    def create_account(self):
        print("\n--- Create New Account ---")
        name = input("Enter account holder name: ").strip()
        
        if not name:
            print("Name cannot be empty!")
            return
        
        password = input("Enter password: ").strip()
        confirm = input("Confirm password: ").strip()
        
        if not password:
            print("Password cannot be empty!")
            return
        
        if password != confirm:
            print("Passwords do not match!")
            return
        
        try:
            deposit = input("Enter initial deposit (or press Enter for 0): ").strip()
            deposit = float(deposit) if deposit else 0
            
            if deposit < 0:
                print("Deposit cannot be negative!")
                return
            
            acc_num = self.bank.create_account(name, password, deposit)
            print(f"\nAccount created successfully!")
            print(f"Account Number: {acc_num}")
            print(f"Please remember your password!")
        except ValueError:
            print("Invalid deposit amount!")
    
    def customer_login(self):
        print("\n--- Customer Login ---")
        acc_num = input("Enter account number: ").strip()
        password = input("Enter password: ").strip()
        
        account = self.bank.get_account(acc_num)
        
        if account and account.verify_password(password):
            customer = CustomerInterface(self.bank, account)
            customer.display_menu()
        else:
            print("Invalid account number or password!")
    
    def banker_login(self):
        print("\n--- Banker Login ---")
        print("Default credentials - Username: banker | Password: banker123")
        username = input("Enter username: ").strip()
        password = input("Enter password: ").strip()
        
        if self.bank.verify_banker(username, password):
            banker = BankerInterface(self.bank)
            banker.display_menu()
        else:
            print("Invalid banker credentials!")


if __name__ == "__main__":
    app = BankingApp()
    app.run()