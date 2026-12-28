from datetime import datetime
from database import connect

def alerts():
    conn = connect()
    cur = conn.cursor()

    alert_count = 0

    try:
        cur.execute(
            "SELECT DISTINCT product_id FROM price_history"
        )

        product_list = cur.fetchall()

        for item in product_list:
            product_id = item["product_id"]

            cur.execute(
                """SELECT id, price
                FROM price_history
                WHERE product_id = %s
                ORDER BY checked_at DESC, id DESC
                LIMIT 2""",
                (product_id,)
            )

            prices = cur.fetchall()

            if len(prices) < 2:
                continue

            current = prices[0]
            previous = prices[1]

            new_price = float(current["price"])
            old_price = float(previous["price"])

            if old_price == 0:
                continue

            change_pct = (
                (new_price - old_price) / old_price
            ) * 100

            if abs(change_pct) >= 5:
                cur.execute(
                    """INSERT INTO ALERTS
                    (PRODUCT_ID, OLD_PRICE, NEW_PRICE,
                    CHANGE_PCT, CREATED_AT,
                    PREVIOUS_HISTORY_ID, CURRENT_HISTORY_ID)
                    VALUES (%s, %s, %s, %s, NOW(), %s, %s)""",

                    (
                        product_id,
                        old_price,
                        new_price,
                        round(change_pct, 2),
                        previous["id"],
                        current["id"]
                    )
                )

                alert_count += cur.rowcount

        conn.commit()

        print(f"{alert_count} New alerts generated!")

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    alerts()

