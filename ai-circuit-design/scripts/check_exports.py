"""Check BOM/CPL designator coverage and archive integrity offline."""
import zipfile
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
parser.add_argument("cpl")
parser.add_argument("gerber")
args = parser.parse_args()
bom, cpl = set(), set()
for row in rows(args.bom, ["Designator", "Quantity"]):
    references(row, bom)
for row in rows(args.cpl, ["Designator"]):
    if len(references(row, cpl)) != 1:
        raise SystemExit("Expected one designator per placement")
with zipfile.ZipFile(args.gerber) as archive:
    files = [x.filename for x in archive.infolist() if x.file_size]
    if not files or archive.testzip() is not None:
        raise SystemExit("Empty or damaged archive")
    print("Archive members:", sorted(files))
print("BOM:", len(bom), "CPL:", len(cpl))
print("BOM only:", sorted(bom - cpl), "CPL only:", sorted(cpl - bom))
raise SystemExit(int(bom != cpl))
