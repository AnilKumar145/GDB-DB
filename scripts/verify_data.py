#!/usr/bin/env python
"""Verify that data has been stored in the database."""

import psycopg2

def verify_database():
    """Query all tables and display results."""
    conn = psycopg2.connect('postgresql://postgres:anil@localhost:5432/F1GDB')
    cur = conn.cursor()
    
    print("\n" + "="*80)
    print("DATABASE VERIFICATION - GDB BANKING APPLICATION")
    print("="*80)
    
    # Check users
    print("\n[USERS TABLE]")
    cur.execute('SELECT id, username, full_name, is_active FROM users ORDER BY id;')
    users = cur.fetchall()
    print(f"Total users: {len(users)}")
    for row in users:
        print(f"  ID: {row[0]:<3} | Username: {row[1]:<10} | Name: {row[2]:<20} | Active: {row[3]}")
    
    # Check accounts
    print("\n[ACCOUNTS TABLE]")
    cur.execute('SELECT id, account_no, owner, account_type, balance, privilege FROM accounts ORDER BY id;')
    accounts = cur.fetchall()
    print(f"Total accounts: {len(accounts)}")
    for row in accounts:
        print(f"  ID: {row[0]:<3} | Acct#: {row[1]:<6} | Owner: {row[2]:<10} | Type: {row[3]:<16} | Balance: ${row[4]:>10,.2f} | Priv: {row[5]}")
    
    # Check transactions
    print("\n[TRANSACTIONS TABLE]")
    cur.execute('SELECT id, transaction_date, from_account, to_account, amount, transaction_type, status FROM transactions ORDER BY id;')
    transactions = cur.fetchall()
    print(f"Total transactions: {len(transactions)}")
    if transactions:
        for row in transactions:
            from_acct = str(row[2]) if row[2] else "---"
            to_acct = str(row[3]) if row[3] else "---"
            print(f"  ID: {row[0]:<3} | Date: {row[1]} | From: {from_acct:<6} | To: {to_acct:<6} | Amount: ${row[4]:>10,.2f} | Type: {row[5]:<12} | Status: {row[6]}")
    
    # Check transaction logs
    print("\n[TRANSACTION LOGS TABLE]")
    cur.execute('SELECT id, transaction_id, account_id, amount, transaction_type FROM transaction_logs ORDER BY id;')
    logs = cur.fetchall()
    print(f"Total logs: {len(logs)}")
    if logs:
        for row in logs:
            print(f"  ID: {row[0]:<3} | TxID: {row[1]:<3} | AcctID: {row[2]:<6} | Amount: ${row[3]:>10,.2f} | Type: {row[4]}")
    
    cur.close()
    conn.close()
    
    print("\n" + "="*80)
    print("SUMMARY:")
    print(f"  Users stored: {len(users)}")
    print(f"  Accounts stored: {len(accounts)}")
    print(f"  Transactions stored: {len(transactions)}")
    print(f"  Transaction logs stored: {len(logs)}")
    print("="*80 + "\n")

if __name__ == "__main__":
    verify_database()
