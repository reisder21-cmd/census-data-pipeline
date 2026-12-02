"""Run the Census ingestion pipeline: fetch -> save raw -> transform -> save records."""

import argparse
import json
import logging
from pathlib import Path

from census_ingest.client import fetch
from census_ingest.config import load_settings
from census_ingest.storage import LocalStorage, raw_key, records_key, to_json_lines
from census_ingest.transform import rows_to_records

logger = logging.getLogger(__name__)

# repo_root/data, wherever the command is run from
DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def run(year: int, storage: LocalStorage) -> dict:
    """Run the pipeline for one vintage and return a short summary."""
    settings = load_settings(year)

    rows = fetch(settings)
    raw_path = storage.write_text(raw_key(year), json.dumps(rows))
    logger.info("Saved raw response (%d rows) to %s", len(rows), raw_path)
    
    records = rows_to_records(rows, year)

    records_path = storage.write_text(records_key(year), to_json_lines(records))
    logger.info("Saved %d records to %s", len(records), records_path)

    return {
        "vintage": year,
        "records": len(records),
        "raw_path": raw_path,
        "records_path": records_path
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest Census ACS 5-year data.")
    parser.add_argument("--year", type=int, required=True, help="ACS vintage, e.g. 2024")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    summary = run(args.year, LocalStorage(args.data_dir))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()