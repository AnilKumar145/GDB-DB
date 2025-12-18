#!/usr/bin/env python
"""Check if PIN values are stored in database."""

import psycopg2

conn = psycopg2.connect('dbname=F1GDB user=postgres password=anil host=localhost')
cur = conn.cursor()

print("=" * 70)
print("CHECKING PIN VALUES IN DATABASE")
print("=" * 70)

cur.execute('SELECT id, owner, account_no, pin FROM accounts ORDER BY id LIMIT 10')
rows = cur.fetchall()

print(f"\nFound {len(rows)} accounts:\n")
print(f"{'ID':<5} {'Owner':<15} {'Account#':<12} {'PIN':<10}")
print("-" * 70)

for row in rows:
    acc_id, owner, account_no, pin = row
    pin_display = f'"{pin}"' if pin else 'EMPTY'
    print(f"{acc_id:<5} {owner:<15} {account_no:<12} {pin_display:<10}")

conn.close()
print("\n✓ Database query completed\n")
