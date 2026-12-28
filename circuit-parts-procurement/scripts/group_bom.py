"""Group fitted LCSC BOM rows without changing the source or placing orders."""
import argparse
import csv
import io
import re
from pathlib import Path


def rows(path, required):
    raw = Path(path).read_bytes()
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    stream = io.StringIO(raw.decode(encoding), newline="")
    header = stream.readline()
    stream.seek(0)
    reader = csv.DictReader(stream, delimiter="\t" if "\t" in header else ",")
    missing = set(required) - set(reader.fieldnames or [])
    if missing:
        raise SystemExit(f"{path}: missing columns {sorted(missing)}")
    count = 0
    for row in reader:
        count += 1
        if None in row or any(not (row[k] or "").strip() for k in required):
            raise SystemExit(f"{path}:{reader.line_num}: malformed or incomplete row")
        yield {key: (val or "").strip() for key, val in row.items()}
    if not count:
        raise SystemExit(f"{path}: empty table")


def references(row, seen):
    refs = re.split(r"[,，;\s]+", row["Designator"].upper())
    if "Quantity" in row and str(len(refs)) != row["Quantity"]:
        raise SystemExit(f"Check quantity: {refs}")
    for ref in refs:
        if not re.fullmatch(r"[A-Z][A-Z0-9_.-]*", ref) or ref in seen:
            raise SystemExit(f"Invalid or repeated designator: {ref!r}")
        seen.add(ref)
    return refs


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("bom")
parser.add_argument("output")
parser.add_argument("--boards", type=int, default=1)
args = parser.parse_args()
if args.boards < 1:
    parser.error("--boards must be positive")
groups, seen = {}, set()
for row in rows(args.bom, ["Designator", "Quantity", "Supplier Part", "Manufacturer Part", "Footprint"]):
    code = row["Supplier Part"].upper()
    if not re.fullmatch(r"C[0-9]+", code):
        raise SystemExit(f"Invalid LCSC code: {code!r}")
    refs = references(row, seen)
    spec = (row.get("Manufacturer", ""), row["Manufacturer Part"], row["Footprint"])
    if any(x.startswith(("=", "+", "-", "@")) for x in spec):
        raise SystemExit(f"Check spreadsheet text for {code}")
    old, combined = groups.setdefault(code, (spec, []))
    if old != spec:
        raise SystemExit(f"Conflicting specifications for {code}: {old} vs {spec}")
    combined.extend(refs)

with open(args.output, "x", encoding="utf-8-sig", newline="") as dest:
    writer = csv.writer(dest)
    writer.writerow(["立创编号", "厂商", "厂商型号", "封装", "位号", "单板数量", "套数", "毛需求"])
    for code, (spec, refs) in sorted(groups.items()):
        writer.writerow([code, *spec, ",".join(refs), len(refs), args.boards, len(refs) * args.boards])
print("Parts:", len(groups), "Placements per board:", len(seen))
