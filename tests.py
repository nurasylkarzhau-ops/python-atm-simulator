import tempfile
import unittest
from pathlib import Path
from models import Client
from storage import Storage
from main import ATM


class ATMTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.storage = Storage(Path(self.directory.name) / 'clients.json')
        self.atm = ATM(self.storage)
        self.client = Client.create(1, 'Demo', '0123')
        self.atm.add_client(self.client)

    def test_deposit(self):
        self.client.deposit(1000)
        self.assertEqual(self.client.balance, 1000)
        self.assertEqual(len(self.client.transactions), 1)

    def test_withdraw(self):
        self.client.deposit(1000)
        self.client.withdraw(500)
        self.assertEqual(self.client.balance, 500)

    def test_invalid_amounts(self):
        for amount in (0, -10):
            with self.assertRaises(ValueError):
                self.client.deposit(amount)
            with self.assertRaises(ValueError):
                self.client.withdraw(amount)

    def test_withdrawal_limits(self):
        with self.assertRaises(ValueError):
            self.client.withdraw(1)
        self.client.deposit(1000)
        with self.assertRaises(ValueError):
            self.client.withdraw(501)
        self.assertEqual(self.client.balance, 1000)

    def test_login(self):
        self.assertIsNone(self.atm.authenticate(1, '9999'))
        self.assertEqual(self.atm.authenticate(1, '0123'), self.client)
        self.assertEqual(self.client.failed_attempts, 0)

    def test_persistent_lock(self):
        for _ in range(3):
            self.assertIsNone(self.atm.authenticate(1, '9999'))
        self.assertIsNone(ATM(self.storage).authenticate(1, '0123'))

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            self.atm.add_client(self.client)

    def test_persistence(self):
        self.client.deposit(200)
        self.client.edit_name('New name')
        self.atm.save()
        saved = ATM(self.storage).clients[1]
        self.assertEqual((saved.balance, saved.name, len(saved.transactions)), (200, 'New name', 1))
        self.assertNotEqual(saved.pin_hash, '0123')

    def test_registration_validation(self):
        with self.assertRaises(ValueError):
            Client.create(2, 'Demo', '123')
        with self.assertRaises(ValueError):
            Client.create(2, '', '1234')


if __name__ == '__main__':
    unittest.main()
