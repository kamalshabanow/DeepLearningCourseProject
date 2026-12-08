"""Load every CSV in data/raw/ into data/db.sqlite (one table per file).

CLI (from the project root):  python src/load_data.py

Schema (CONTRACT - the eval and security branches rely on it):
  metro_trips(date TEXT 'YYYY-MM-DD', station TEXT, trips INTEGER)  <- passenger_2025.csv
  holidays(date TEXT 'YYYY-MM-DD', name TEXT)                        <- istehsalat_teqvimi_2015_2026.csv
Any other CSV: table = cleaned file name, columns = cleaned header names
(lowercase ASCII, Azerbaijani letters transliterated, spaces/punctuation -> "_").
The database is rebuilt from scratch on every run.
"""

RAW_DIR = "data/raw"
DB_PATH = "data/db.sqlite"


def main() -> None:
    """Rebuild DB_PATH from every CSV in RAW_DIR and print each table with its row count."""
    raise NotImplementedError


if __name__ == "__main__":
    main()
