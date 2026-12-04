from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC = ROOT / "data/raw", ROOT / "data/processed"
DB = ROOT / "db/vendor.db"
FIGS, REPORTS = ROOT / "reports/figures", ROOT / "reports"
SQL_DIR, PBI_DIR = ROOT / "sql", ROOT / "powerbi"

SEED = 42
N_VENDORS, N_BRANDS, N_CITIES = 60, 420, 12
N_PURCHASES, N_SALES = 12_500, 90_000          # + ~2-3K invoices ≈ 105K transactions
START, END = "2025-01-01", "2025-12-31"        # FY2025 analysis window

# Calibration targets (generator aims for these; report.py verifies actuals)
TARGET_SALES   = 441_000_000
TARGET_PROFIT  = 134_000_000
TARGET_UNSOLD  = 2_700_000
TARGET_TOP10   = 0.657

# Bulk purchasing tiers: (min_qty, max_qty, unit-cost multiplier)
BULK_TIERS = [(1, 99, 1.00), (100, 499, 0.82), (500, 1499, 0.60),
              (1500, 3999, 0.42), (4000, 9000, 0.28)]   # 1 - 0.28 = 72% max reduction

CITIES = ["HARDERSFIELD", "NORFOLK", "DANVILLE", "SPRINGFIELD", "AUBURN",
          "BLACKPOOL", "PALMER", "LEWISTON", "CLONMEL", "ARNPRIOR",
          "SAUNDERSTOWN", "TARAWA"]

for p in (RAW, PROC, DB.parent, FIGS, REPORTS, PBI_DIR):
    p.mkdir(parents=True, exist_ok=True)
