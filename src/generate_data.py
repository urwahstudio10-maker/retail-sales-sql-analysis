"""Generate a synthetic retail sales database (star schema) as CSV files.

Tables: stores, products, customers, orders, order_items
Period: Jan 2024 - Dec 2025
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(7)
OUT = Path(__file__).resolve().parents[1] / "data"


def main() -> None:
    OUT.mkdir(exist_ok=True)

    stores = pd.DataFrame({
        "store_id": range(1, 9),
        "store_name": ["Centaurus Mall", "F-7 Markaz", "Packages Mall", "Emporium Mall",
                       "Dolmen Clifton", "Lucky One Mall", "Safa Gold Mall", "Online Store"],
        "city": ["Islamabad", "Islamabad", "Lahore", "Lahore", "Karachi", "Karachi", "Rawalpindi", "Online"],
        "opened_on": ["2019-03-01", "2020-06-15", "2018-09-01", "2021-01-10",
                      "2019-11-20", "2022-04-01", "2023-02-15", "2020-01-01"],
    })

    cats = {
        "Electronics": [("Wireless Earbuds", 6500), ("Smart Watch", 12000), ("Power Bank 20k", 4500),
                        ("Bluetooth Speaker", 8500), ("USB-C Charger", 2200)],
        "Apparel": [("Cotton Kurta", 3500), ("Denim Jeans", 4200), ("Sneakers", 7800),
                    ("Winter Jacket", 9500), ("Polo Shirt", 2600)],
        "Home": [("Bedsheet Set", 5200), ("Ceramic Dinner Set", 11000), ("Table Lamp", 3900),
                 ("Wall Clock", 2800), ("Cushion Pack", 2400)],
        "Beauty": [("Perfume 100ml", 6200), ("Skincare Kit", 4800), ("Hair Dryer", 5600),
                   ("Lipstick Set", 2100), ("Beard Trimmer", 3900)],
    }
    rows = []
    pid = 1
    for cat, items in cats.items():
        for name, price in items:
            rows.append({"product_id": pid, "product_name": name, "category": cat,
                         "unit_price": price, "unit_cost": round(price * RNG.uniform(0.45, 0.7))})
            pid += 1
    products = pd.DataFrame(rows)

    n_cust = 3000
    customers = pd.DataFrame({
        "customer_id": range(1, n_cust + 1),
        "gender": RNG.choice(["F", "M"], n_cust),
        "age_group": RNG.choice(["18-24", "25-34", "35-44", "45-54", "55+"], n_cust, p=[.2, .35, .25, .12, .08]),
        "signup_date": pd.to_datetime("2023-01-01") + pd.to_timedelta(RNG.integers(0, 1000, n_cust), unit="D"),
    })

    # Orders with seasonality (Ramadan/Eid spikes, 11.11 & year-end sales)
    days = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    weight = np.ones(len(days))
    for start, end, w in [("2024-03-20", "2024-04-10", 2.2), ("2025-03-10", "2025-03-31", 2.3),
                          ("2024-11-08", "2024-11-14", 2.0), ("2025-11-08", "2025-11-14", 2.2),
                          ("2024-12-15", "2024-12-31", 1.6), ("2025-12-15", "2025-12-31", 1.7)]:
        weight[(days >= start) & (days <= end)] = w
    weight *= np.linspace(1, 1.35, len(days))  # business growth
    n_orders = 18000
    order_days = RNG.choice(days, n_orders, p=weight / weight.sum())
    orders = pd.DataFrame({
        "order_id": range(100001, 100001 + n_orders),
        "order_date": pd.to_datetime(order_days).date,
        "customer_id": RNG.integers(1, n_cust + 1, n_orders),
        "store_id": RNG.choice(stores["store_id"], n_orders, p=[.14, .09, .15, .11, .15, .10, .08, .18]),
        "payment_method": RNG.choice(["Card", "Cash", "Wallet"], n_orders, p=[.45, .35, .20]),
    }).sort_values("order_date").reset_index(drop=True)
    orders["order_id"] = range(100001, 100001 + n_orders)

    items = []
    for oid in orders["order_id"]:
        for p in RNG.choice(products["product_id"], RNG.integers(1, 4), replace=False):
            items.append((oid, int(p), int(RNG.integers(1, 4)), float(RNG.choice([0, 0, 0, .1, .15, .2]))))
    order_items = pd.DataFrame(items, columns=["order_id", "product_id", "quantity", "discount"])

    for name, df in [("stores", stores), ("products", products), ("customers", customers),
                     ("orders", orders), ("order_items", order_items)]:
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"{name:<12} {len(df):>6,} rows")


if __name__ == "__main__":
    main()
