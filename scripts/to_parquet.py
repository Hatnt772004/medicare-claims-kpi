"""Chuyển CSV của một sample sang Parquet (data/interim/<sample>/).
Mọi cột đọc dạng text (all_varchar) để tránh đoán sai kiểu (ID, ngày YYYYMMDD, mã).
Ép kiểu sẽ làm ở bước làm sạch (notebook 02).
Dùng: python scripts/to_parquet.py sample1
"""
import re
import sys
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]


def short_name(filename: str):
    f = filename.lower()
    if "beneficiary" in f:
        m = re.search(r"(?<!\d)(2008|2009|2010)(?!\d)", f)
        return f"beneficiary_{m.group(1)}" if m else None
    if "inpatient" in f:
        return "inpatient"
    if "outpatient" in f:
        return "outpatient"
    if "prescription" in f:
        return "pde"
    if "carrier" in f:
        m = re.search(r"sample_\d+([ab])\.csv", f)
        return f"carrier_{m.group(1)}" if m else "carrier"
    return None


def convert(sample: str) -> None:
    src_dir = ROOT / "data" / "raw" / sample / "csv"
    out_dir = ROOT / "data" / "interim" / sample
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = out_dir / "_tmp"
    tmp_dir.mkdir(exist_ok=True)

    csvs = sorted(src_dir.glob("*.csv"))
    if not csvs:
        sys.exit(f"Không thấy CSV trong {src_dir}. Chạy extract.py trước.")

    con = duckdb.connect()
    con.execute(f"SET temp_directory='{tmp_dir.as_posix()}'")  # tránh đầy ổ C
    con.execute("SET memory_limit='4GB'")

    print(f"{'Bảng':<18}{'Số dòng':>14}{'CSV (MB)':>12}{'Parquet (MB)':>14}")
    for csv in csvs:
        name = short_name(csv.name)
        if name is None:
            print(f"Bỏ qua (không nhận dạng được): {csv.name}")
            continue
        dst = out_dir / f"{name}.parquet"
        if dst.exists():
            print(f"{name:<18} đã có, bỏ qua")
            continue
        con.execute(
            f"""COPY (SELECT * FROM read_csv('{csv.as_posix()}',
                     header=true, all_varchar=true))
                TO '{dst.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)"""
        )
        n = con.execute(f"SELECT COUNT(*) FROM read_parquet('{dst.as_posix()}')").fetchone()[0]
        print(f"{name:<18}{n:>14,}{csv.stat().st_size/1e6:>12,.0f}{dst.stat().st_size/1e6:>14,.0f}")
    print("\nXong.")


if __name__ == "__main__":
    convert(sys.argv[1] if len(sys.argv) > 1 else "sample1")