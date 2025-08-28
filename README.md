# Banking System (Python OOP Mini-Project)

A simple banking system to practice **OOP, basic persistence (SQLite), and UML**.  
The project models **Customers**, **Accounts** (Checking & Savings), and a light **Database** layer.  
It includes a CLI so you can open accounts, deposit, withdraw, and list accounts.

---

## Features
- 🧑‍💼 Create customers
- 🏦 Open **Checking** or **Savings** accounts
- 💸 Deposit & withdraw (with overdraft rules for Checking)
- 📈 Accrue interest for Savings
- 🔎 List a customer’s accounts
- 💾 SQLite persistence (`bank.db`)

---

## UML (Mermaid)
```mermaid
classDiagram
    class Customer{
      +id: int
      +first_name: str
      +last_name: str
      +email: str
      +isNew(): bool
    }

    class BankAccount{
      +account_id: int
      +customer_id: int
      +balance: float
      +deposit(amount: float)
      +withdraw(amount: float)
    }

    class CheckingAccount{
      +overdraft_limit: float
    }

    class SavingsAccount{
      +interest_rate: float
      +accrue_interest()
    }

    class Database{
      +addCustomer(...)
      +findCustomerByEmail(email)
      +addAccount(...)
      +findAccountById(id)
      +updateBalance(id, newBalance)
      +getAccountsForCustomer(customer_id)
    }

    BankAccount <|-- CheckingAccount
    BankAccount <|-- SavingsAccount
    Customer "1" -- "many" BankAccount : owns


