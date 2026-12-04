import logging, time
from src.generate_data import generate
from src.ingest import ingest
from src.run_sql import run_sql
from src.eda import run_eda
from src.stats_analysis import run_stats
from src.export_powerbi import export
from src.report import write_report

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")

if __name__ == "__main__":
    t0 = time.perf_counter()
    generate()          # skip if using real CSVs in data/raw/
    ingest()
    sql_out = run_sql()
    run_eda(sql_out)
    st = run_stats(sql_out)
    export()
    write_report(sql_out, st)
    print(f"\n✅ Pipeline complete in {time.perf_counter()-t0:.1f}s → reports/findings.md")
