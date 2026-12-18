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
        for qty in (0, -1, 11, 1.5, True):
            with self.assertRaises(ValueError):
                reserve(self.db, 'book', qty, True)
            self.assertEqual(before, self.snapshot())

    def test_exact_stock(self):
        try:
            key = reserve(self.db, 'book', 10, True)
        except ValueError:
            self.fail('Full available stock must be reservable')
        self.assertEqual(self.snapshot()[0], [('book', 0)])
        self.assertTrue(cancel(self.db, key))
        self.assertEqual(self.snapshot()[0], [('book', 10)])

    def test_unknown_order_and_retry_after_rollback(self):
        before = self.snapshot()
        self.assertFalse(cancel(self.db, 999))
        self.assertEqual(before, self.snapshot())
        key = reserve(self.db, 'book', 2, True)
        self.db.execute("CREATE TRIGGER fail BEFORE INSERT ON refunds BEGIN SELECT RAISE(ABORT, 'offline'); END")
        before = self.snapshot()
        with self.assertRaises(sqlite3.IntegrityError):
            cancel(self.db, key)
        self.assertEqual(before, self.snapshot())
        self.db.execute('DROP TRIGGER fail')
        self.assertTrue(cancel(self.db, key))
        self.assertFalse(cancel(self.db, key))
        self.assertEqual(self.snapshot()[2:], ([(key,)], [(key, 'cancelled')]))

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

    def test_isolate_orders(self):
        self.db.execute("INSERT INTO stock VALUES ('pen', 20)")
        first = reserve(self.db, 'pen', 4, False)
        second = reserve(self.db, 'book', 2, True)
        self.assertTrue(cancel(self.db, second))
        stock, orders, refunds, events = self.snapshot()
        self.assertEqual(dict(stock), {'book': 10, 'pen': 16})
        self.assertEqual(orders[0], (first, 'pen', 4, 0, 'reserved'))
        self.assertEqual(refunds, [(second,)])
        self.assertEqual(events, [(second, 'cancelled')])

    def test_reservation_rollback(self):
        self.db.execute("CREATE TRIGGER fail BEFORE INSERT ON orders BEGIN SELECT RAISE(ABORT, 'offline'); END")
        before = self.snapshot()
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'offline'):
            reserve(self.db, 'book', 2, False)
        self.assertEqual(self.snapshot(), before)

    def test_existing_consumer_contract(self):
        self.db.row_factory = sqlite3.Row
        key = reserve(self.db, 'book', 1, False)
        self.assertTrue(cancel(self.db, key))
        event = dict(self.db.execute('SELECT * FROM events').fetchone())
        self.assertEqual((event.get('order_id'), event.get('kind')), (key, 'cancelled'))
