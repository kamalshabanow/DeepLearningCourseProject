"""Load every CSV in data/raw/ into data/db.sqlite (one table per file).

CLI (from the project root):  python src/load_data.py

Schema (CONTRACT - the eval and security branches rely on it):
  metro_trips(date TEXT 'YYYY-MM-DD', station TEXT, trips INTEGER)  <- passenger_2025.csv
  holidays(date TEXT 'YYYY-MM-DD', name TEXT)                        <- istehsalat_teqvimi_2015_2026.csv
Any other CSV: table = cleaned file name, columns = cleaned header names
(lowercase ASCII, Azerbaijani letters transliterated, spaces/punctuation -> "_").
The database is rebuilt from scratch on every run.
"""
import csv
import io
import os
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

RAW_DIR = "data/raw"  # relative to the current folder (run from the project root)
DB_PATH = "data/db.sqlite"

AZ_TO_ASCII = str.maketrans("əıöüğşçİƏÖÜĞŞÇ", "eiougsciEOUGSC")


def clean(name: str) -> str:
    """'Gündəlik gediş sayı' -> 'gundelik_gedis_sayi'."""
    name = name.translate(AZ_TO_ASCII).lower()
    return re.sub(r"[^a-z0-9]+", "_", name).strip("_") or "col"


def to_iso(text: str) -> str:
    """'2025-01-01 00:00:00,000' or '1/20/2015' (month/day/year) -> 'YYYY-MM-DD'."""
    day = text.strip().split(" ")[0]
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(day, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return day


# Known files -> (table, columns, function that turns one CSV row into one table row)
KNOWN = {
    "passenger_2025.csv": (  # Tarix;Stansiya;Gündəlik gediş sayı
        "metro_trips", ["date TEXT", "station TEXT", "trips INTEGER"],
        lambda r: (to_iso(r[0]), r[1].strip(), int(r[2]))),
    "istehsalat_teqvimi_2015_2026.csv": (  # Qeyri-iş günü,Tarix (ay/gün/il)
        "holidays", ["date TEXT", "name TEXT"],
        lambda r: (to_iso(r[1]), r[0].strip())),
}


def read_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    """Return (header, rows). The delimiter is ';' or ',', whichever the header uses more."""
    text = path.read_text(encoding="utf-8-sig")
    first = text.split("\n", 1)[0]
    delim = ";" if first.count(";") > first.count(",") else ","
    rows = [r for r in csv.reader(io.StringIO(text), delimiter=delim) if any(r)]
    return rows[0], rows[1:]


def load_csv(con: sqlite3.Connection, path: Path) -> str:
    """Create one table from one CSV file and return the table name."""
    header, rows = read_csv(path)
    if path.name in KNOWN:
        table, cols, convert = KNOWN[path.name]
        rows = [convert(r) for r in rows]
    else:  # generic CSV: clean names, all columns TEXT
        table = clean(path.stem)
        names = [clean(h) for h in header]
        names = [n if names.index(n) == i else f"{n}_{i}" for i, n in enumerate(names)]
        cols = [f'"{n}" TEXT' for n in names]
        rows = [(r + [""] * len(cols))[:len(cols)] for r in rows]
    con.execute(f'CREATE TABLE "{table}" ({", ".join(cols)})')
    con.executemany(f'INSERT INTO "{table}" VALUES ({", ".join("?" * len(cols))})', rows)
    return table


def main() -> None:
    """Rebuild DB_PATH from every CSV in RAW_DIR and print each table with its row count."""
    sys.stdout.reconfigure(encoding="utf-8")
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    for path in sorted(Path(RAW_DIR).glob("*.csv")):
        table = load_csv(con, path)
        count = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        print(f"{table}: {count} rows  (from {path.name})")
    con.commit()
    con.close()
    print(f"Saved {DB_PATH}")


if __name__ == "__main__":
    main()
