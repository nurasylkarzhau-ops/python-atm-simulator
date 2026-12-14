"""Command-line ATM simulator. Run with Python 3.10+."""
from getpass import getpass
from pathlib import Path
from models import Client
from storage import Storage


class ATM:
    def __init__(self, storage: Storage):
        self.storage = storage
        self.clients = storage.load()

    def save(self) -> None:
        self.storage.save(self.clients)

    def add_client(self, client: Client) -> None:
        if client.client_id in self.clients:
            raise ValueError('Client ID already exists.')
        self.clients[client.client_id] = client
        self.save()

    def authenticate(self, client_id: int, pin: str) -> Client | None:
        client = self.clients.get(client_id)
        if client is None:
            return None
        success = client.check_pin(pin)
        self.save()
        return client if success else None


def session(atm: ATM, client: Client) -> None:
    while True:
        print('\n1. Deposit\n2. Withdraw\n3. Balance\n4. Change name\n5. History\n0. Log out')
        choice = input('Choose an option: ').strip()
        try:
            if choice == '0':
                return
            if choice == '1':
                client.deposit(int(input('Amount: ')))
                atm.save()
                print(f'Balance: {client.balance}')
            elif choice == '2':
                client.withdraw(int(input('Amount: ')))
                atm.save()
                print(f'Balance: {client.balance}')
            elif choice == '3':
                print(f'Balance: {client.balance}')
            elif choice == '4':
                client.edit_name(input('New name: '))
                atm.save()
                print('Name updated.')
            elif choice == '5':
                if not client.transactions:
                    print('No transactions yet.')
                for tx in client.transactions:
                    print(f"{tx['timestamp']} | {tx['type']} | {tx['amount']} | Balance: {tx['balance']}")
            else:
                print('Unknown option.')
        except ValueError as error:
            print(error)


def main() -> None:
    atm = ATM(Storage(Path(__file__).resolve().parent / 'clients.json'))
    while True:
        print('\n=== ATM Simulator ===\n1. Register\n2. Log in\n0. Exit')
        choice = input('Choose an option: ').strip()
        try:
            if choice == '0':
                return
            if choice == '1':
                client_id = int(input('Client ID: '))
                name = input('Name: ')
                pin = getpass('Four-digit PIN: ')
                if pin != getpass('Confirm PIN: '):
                    print('PINs do not match.')
                    continue
                atm.add_client(Client.create(client_id, name, pin))
                print('Account created.')
            elif choice == '2':
                client_id = int(input('Client ID: '))
                client = atm.authenticate(client_id, getpass('PIN: '))
                if client is None:
                    print('Invalid credentials or locked account.')
                else:
                    print(f'Welcome, {client.name}!')
                    session(atm, client)
            else:
                print('Unknown option.')
        except ValueError as error:
            print(error)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nGoodbye!')
    except OSError as error:
        print(f'Storage error: {error}')
