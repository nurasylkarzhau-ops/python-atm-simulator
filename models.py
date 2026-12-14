"""Account model for an educational ATM simulator."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import hmac
import secrets


def hash_pin(pin: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac('sha256', pin.encode(), bytes.fromhex(salt), 200_000).hex()


@dataclass
class Client:
    client_id: int
    name: str
    salt: str
    pin_hash: str
    balance: int = 0
    failed_attempts: int = 0
    transactions: list = field(default_factory=list)

    @classmethod
    def create(cls, client_id: int, name: str, pin: str):
        if client_id <= 0 or not name.strip():
            raise ValueError('Enter a positive ID and a non-empty name.')
        if len(pin) != 4 or not pin.isascii() or not pin.isdigit():
            raise ValueError('PIN must contain exactly four digits.')
        salt = secrets.token_hex(16)
        return cls(client_id, name.strip(), salt, hash_pin(pin, salt))

    @property
    def locked(self) -> bool:
        return self.failed_attempts >= 3

    def check_pin(self, pin: str) -> bool:
        if self.locked:
            return False
        if hmac.compare_digest(self.pin_hash, hash_pin(pin, self.salt)):
            self.failed_attempts = 0
            return True
        self.failed_attempts += 1
        return False

    def _record(self, kind: str, amount: int) -> None:
        self.transactions.append({'type': kind, 'amount': amount,
                                  'balance': self.balance,
                                  'timestamp': datetime.now(timezone.utc).isoformat(timespec='seconds')})

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError('Amount must be positive.')
        self.balance += amount
        self._record('Deposit', amount)

    def withdraw(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError('Amount must be positive.')
        if amount > 500:
            raise ValueError('Withdrawal limit is 500 per transaction.')
        if amount > self.balance:
            raise ValueError('Insufficient funds.')
        self.balance -= amount
        self._record('Withdrawal', amount)

    def edit_name(self, name: str) -> None:
        if not name.strip():
            raise ValueError('Name cannot be empty.')
        self.name = name.strip()
