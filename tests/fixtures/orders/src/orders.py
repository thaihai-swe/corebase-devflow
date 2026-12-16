"""SQLite fixture. Each function owns its transaction."""
import sqlite3


def database():
    db = sqlite3.connect(':memory:')
    db.executescript('''
        CREATE TABLE stock (sku TEXT PRIMARY KEY, available INTEGER NOT NULL CHECK(available >= 0));
        INSERT INTO stock VALUES ('book', 10);
        CREATE TABLE orders (id INTEGER PRIMARY KEY, sku TEXT NOT NULL, qty INTEGER NOT NULL CHECK(qty > 0),
                             paid INTEGER NOT NULL, state TEXT NOT NULL);
        CREATE TABLE refunds (order_id INTEGER PRIMARY KEY);
        CREATE TABLE events (order_id INTEGER PRIMARY KEY, kind TEXT NOT NULL);
    ''')
    return db


def reserve(db, sku, qty, paid):
    if type(qty) is not int or qty <= 0:
        raise ValueError('Expected a positive integer quantity')
    with db:
        changed = db.execute('UPDATE stock SET available=available-? WHERE sku=? AND available>=?', (qty, sku, qty))
        if not changed.rowcount:
            raise ValueError('Insufficient stock')
        return db.execute("INSERT INTO orders(sku, qty, paid, state) VALUES (?, ?, ?, 'reserved')",
                          (sku, qty, paid)).lastrowid


def cancel(db, order_id):
    with db:
        changed = db.execute("UPDATE orders SET state='cancelled' WHERE id=? AND state='reserved'", (order_id,))
        if not changed.rowcount:
            return False
        sku, qty, paid = db.execute('SELECT sku, qty, paid FROM orders WHERE id=?', (order_id,)).fetchone()
        db.execute('UPDATE stock SET available=available+? WHERE sku=?', (qty, sku))
        if paid:
            db.execute('INSERT INTO refunds VALUES (?)', (order_id,))
        db.execute("INSERT INTO events VALUES (?, 'cancelled')", (order_id,))
        return True
