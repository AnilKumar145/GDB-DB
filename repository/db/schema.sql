-- ====================================================================
-- GDB (Global Digital Bank) PostgreSQL Schema
-- ====================================================================
-- Date: December 17, 2025
-- Purpose: Database schema for account, transaction, user management
-- ====================================================================

-- ====================================================================
-- 1. Users Table
-- ====================================================================
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    password VARCHAR(255) DEFAULT '',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

-- ====================================================================
-- 2. Accounts Table
-- ====================================================================
CREATE TABLE IF NOT EXISTS accounts (
    id SERIAL PRIMARY KEY,
    account_no BIGINT NOT NULL UNIQUE,
    owner VARCHAR(255) NOT NULL REFERENCES users(username) ON DELETE RESTRICT,
    account_type VARCHAR(50) NOT NULL,  -- 'SavingsAccount' or 'CurrentAccount'
    balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
    currency VARCHAR(10) NOT NULL DEFAULT 'USD',
    privilege VARCHAR(50) NOT NULL DEFAULT 'SILVER',  -- PREMIUM, GOLD, SILVER
    pin VARCHAR(255) DEFAULT '',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    activated_date TIMESTAMP,
    closed_date TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Savings Account Fields
    date_of_birth DATE,
    gender VARCHAR(20),
    phone_no VARCHAR(20),
    
    -- Current Account Fields
    company_name VARCHAR(255),
    website VARCHAR(255),
    registration_no VARCHAR(100),
    
    CONSTRAINT chk_balance_non_negative CHECK (balance >= 0),
    CONSTRAINT chk_privilege CHECK (privilege IN ('PREMIUM', 'GOLD', 'SILVER')),
    CONSTRAINT chk_account_type CHECK (account_type IN ('SavingsAccount', 'CurrentAccount')),
    CONSTRAINT chk_currency_code CHECK (length(currency) = 3)
);

-- Create sequence for account numbers (starts at 1000)
CREATE SEQUENCE IF NOT EXISTS account_no_seq START 1000 INCREMENT 1;

CREATE INDEX IF NOT EXISTS idx_accounts_account_no ON accounts(account_no);
CREATE INDEX IF NOT EXISTS idx_accounts_owner ON accounts(owner);
CREATE INDEX IF NOT EXISTS idx_accounts_is_active ON accounts(is_active);
CREATE INDEX IF NOT EXISTS idx_accounts_account_type ON accounts(account_type);
CREATE INDEX IF NOT EXISTS idx_accounts_privilege ON accounts(privilege);
CREATE INDEX IF NOT EXISTS idx_accounts_created_at ON accounts(created_at);

-- ====================================================================
-- 3. Transactions Table (Withdrawals, Deposits, Transfers)
-- ====================================================================
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    transaction_date DATE NOT NULL,
    from_account BIGINT REFERENCES accounts(account_no) ON DELETE SET NULL,
    to_account BIGINT REFERENCES accounts(account_no) ON DELETE SET NULL,
    amount DECIMAL(15, 2) NOT NULL,
    transaction_type VARCHAR(50) NOT NULL,  -- WITHDRAWAL, DEPOSIT, TRANSFER
    description TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'COMPLETED',  -- COMPLETED, FAILED, PENDING
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_amount_positive CHECK (amount > 0),
    CONSTRAINT chk_transaction_type CHECK (transaction_type IN ('WITHDRAWAL', 'DEPOSIT', 'TRANSFER')),
    CONSTRAINT chk_status CHECK (status IN ('COMPLETED', 'FAILED', 'PENDING')),
    CONSTRAINT chk_withdrawal_needs_from CHECK (
        CASE 
            WHEN transaction_type = 'WITHDRAWAL' THEN from_account IS NOT NULL AND to_account IS NULL
            WHEN transaction_type = 'DEPOSIT' THEN from_account IS NULL AND to_account IS NOT NULL
            WHEN transaction_type = 'TRANSFER' THEN from_account IS NOT NULL AND to_account IS NOT NULL
            ELSE FALSE
        END
    )
);

CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_from_account ON transactions(from_account);
CREATE INDEX IF NOT EXISTS idx_transactions_to_account ON transactions(to_account);
CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at);

-- ====================================================================
-- 4. Transaction Logs Table (Audit Trail)
-- ====================================================================
CREATE TABLE IF NOT EXISTS transaction_logs (
    id SERIAL PRIMARY KEY,
    transaction_id BIGINT REFERENCES transactions(id) ON DELETE SET NULL,
    account_id BIGINT REFERENCES accounts(account_no) ON DELETE SET NULL,
    amount DECIMAL(15, 2) NOT NULL,
    transaction_type VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    details TEXT,
    
    CONSTRAINT chk_log_amount_positive CHECK (amount > 0),
    CONSTRAINT chk_log_transaction_type CHECK (transaction_type IN ('WITHDRAWAL', 'DEPOSIT', 'TRANSFER'))
);

CREATE INDEX IF NOT EXISTS idx_transaction_logs_timestamp ON transaction_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_transaction_logs_account_id ON transaction_logs(account_id);
CREATE INDEX IF NOT EXISTS idx_transaction_logs_transaction_id ON transaction_logs(transaction_id);
CREATE INDEX IF NOT EXISTS idx_transaction_logs_type ON transaction_logs(transaction_type);

-- ====================================================================
-- 5. Audit Log Table (System Audit Trail)
-- ====================================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL,  -- ACCOUNT_CREATED, ACCOUNT_CLOSED, TRANSFER_COMPLETED, etc.
    username VARCHAR(255),
    account_no BIGINT,
    details TEXT,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_audit_user FOREIGN KEY (username) REFERENCES users(username) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_logs_event_type ON audit_logs(event_type);
CREATE INDEX IF NOT EXISTS idx_audit_logs_username ON audit_logs(username);

-- ====================================================================
-- 6. Views for Reporting (Optional)
-- ====================================================================
CREATE OR REPLACE VIEW v_account_summary AS
SELECT
    a.account_no,
    a.owner,
    a.account_type,
    a.balance,
    a.currency,
    a.privilege,
    a.is_active,
    a.created_at,
    COUNT(t.id) AS transaction_count,
    COALESCE(SUM(CASE WHEN t.transaction_type = 'TRANSFER' THEN t.amount ELSE 0 END), 0) AS total_transferred
FROM accounts a
LEFT JOIN transactions t ON (a.account_no = t.from_account OR a.account_no = t.to_account)
GROUP BY a.id, a.account_no, a.owner, a.account_type, a.balance, a.currency, a.privilege, a.is_active, a.created_at;

-- ====================================================================
-- 7. Data Integrity Constraints & Triggers
-- ====================================================================

-- Update timestamp on accounts update
CREATE OR REPLACE FUNCTION update_accounts_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_accounts_timestamp ON accounts;
CREATE TRIGGER trigger_update_accounts_timestamp
BEFORE UPDATE ON accounts
FOR EACH ROW
EXECUTE FUNCTION update_accounts_timestamp();

-- Update timestamp on transactions update
CREATE OR REPLACE FUNCTION update_transactions_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_transactions_timestamp ON transactions;
CREATE TRIGGER trigger_update_transactions_timestamp
BEFORE UPDATE ON transactions
FOR EACH ROW
EXECUTE FUNCTION update_transactions_timestamp();

-- Update timestamp on users update
CREATE OR REPLACE FUNCTION update_users_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_users_timestamp ON users;
CREATE TRIGGER trigger_update_users_timestamp
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_users_timestamp();

-- ====================================================================
-- END OF SCHEMA
-- ====================================================================
