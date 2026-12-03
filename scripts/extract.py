"""Giải nén các file zip của một sample vào data/raw/<sample>/csv/.
Dùng: python scripts/extract.py sample1
"""
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def extract(sample: str) -> None:
    raw = ROOT / "data" / "raw" / sample
    out = raw / "csv"
    out.mkdir(exist_ok=True)
    zips = sorted(raw.glob("*.zip"))
    if not zips:
        sys.exit(f"Không thấy file zip trong {raw}")

    for z in zips:
        print(f"\n== {z.name}")
        with zipfile.ZipFile(z) as zf:
            for m in zf.infolist():
                if m.is_dir():
                    continue
                target = out / Path(m.filename).name
                if target.exists() and target.stat().st_size == m.file_size:
                    print(f"  bỏ qua (đã có): {target.name}")
                    continue
                with zf.open(m) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
                print(f"  giải nén: {target.name} ({m.file_size / 1e6:,.0f} MB)")
    print("\nXong.")


if __name__ == "__main__":
    extract(sys.argv[1] if len(sys.argv) > 1 else "sample1")