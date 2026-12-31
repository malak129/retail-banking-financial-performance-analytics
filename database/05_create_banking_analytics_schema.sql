-- Retail banking analytics schema for the synthetic source dataset.
-- Run inside financial_analytics. This script creates only the french_banking schema.
CREATE SCHEMA IF NOT EXISTS french_banking;

CREATE TABLE IF NOT EXISTS french_banking.customers (
    customer_id text PRIMARY KEY,
    first_name text NOT NULL,
    last_name text NOT NULL,
    sex text NOT NULL,
    age smallint NOT NULL CHECK (age >= 0),
    birth_date date NOT NULL,
    city text NOT NULL,
    postal_code text NOT NULL,
    country text NOT NULL,
    locale_code text NOT NULL,
    family_situation text NOT NULL,
    num_children integer NOT NULL CHECK (num_children >= 0),
    profession text NOT NULL,
    customer_segment text NOT NULL,
    profile text NOT NULL,
    bank_preset text NOT NULL,
    monthly_income numeric NOT NULL,
    estimated_wealth numeric NOT NULL,
    financial_score numeric NOT NULL,
    risk_appetite text NOT NULL,
    customer_since date NOT NULL
);

CREATE TABLE IF NOT EXISTS french_banking.accounts (
    account_id text PRIMARY KEY,
    customer_id text NOT NULL REFERENCES french_banking.customers(customer_id),
    iban text NOT NULL UNIQUE,
    bic text NOT NULL,
    bank_name text NOT NULL,
    account_type text NOT NULL,
    role text NOT NULL,
    opened_at date NOT NULL,
    initial_balance numeric NOT NULL,
    current_balance numeric NOT NULL,
    overdraft_limit numeric NOT NULL CHECK (overdraft_limit >= 0),
    status text NOT NULL
);

CREATE TABLE IF NOT EXISTS french_banking.cards (
    card_id text PRIMARY KEY,
    account_id text NOT NULL REFERENCES french_banking.accounts(account_id),
    customer_id text NOT NULL REFERENCES french_banking.customers(customer_id),
    card_number_masked text NOT NULL,
    scheme text NOT NULL,
    type text NOT NULL,
    product text NOT NULL,
    issued_at date NOT NULL,
    expires_at date NOT NULL CHECK (expires_at >= issued_at),
    status text NOT NULL,
    monthly_payment_limit numeric NOT NULL CHECK (monthly_payment_limit >= 0),
    monthly_withdrawal_limit numeric NOT NULL CHECK (monthly_withdrawal_limit >= 0),
    contactless boolean NOT NULL
);

CREATE TABLE IF NOT EXISTS french_banking.subscriptions (
    subscription_id text PRIMARY KEY,
    customer_id text NOT NULL REFERENCES french_banking.customers(customer_id),
    account_id text NOT NULL REFERENCES french_banking.accounts(account_id),
    merchant_name text NOT NULL,
    category text NOT NULL,
    subcategory text NOT NULL,
    amount numeric NOT NULL CHECK (amount >= 0),
    frequency_months integer NOT NULL CHECK (frequency_months > 0),
    billing_day integer NOT NULL CHECK (billing_day BETWEEN 1 AND 31),
    start_date date NOT NULL,
    end_date date,
    status text NOT NULL,
    CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS french_banking.loans (
    loan_id text PRIMARY KEY,
    customer_id text NOT NULL REFERENCES french_banking.customers(customer_id),
    account_id text NOT NULL REFERENCES french_banking.accounts(account_id),
    loan_type text NOT NULL,
    principal numeric NOT NULL CHECK (principal >= 0),
    outstanding_balance numeric NOT NULL CHECK (outstanding_balance >= 0),
    annual_rate numeric NOT NULL CHECK (annual_rate >= 0),
    term_months integer NOT NULL CHECK (term_months > 0),
    monthly_payment numeric NOT NULL CHECK (monthly_payment >= 0),
    start_date date NOT NULL,
    end_date date NOT NULL CHECK (end_date >= start_date),
    payment_day integer NOT NULL CHECK (payment_day BETWEEN 1 AND 31),
    status text NOT NULL
);

CREATE TABLE IF NOT EXISTS french_banking.merchants (
    merchant_id text PRIMARY KEY,
    name text NOT NULL,
    mcc text NOT NULL,
    category text NOT NULL,
    subcategory text NOT NULL,
    amount_mu numeric NOT NULL CHECK (amount_mu >= 0),
    amount_sigma numeric NOT NULL CHECK (amount_sigma >= 0),
    channel text NOT NULL,
    weight numeric NOT NULL CHECK (weight >= 0)
);

CREATE TABLE IF NOT EXISTS french_banking.transactions (
    transaction_id text PRIMARY KEY,
    account_id text NOT NULL REFERENCES french_banking.accounts(account_id),
    customer_id text NOT NULL REFERENCES french_banking.customers(customer_id),
    transaction_timestamp timestamp NOT NULL,
    amount numeric NOT NULL,
    currency text NOT NULL,
    merchant_name text NOT NULL,
    merchant_category text NOT NULL,
    merchant_mcc text NOT NULL,
    transaction_type text NOT NULL,
    payment_channel text NOT NULL,
    city text,
    country text NOT NULL,
    counterparty_iban text,
    label text NOT NULL,
    category text NOT NULL,
    subcategory text NOT NULL,
    is_subscription boolean NOT NULL,
    is_salary boolean NOT NULL,
    is_transfer boolean NOT NULL,
    is_cash_withdrawal boolean NOT NULL,
    balance_after_transaction numeric NOT NULL,
    is_foreign boolean NOT NULL,
    original_amount numeric NOT NULL,
    original_currency text NOT NULL,
    fx_rate numeric NOT NULL,
    foreign_fee numeric NOT NULL CHECK (foreign_fee >= 0)
);

CREATE INDEX IF NOT EXISTS french_accounts_customer_idx ON french_banking.accounts(customer_id);
CREATE INDEX IF NOT EXISTS french_accounts_status_type_idx ON french_banking.accounts(status, account_type);
CREATE INDEX IF NOT EXISTS french_cards_account_idx ON french_banking.cards(account_id);
CREATE INDEX IF NOT EXISTS french_cards_customer_idx ON french_banking.cards(customer_id);
CREATE INDEX IF NOT EXISTS french_subscriptions_customer_idx ON french_banking.subscriptions(customer_id);
CREATE INDEX IF NOT EXISTS french_subscriptions_account_idx ON french_banking.subscriptions(account_id);
CREATE INDEX IF NOT EXISTS french_loans_customer_idx ON french_banking.loans(customer_id);
CREATE INDEX IF NOT EXISTS french_loans_account_idx ON french_banking.loans(account_id);
CREATE INDEX IF NOT EXISTS french_transactions_account_timestamp_idx ON french_banking.transactions(account_id, transaction_timestamp);
CREATE INDEX IF NOT EXISTS french_transactions_timestamp_type_idx ON french_banking.transactions(transaction_timestamp, transaction_type);
CREATE INDEX IF NOT EXISTS french_transactions_customer_timestamp_idx ON french_banking.transactions(customer_id, transaction_timestamp);
CREATE INDEX IF NOT EXISTS french_transactions_currency_idx ON french_banking.transactions(currency);
