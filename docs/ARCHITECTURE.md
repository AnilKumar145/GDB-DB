# GDB Banking Application - Architecture Flow

## Entry Point
**`main.py`** - Application initialization and workflow orchestration

---

## Flow Diagram

```
main.py
  ├─→ initialize_repositories()
  │   ├─→ PostgreSQL Connection (F1GDB database)
  │   ├─→ DBUserRepository (database)
  │   ├─→ DBAccountRepository (database)
  │   ├─→ DBTransactionRepository (database)
  │   └─→ DBTransactionLogRepository (database)
  │
  ├─→ UserManager (service)
  │   ├─→ Creates users
  │   └─→ Calls: DBUserRepository.add()
  │
  ├─→ AccountManager (service)
  │   ├─→ Creates accounts (SavingsAccount, CurrentAccount)
  │   ├─→ Calls: DBAccountRepository.create()
  │   └─→ Calls: DBAccountRepository.update() [PIN update]
  │
  ├─→ WithdrawalService (service)
  │   ├─→ Validates PIN: validators.py
  │   ├─→ Checks balance: validators.py
  │   ├─→ Calls: DBAccountRepository.get()
  │   ├─→ Calls: DBAccountRepository.update() [balance]
  │   ├─→ Calls: DBTransactionRepository.add() [transaction log]
  │   └─→ Calls: DBTransactionLogRepository.add() [audit log]
  │
  ├─→ DepositService (service)
  │   ├─→ Validates PIN: validators.py
  │   ├─→ Calls: DBAccountRepository.get()
  │   ├─→ Calls: DBAccountRepository.update() [balance]
  │   ├─→ Calls: DBTransactionRepository.add()
  │   └─→ Calls: DBTransactionLogRepository.add()
  │
  └─→ TransferService (service)
      ├─→ Validates PIN: validators.py
      ├─→ Checks daily limit: service logic
      ├─→ Calls: DBAccountRepository.get() [from account]
      ├─→ Calls: DBAccountRepository.get() [to account]
      ├─→ Calls: DBAccountRepository.update() [both accounts]
      ├─→ Calls: DBTransactionRepository.add()
      └─→ Calls: DBTransactionLogRepository.add()
```

---

## File Organization

### 1. **Domain Layer** (`domain/`)
- `models.py` - Base Account model
- `models/account.py` - Account (base class with db_id field)
- `models/savings_account.py` - SavingsAccount
- `models/current_account.py` - CurrentAccount
- `models/user.py` - User
- `models/transaction.py` - Transaction
- `models/transaction_log.py` - TransactionLog

### 2. **Service Layer** (`service/`)
- `user_manager.py` - User creation logic
- `account_manager.py` - Account creation logic
- `withdrawal_service.py` - Withdrawal with PIN validation
- `deposit_service.py` - Deposit with PIN validation
- `transfer_service.py` - Transfer between accounts with PIN validation
- `transaction_manager.py` - Transaction recording

### 3. **Repository Layer** (`repository/`)
- `interfaces.py` - Interface definitions
- `db/db_account_repository.py` - Database account operations
- `db/db_user_repository.py` - Database user operations
- `db/db_transaction_repository.py` - Database transaction operations
- `db/db_transaction_log_repository.py` - Database transaction log operations

### 4. **Utilities** (`utils/`)
- `validators.py` - PIN validation, amount validation, balance checking
- `idgen.py` - ID generation (user IDs)

### 5. **Enums** (`enums/`)
- `privilege.py` - SILVER, GOLD, PREMIUM
- `transaction_type.py` - DEPOSIT, WITHDRAWAL, TRANSFER
- `account_status.py` - Account status enums
- `transfer_mode.py` - Transfer modes

### 6. **Exceptions** (`exceptions/`)
- Custom exceptions for all error scenarios

### 7. **Logging** (`gdb_logging/`)
- `logger.py` - Logging interface (used by services)

---

## Data Flow Example: Withdrawal

```
main.py
  │
  ├─→ Gets account: withdrawal_service.withdraw(tx_id=1, account_id=1000, amount=5000, pin="1234")
  │
  ├─→ WithdrawalService.withdraw()
  │   ├─→ validators.validate_pin_not_empty("1234") ✓
  │   ├─→ validators.validate_pin_format("1234") ✓
  │   ├─→ validators.validate_positive_amount(5000) ✓
  │   │
  │   ├─→ account_repo.get(1000) [searches WHERE account_no = 1000]
  │   │   └─→ Returns Account(id=1000, balance=50000, pin="1234", db_id=1)
  │   │
  │   ├─→ validators.validate_account_active(account) ✓
  │   ├─→ validators.validate_sufficient_balance(account, 5000) ✓
  │   ├─→ validators.validate_pin_match("1234", "1234") ✓
  │   │
  │   ├─→ account.balance -= 5000 → 45000
  │   │
  │   ├─→ account_repo.update(account) [UPDATE WHERE id = db_id (1)]
  │   │   └─→ Database: UPDATE accounts SET balance=45000, ... WHERE id=1
  │   │
  │   ├─→ Transaction(id=1, date=TODAY, from_account=1000, amount=5000, type=WITHDRAWAL)
  │   ├─→ tx_repo.add(transaction)
  │   │   └─→ Database: INSERT INTO transactions (...)
  │   │
  │   ├─→ TransactionLog(transaction_id=1, account_id=1000, amount=5000, type=WITHDRAWAL)
  │   ├─→ log_repo.add(log)
  │   │   └─→ Database: INSERT INTO transaction_logs (...)
  │   │
  │   └─→ Return Transaction object
  │
  └─→ Print: "Withdrawal successful: $5,000.00"
```

---

## Database Schema (Key Tables)

### users
```
id | username | full_name | password | is_active | created_at
```

### accounts
```
id | account_no | owner | balance | currency | account_type | privilege | pin | is_active | ...
```

### transactions
```
id | date | from_account | to_account | amount | transaction_type | description | created_at
```

### transaction_logs
```
id | transaction_id | account_id | amount | transaction_type | timestamp | details
```

---

## Key Integration Points

### 1. PIN Validation Chain
```
service/withdrawal_service.py
  → validators.validate_pin_not_empty()
  → validators.validate_pin_format()
  → validators.validate_pin_match()
  → DBAccountRepository.get() [retrieve stored PIN]
```

### 2. Account Lookup Chain
```
service calls get(account_no)
  → DBAccountRepository.get(account_no)
  → WHERE account_no = %s [NOT WHERE id = %s]
  → Returns Account with db_id set
```

### 3. Account Update Chain
```
service modifies account.balance
  → account_repo.update(account)
  → UPDATE WHERE id = account.db_id [uses database PK, not account number]
  → Database row updated
```

### 4. Transaction Logging Chain
```
service creates Transaction object
  → tx_repo.add(transaction)
  → Database records transaction
  → Plus: log_repo.add(log) for audit trail
```

---

## Testing Architecture

### Unit Tests (Fast - InMemory)
- `test_services.py` - Service logic with InMemory repos
- `test_transfer.py` - Transfer logic with InMemory repos
- `test_gdb_comprehensive.py` - Workflows with InMemory repos

### Model Tests (Fast - No Database)
- `test_repositories.py` - Model structure validation
- `test_models.py` - Model creation tests

### Integration Tests (Database)
- `tests/db/test_db_repositories.py` - Actual database tests (skipped)

---

## Critical Design Decisions

1. **Two-ID System**
   - `account.id` = account number (1000, 1001, etc.) - for domain logic
   - `account.db_id` = database primary key (1, 2, 3) - for database operations

2. **Database-Only in Production**
   - No InMemory repos in main.py
   - All data persists to PostgreSQL
   - InMemory only used in unit tests for speed

3. **PIN Validation Mandatory**
   - All transactions require PIN verification
   - PIN stored in database (not hashed in current version)
   - Validators enforce PIN checks before operations

4. **Service Layer Pattern**
   - Services handle business logic
   - Validators enforce rules
   - Repositories handle data persistence
   - Exceptions propagate errors upward

---

## Error Handling Flow

```
main.py
  │
  ├─→ Try: service.operation()
  │   │
  │   └─→ Service validates → Raises ValidationException
  │       Repository updates → Raises custom Exception
  │
  ├─→ Catch: CustomException
  │   └─→ Log error, continue or fail gracefully
  │
  └─→ Finally: Display results
```

---

## Privilege & Daily Limits

```
TransferService.transfer()
  │
  ├─→ Get from_account privilege (SILVER, GOLD, PREMIUM)
  │
  ├─→ Check daily_transfer_amount vs DAILY_LIMIT[privilege]
  │   └─→ SILVER: 100,000
  │   └─→ GOLD: 500,000
  │   └─→ PREMIUM: Unlimited
  │
  └─→ If exceeded: Raise TransferFailedException
```

---

## Summary
- **Entry**: main.py initializes repos and services
- **Services**: Call validators, then repositories
- **Validators**: Check PIN, balance, amounts, limits
- **Repositories**: Execute database operations
- **Database**: PostgreSQL stores all data
- **Logging**: Console + database audit trail
- **Tests**: InMemory for speed, Database for integration
