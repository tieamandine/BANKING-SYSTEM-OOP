#!/usr/bin/env python3

"""


bank_system.py — Simple OOP Banking System with a CLI and JSON persistence.

 

Run:

  python3 bank_system.py

"""

import json

import os

from dataclasses import dataclass

from typing import Dict, Optional, Any, List

 

# ---------- Data Access Layer ----------

class Database:

    """

    JSON-backed storage for customers and accounts.

    Structure:

    {

      "customers": { "<id>": { ... } },

      "accounts": { "<number>": { ... } },

      "meta": { "customer_seq": int, "account_seq": int }

    }

    """

    def __init__(self, path: str = "bank_data.json"):

        self.path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)

        self.data: Dict[str, Any] = {

            "customers": {},

            "accounts": {},

            "meta": {"customer_seq": 1, "account_seq": 100000}

        }

        self.load()

 

    def load(self) -> None:

        if os.path.exists(self.path):

            with open(self.path, "r", encoding="utf-8") as f:

                try:

                    self.data = json.load(f)

                except json.JSONDecodeError:

                    self.data = {

                        "customers": {},

                        "accounts": {},

                        "meta": {"customer_seq": 1, "account_seq": 100000}

                    }

        else:

            self.save()

 

    def save(self) -> None:

        with open(self.path, "w", encoding="utf-8") as f:

            json.dump(self.data, f, indent=2)

 

    def add_customer(self, first_name: str, last_name: str) -> Dict[str, Any]:

        cid = self.data["meta"]["customer_seq"]

        self.data["meta"]["customer_seq"] += 1

        customer = {"id": cid, "first_name": first_name, "last_name": last_name}

        self.data["customers"][str(cid)] = customer

        self.save()

        return customer

 

    def find_customer(self, cid: Optional[int] = None, first_name: Optional[str] = None, last_name: Optional[str] = None) -> Optional[Dict[str, Any]]:

        if cid is not None:

            return self.data["customers"].get(str(cid))

        if first_name and last_name:

            for customer in self.data["customers"].values():

                if customer["first_name"].lower() == first_name.lower() and customer["last_name"].lower() == last_name.lower():

                    return customer

        return None

 

    def list_accounts_for_customer(self, cid: int) -> List[Dict[str, Any]]:

        return [account for account in self.data["accounts"].values() if int(account["customer_id"]) == cid]

 

    def add_account(self, customer_id: int, account_type: str, opening_balance: float = 0.0) -> Dict[str, Any]:

        account_number = self.data["meta"]["account_seq"]

        self.data["meta"]["account_seq"] += 1

        account = {

            "number": account_number,

            "customer_id": customer_id,

            "type": account_type.lower(),

            "balance": round(opening_balance, 2)

        }

        self.data["accounts"][str(account_number)] = account

        self.save()

        return account

 

    def get_account(self, number: int) -> Optional[Dict[str, Any]]:

        return self.data["accounts"].get(str(number))

 

    def update_balance(self, number: int, balance: float) -> None:

        if str(number) in self.data["accounts"]:

            self.data["accounts"][str(number)]["balance"] = round(balance, 2)

            self.save()

 

# ---------- Domain Layer ----------

@dataclass

class Customer:

    id: int

    first_name: str

    last_name: str

 

    @property

    def full_name(self) -> str:

        return f"{self.first_name} {self.last_name}"

 

class BankAccount:

    def __init__(self, db: Database, account_record: Dict[str, Any], customer: Customer):

        self.db = db

        self.number = int(account_record["number"])

        self.customer = customer

        self.balance = float(account_record["balance"])

 

    @classmethod

    def open(cls, db: Database, customer: Customer, opening_balance: float = 0.0) -> "BankAccount":

        account_type = "checking" if cls is CheckingAccount else "savings"

        record = db.add_account(customer.id, account_type, opening_balance)

        return cls(db, record, customer)

 

    def deposit(self, amount: float) -> float:

        if amount <= 0:

            raise ValueError("Deposit amount must be positive.")

        self.balance = round(self.balance + amount, 2)

        self.db.update_balance(self.number, self.balance)

        return self.balance

 

    def withdraw(self, amount: float) -> float:

        if amount <= 0:

            raise ValueError("Withdrawal amount must be positive.")

        if amount > self.balance:

            raise ValueError("Insufficient funds.")

        self.balance = round(self.balance - amount, 2)

        self.db.update_balance(self.number, self.balance)

        return self.balance

 

    def info(self) -> Dict[str, Any]:

        return {

            "account_number": self.number,

            "type": type(self).__name__.replace("Account", ""),

            "customer": self.customer.full_name,

            "balance": round(self.balance, 2)

        }

 

class CheckingAccount(BankAccount):

    overdraft_limit: float = 100.0

 

    def withdraw(self, amount: float) -> float:

        if amount <= 0:

            raise ValueError("Withdrawal amount must be positive.")

        if self.balance - amount < -self.overdraft_limit:

            raise ValueError("Overdraft limit exceeded.")

        self.balance = round(self.balance - amount, 2)

        self.db.update_balance(self.number, self.balance)

        return self.balance

 

class SavingsAccount(BankAccount):

    def apply_interest(self, rate: float = 0.01) -> float:

        self.balance = round(self.balance * (1 + rate), 2)

        self.db.update_balance(self.number, self.balance)

        return self.balance

 

# ---------- Service Layer ----------

class BankingSystem:

    def __init__(self, db: Optional[Database] = None):

        self.db = db or Database()

 

    def _ensure_customer(self) -> Customer:

        first_name = input("First name: ").strip()

        last_name = input("Last name: ").strip()

        existing_customer = self.db.find_customer(first_name=first_name, last_name=last_name)

        if existing_customer:

            return Customer(id=existing_customer["id"], first_name=existing_customer["first_name"], last_name=existing_customer["last_name"])

        new_customer = self.db.add_customer(first_name, last_name)

        print(f"Created new customer #{new_customer['id']} for {first_name} {last_name}.")

        return Customer(id=new_customer["id"], first_name=new_customer["first_name"], last_name=new_customer["last_name"])

 

    def _load_account(self, number: int) -> Optional[BankAccount]:

        account_record = self.db.get_account(number)

        if not account_record:

            return None

        customer_record = self.db.find_customer(cid=account_record["customer_id"])

        customer = Customer(id=customer_record["id"], first_name=customer_record["first_name"], last_name=customer_record["last_name"])

        if account_record["type"] == "checking":

            return CheckingAccount(self.db, account_record, customer)

        return SavingsAccount(self.db, account_record, customer)

 

    def _get_or_create_account(self) -> BankAccount:

        account_number = input("Enter account number (or leave blank to create): ").strip()

        if account_number:

            account = self._load_account(int(account_number))

            if account:

                return account

            print("Account not found. Creating a new one.")

        customer = self._ensure_customer()

        account_type = self._ask_account_type()

        opening_balance = float(input("Opening deposit (default 0): ") or "0")

        if account_type == "checking":

            account = CheckingAccount.open(self.db, customer, opening_balance)

        else:

            account = SavingsAccount.open(self.db, customer, opening_balance)

        print(f"Created {account_type} account #{account.number} for {customer.full_name} with balance {account.balance:.2f}")

        return account

 

    def _ask_account_type(self) -> str:

        while True:

            account_type = input("Account type? [checking/savings]: ").strip().lower()

            if account_type in {"checking", "savings"}:

                return account_type

            print("Please type 'checking' or 'savings'.")

 

    def open_account(self) -> None:

        customer = self._ensure_customer()

        account_type = self._ask_account_type()

        opening_balance = float(input("Opening deposit (default 0): ") or "0")

        if account_type == "checking":

            account = CheckingAccount.open(self.db, customer, opening_balance)

        else:

            account = SavingsAccount.open(self.db, customer, opening_balance)

        print(f"Account created: {account.info()}")

 

    def handle_deposit(self) -> None:

        account = self._get_or_create_account()

        deposit_amount = float(input("Deposit amount: "))

        new_balance = account.deposit(deposit_amount)

        print(f"New balance: {new_balance:.2f}")

 

    def handle_withdraw(self) -> None:

        account = self._get_or_create_account()

        withdrawal_amount = float(input("Withdrawal amount: "))

        try:

            new_balance = account.withdraw(withdrawal_amount)

            print(f"New balance: {new_balance:.2f}")

        except ValueError as e:

            print(f"Error: {e}")

 

    def handle_balance(self) -> None:

        account_number = input("Account number (leave blank to choose/create): ").strip()

        if not account_number:

            account = self._get_or_create_account()

        else:

            account = self._load_account(int(account_number))

            if not account:

                print("Account not found. Creating a new one.")

                account = self._get_or_create_account()

        account_info = account.info()

        print(f"Account #{account_info['account_number']} ({account_info['type']}) — {account_info['customer']}: balance {account_info['balance']:.2f}")

 

    def list_accounts(self) -> None:

        customer = self._ensure_customer()

        accounts = self.db.list_accounts_for_customer(customer.id)

        if not accounts:

            print("This customer has no accounts yet.")

            return

        for account in accounts:

            print(f"- #{account['number']} [{account['type']}] balance={account['balance']:.2f}")

 

    def _parse_command(self, text: str) -> Optional[str]:

        text = text.strip().lower()

        if any(word in text for word in ["open", "create"]):

            return "open"

        if "deposit" in text:

            return "deposit"

        if any(word in text for word in ["withdraw", "take out", "remove"]):

            return "withdraw"

        if any(word in text for word in ["balance", "check", "see my balance", "how much"]):

            return "balance"

        if any(word in text for word in ["list", "my accounts", "show accounts"]):

            return "list"

        if any(word in text for word in ["quit", "exit"]):

            return "quit"

        return None

 

    def run_cli(self) -> None:

        print("Welcome to the Python OOP Banking System!")

        print("You can type natural language (e.g., 'check my balance', 'deposit 50') or use the menu.\n")

        while True:

            print("\n=== Menu ===")

            print("1) Open account")

            print("2) Deposit")

            print("3) Withdraw")

            print("4) Check balance")

            print("5) List my accounts")

            print("6) Quit")

 

            user_input = input("\nType a command or choose [1-6]: ").strip()

            command = self._parse_command(user_input)

            if command is None:

                if user_input in {"1", "2", "3", "4", "5", "6"}:

                    command = {"1": "open", "2": "deposit", "3": "withdraw", "4": "balance", "5": "list", "6": "quit"}[user_input]

                else:

                    print("Sorry, I didn't understand. Try 'deposit', 'withdraw', 'open', 'balance', or pick a number.")

                    continue

 

            if command == "open":

                self.open_account()

            elif command == "deposit":

                self.handle_deposit()

            elif command == "withdraw":

                self.handle_withdraw()

            elif command == "balance":

                self.handle_balance()

            elif command == "list":

                self.list_accounts()

            elif command == "quit":

                print("Goodbye!")

                break

 

def main():

    BankingSystem().run_cli()

 

if __name__ == "__main__":

    main()