import sqlite3
import pandas as pd
from . import config as C

def run_sql():
    conn = sqlite3.connect(C.DB)
    outputs = {}
    for f in sorted(C.SQL_DIR.glob("*.sql")):
        name = f.stem
        table_name = name.split("_", 1)[1]
        df = pd.read_sql(f.read_text(), conn)
        df.to_csv(C.PROC / f"{name}.csv", index=False)
        conn.execute(f"DROP TABLE IF EXISTS {table_name}")
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        outputs[name] = df
        print(f"[sql] {name:<28} {len(df):>6,} rows → data/processed/")
    conn.commit(); conn.close()
    return outputs

if __name__ == "__main__":
    run_sql()
