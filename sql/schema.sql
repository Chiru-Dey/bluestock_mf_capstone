PRAGMA foreign_keys = ON;

CREATE TABLE dim_fund (
    amfi_code          TEXT PRIMARY KEY,
    fund_house         TEXT NOT NULL,
    scheme_name        TEXT NOT NULL,
    category           TEXT NOT NULL,
    sub_category       TEXT,
    plan               TEXT,
    launch_date        TEXT,
    benchmark          TEXT,
    expense_ratio_pct  REAL,
    exit_load_pct      REAL,
    fund_manager       TEXT,
    risk_category      TEXT,
    sebi_category_code TEXT
);

CREATE TABLE dim_date (
    date_id    INTEGER PRIMARY KEY,
    date       TEXT NOT NULL UNIQUE,
    year       INTEGER NOT NULL,
    month      INTEGER NOT NULL,
    quarter    INTEGER NOT NULL,
    is_weekday INTEGER NOT NULL
);

CREATE TABLE fact_nav (
    amfi_code        TEXT NOT NULL REFERENCES dim_fund (amfi_code),
    nav_date         TEXT NOT NULL REFERENCES dim_date (date),
    nav              REAL NOT NULL CHECK (nav > 0),
    daily_return_pct REAL,
    PRIMARY KEY (amfi_code, nav_date)
);

CREATE TABLE fact_transactions (
    tx_id              INTEGER PRIMARY KEY,
    investor_id        TEXT NOT NULL,
    amfi_code          TEXT NOT NULL REFERENCES dim_fund (amfi_code),
    transaction_date   TEXT NOT NULL,
    transaction_type   TEXT NOT NULL CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption')),
    amount_inr         INTEGER NOT NULL CHECK (amount_inr > 0),
    state              TEXT,
    city               TEXT,
    city_tier          TEXT CHECK (city_tier IN ('T30', 'B30')),
    age_group          TEXT CHECK (age_group IN ('18-25', '26-35', '36-45', '46-55', '56+')),
    gender             TEXT CHECK (gender IN ('Male', 'Female')),
    annual_income_lakh REAL,
    payment_mode       TEXT CHECK (payment_mode IN ('UPI', 'Net Banking', 'Mandate', 'Cheque')),
    kyc_status         TEXT NOT NULL CHECK (kyc_status IN ('Verified', 'Pending'))
);

CREATE TABLE fact_performance (
    amfi_code            TEXT PRIMARY KEY REFERENCES dim_fund (amfi_code),
    as_of_date           TEXT NOT NULL,
    return_1yr_pct       REAL,
    return_3yr_pct       REAL,
    return_5yr_pct       REAL,
    benchmark_3yr_pct    REAL,
    alpha                REAL,
    beta                 REAL,
    sharpe_ratio         REAL,
    sortino_ratio        REAL,
    std_dev_ann_pct      REAL,
    max_drawdown_pct     REAL,
    morningstar_rating   INTEGER CHECK (morningstar_rating BETWEEN 1 AND 5),
    expense_ratio_pct    REAL,
    flag_negative_sharpe INTEGER NOT NULL DEFAULT 0,
    flag_expense_ratio   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE fact_portfolio (
    amfi_code         TEXT NOT NULL REFERENCES dim_fund (amfi_code),
    stock_symbol      TEXT NOT NULL,
    stock_name        TEXT,
    sector            TEXT,
    weight_pct        REAL NOT NULL CHECK (weight_pct > 0),
    market_value_cr   REAL,
    current_price_inr REAL,
    portfolio_date    TEXT NOT NULL,
    PRIMARY KEY (amfi_code, stock_symbol)
);

CREATE TABLE fact_aum (
    fund_house  TEXT NOT NULL,
    date        TEXT NOT NULL,
    aum_crore   REAL NOT NULL CHECK (aum_crore > 0),
    num_schemes INTEGER,
    PRIMARY KEY (fund_house, date)
);

CREATE TABLE fact_sip_industry (
    month                     TEXT PRIMARY KEY,
    sip_inflow_crore          REAL NOT NULL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh     REAL,
    sip_aum_lakh_crore        REAL,
    yoy_growth_pct            REAL
);

CREATE TABLE fact_category_inflows (
    month            TEXT NOT NULL,
    category         TEXT NOT NULL,
    net_inflow_crore REAL,
    PRIMARY KEY (month, category)
);

CREATE TABLE fact_folio_count (
    month               TEXT PRIMARY KEY,
    total_folios_crore  REAL NOT NULL,
    equity_folios_crore REAL,
    debt_folios_crore   REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL
);

CREATE TABLE fact_benchmark_index (
    index_name  TEXT NOT NULL,
    date        TEXT NOT NULL,
    close_value REAL NOT NULL,
    PRIMARY KEY (index_name, date)
);

CREATE INDEX idx_nav_date ON fact_nav (nav_date);
CREATE INDEX idx_tx_amfi_date ON fact_transactions (amfi_code, transaction_date);
CREATE INDEX idx_tx_investor ON fact_transactions (investor_id);
CREATE INDEX idx_tx_state ON fact_transactions (state);
CREATE INDEX idx_benchmark_date ON fact_benchmark_index (date);