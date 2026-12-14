# Python ATM Simulator

A command-line ATM simulator built with Python and object-oriented programming. This educational project demonstrates account management, authentication, transaction validation, and local data persistence.

## Features

- Client registration and PIN authentication
- Deposits, withdrawals, and balance inquiries
- Withdrawal limit of 500 units per transaction
- Transaction history and name changes
- Salted PBKDF2 PIN hashing and hidden PIN input
- Persistent account lock after three consecutive failed attempts
- JSON storage and automated unit tests

## Requirements

Python 3.10 or newer. No external libraries are required.

## Getting started

```bash
git clone https://github.com/YOUR_USERNAME/python-atm-simulator.git
cd python-atm-simulator
python3 main.py
```

Choose **Register** to create an account, then log in with your ID and PIN. The application creates `clients.json` automatically. On Windows, use `python main.py` if needed.

## Tests

```bash
python3 -m unittest -v
```

## Project structure

```text
main.py      CLI and ATM class
models.py    Client class and account operations
storage.py   JSON persistence
tests.py     Unit tests
```

## Limitations

This is a local, single-user educational simulation, not a production banking system. Amounts are integer units. The JSON file is not encrypted and can be edited by anyone with local file access. Four-digit PINs have low entropy even when hashed. Locked accounts have no recovery flow; to reset the entire demo, stop the app and remove `clients.json` (this deletes all accounts and transaction history). Do not use real banking information.
