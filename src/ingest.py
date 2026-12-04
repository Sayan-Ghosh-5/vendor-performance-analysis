import logging, sqlite3, time
import pandas as pd
from . import config as C

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("ingest")

INDEXES = [
    ("sales", "Brand"), ("sales", "VendorNo"), ("sales", "SalesDate"),
    ("purchases", "Brand"), ("purchases", "VendorNumber"), ("purchases", "PONumber"),
    ("vendor_invoice", "VendorNumber"), ("end_inventory", "Brand"),
    ("purchase_prices", "Brand"), ("brand_vendor_map", "Brand"),
]

def ingest():
    conn = sqlite3.connect(C.DB)
    for csv in sorted(C.RAW.glob("*.csv")):
        t0 = time.perf_counter()
        df = pd.read_csv(csv)
        df.to_sql(csv.stem, conn, if_exists="replace", index=False, chunksize=10_000)
        log.info(f"{csv.stem:<20} {len(df):>8,} rows  ({time.perf_counter()-t0:.2f}s)")
    for table, col in INDEXES:
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_{col} ON {table}({col})")
    conn.commit(); conn.close()
    log.info(f"SQLite database ready → {C.DB}")

if __name__ == "__main__":
    ingest()
