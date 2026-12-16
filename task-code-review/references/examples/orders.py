"""Synthetic order review fixture before the fix. Prices are whole units."""


def read_order(db, order_id):
    return db.execute(
        "SELECT unit_price, total FROM orders WHERE id = ?", (order_id,)
    ).fetchone()


def refresh_total(db, order_id):
    units, price = db.execute(
        "SELECT units, unit_price FROM orders WHERE id = ?", (order_id,)
    ).fetchone()
    with db:
        db.execute("UPDATE orders SET total = ? WHERE id = ?", (units * price, order_id))


def change_price(db, order_id, price):
    with db:
        db.execute(
            "UPDATE orders SET unit_price = ?, total = units * ? WHERE id = ?",
            (price, price, order_id),
        )
