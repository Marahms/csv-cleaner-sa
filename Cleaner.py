import argparse
import csv
import re
from pathlib import Path

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normalize_text(value: str) -> str:
    cleaned = value.translate(ARABIC_DIGITS)
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_sa_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value.translate(ARABIC_DIGITS))
    if digits.startswith("00966"):
        digits = digits[2:]
    elif digits.startswith("05") and len(digits) == 10:
        digits = "966" + digits[1:]
    elif digits.startswith("5") and len(digits) == 9:
        digits = "966" + digits
    return digits if (digits.startswith("9665") and len(digits) == 12) else value


def clean_csv(input_path: Path, output_path: Path, phone_cols: set[str]) -> int:
    kept = 0
    with input_path.open("r", encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        if not reader.fieldnames:
            raise ValueError("CSV has no header row.")
        fields = [normalize_text(f) for f in reader.fieldnames]

        with output_path.open("w", encoding="utf-8", newline="") as dst:
            writer = csv.DictWriter(dst, fieldnames=fields)
            writer.writeheader()
            for row in reader:
                cleaned_row = {}
                for raw_key, clean_key in zip(reader.fieldnames, fields):
                    val = normalize_text(row.get(raw_key) or "")
                    if clean_key in phone_cols and val:
                        val = normalize_sa_phone(val)
                    cleaned_row[clean_key] = val
                if any(cleaned_row.values()):
                    writer.writerow(cleaned_row)
                    kept += 1
    return kept


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean messy CSV exports.")
    parser.add_argument("input", type=Path, help="Path to source CSV")
    parser.add_argument("-o", "--output", type=Path, default=Path("cleaned.csv"))
    parser.add_argument("--phone-col", action="append", default=[], help="Column to normalize as 9665XXXXXXXX")
    args = parser.parse_args()

    count = clean_csv(args.input, args.output, set(args.phone_col))
    print(f"Saved {count} rows to {args.output}")


if __name__ == "__main__":
    main()
