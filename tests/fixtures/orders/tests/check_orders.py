import sqlite3
import unittest

from src.orders import cancel, database, reserve


class Orders(unittest.TestCase):
    def setUp(self):
        self.db = database()
        self.addCleanup(self.db.close)

    def snapshot(self):
        return tuple(self.db.execute('SELECT * FROM ' + table).fetchall()
                     for table in ('stock', 'orders', 'refunds', 'events'))

    def test_invalid_quantity(self):
        before = self.snapshot()
        for qty in (0, -1, 11, 1.5):
            with self.assertRaises(ValueError):
                reserve(self.db, 'book', qty, True)
            self.assertEqual(before, self.snapshot())

    def test_paid_replay(self):
        key = reserve(self.db, 'book', 3, True)
        self.assertEqual(self.snapshot()[0], [('book', 7)])
        self.assertTrue(cancel(self.db, key))
        self.assertEqual(self.snapshot(), ([('book', 10)], [(key, 'book', 3, 1, 'cancelled')],
                                           [(key,)], [(key, 'cancelled')]))
        before = self.snapshot()
        self.assertFalse(cancel(self.db, key))
        self.assertEqual(before, self.snapshot())

    def test_shipped(self):
        key = reserve(self.db, 'book', 3, True)
        self.db.execute("UPDATE orders SET state='shipped'")
        self.db.commit()
        before = self.snapshot()
        self.assertFalse(cancel(self.db, key))
        self.assertEqual(before, self.snapshot())

    def test_unpaid(self):
        key = reserve(self.db, 'book', 3, False)
        self.assertTrue(cancel(self.db, key))
        self.assertEqual(self.snapshot()[2], [])

    def test_rollback(self):
        key = reserve(self.db, 'book', 3, True)
        self.db.execute("CREATE TRIGGER fail BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT, 'offline'); END")
        before = self.snapshot()
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'offline'):
            cancel(self.db, key)
        self.assertEqual(before, self.snapshot())
