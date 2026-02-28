-- Connect to case_store database
\c case_store;

-- Enum for case lifecycle states (matches API contracts section 5)
CREATE TYPE case_status AS ENUM (
    'ingested',
    'pending_detection',
    'detected_suspicious',
    'detected_not_suspicious',
    'draft_generated',
    'under_review',
    'approved',
    'rejected'
);

-- Enum for customer risk level (matches API contracts section 3.2)
CREATE TYPE risk_category AS ENUM (
    'Low',
    'Medium',
    'High'
);

-- Table 1: customer_profiles
-- Stores normalized KYC data for each customer
CREATE TABLE IF NOT EXISTS customer_profiles (
    customer_id         VARCHAR(64) PRIMARY KEY,
    full_name           VARCHAR(255),
    occupation          VARCHAR(255),
    risk_category       risk_category NOT NULL DEFAULT 'Low',
    email               VARCHAR(255),
    country             VARCHAR(64),
    account_number      VARCHAR(64),
    raw_data            JSONB,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Table 2: transactions
-- Stores normalized transaction records

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id      VARCHAR(64) PRIMARY KEY,
    customer_id         VARCHAR(64) NOT NULL REFERENCES customer_profiles(customer_id),
    amount              NUMERIC(18, 2) NOT NULL,
    currency            VARCHAR(8) NOT NULL DEFAULT 'USD',
    type                VARCHAR(64) NOT NULL,
    timestamp           TIMESTAMP NOT NULL,
    source_account      VARCHAR(64),
    destination_account VARCHAR(64),
    is_flagged          BOOLEAN DEFAULT FALSE,
    raw_data            JSONB,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW()
);


-- Table 3: cases
-- One case per customer ingestion batch

CREATE TABLE IF NOT EXISTS cases (
    case_id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id         VARCHAR(64) NOT NULL REFERENCES customer_profiles(customer_id),
    status              case_status NOT NULL DEFAULT 'ingested',
    ingestion_id        VARCHAR(64) UNIQUE NOT NULL,
    source_system       VARCHAR(128) NOT NULL,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);


-- Table 4: case_transactions
-- Links cases to their transactions (many-to-many)

CREATE TABLE IF NOT EXISTS case_transactions (
    case_id             UUID NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    transaction_id      VARCHAR(64) NOT NULL REFERENCES transactions(transaction_id) ON DELETE CASCADE,
    PRIMARY KEY (case_id, transaction_id)
);


-- Indexes for common query patterns

CREATE INDEX idx_transactions_customer_id ON transactions(customer_id);
CREATE INDEX idx_transactions_timestamp ON transactions(timestamp);
CREATE INDEX idx_cases_customer_id ON cases(customer_id);
CREATE INDEX idx_cases_status ON cases(status);
CREATE INDEX idx_case_transactions_case_id ON case_transactions(case_id);


-- Auto-update updated_at on row changes

CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_customer_profiles_updated_at
    BEFORE UPDATE ON customer_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_cases_updated_at
    BEFORE UPDATE ON cases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();