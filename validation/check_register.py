"""Static checks for IVX-SEC/VAL v0.1 registers and integration case references."""
from pathlib import Path
import re

DESIGN = Path(__file__).resolve().parents[1] / "design"


def source(family):
    version = "0.2" if family == "HMI" else "0.1"
    path, = (DESIGN / ("IVX-" + family)).glob(f"*_v{version}.md")
    return path.read_text(encoding="utf-8")


def check_series(doc, prefix, count):
    found = re.findall(r"^\| " + prefix + r"(\d+) \|", doc, re.M)
    if found != [f"{i:02}" for i in range(1, count + 1)]:
        raise ValueError(f"{prefix} register has missing, duplicated or out-of-order IDs: {found}")


def check_cases(doc):
    case_ids = set()
    for family in ("AI", "AUD", "CON", "EXP", "HMI", "INF", "PLT", "SEC", "VEH"):
        case_ids.update(re.findall(r"^\| (\w+-T\d+) \|", source(family), re.M))
    total = 0
    for row in doc.splitlines():
        if not row.startswith("| VAL-IT"):
            continue
        _, case, stimulus, expected, refs, _ = row.split("|")
        if not stimulus.strip() or not expected.strip() or not re.match(r" V[0-8]\b", refs):
            raise ValueError(row)
        if re.search(r"\b[A-Z]+-T(?!\d)", refs):
            raise ValueError(f"{case} incomplete reference {refs}")
        for prefix, nums in re.findall(r"([A-Z]+-T)(\d+(?:[–/]\d+)*)", refs):
            first, _, last = nums.partition("–")
            if last and int(last) < int(first):
                raise ValueError(f"{case} reversed range {nums}")
            numbers = range(int(first), int(last) + 1) if last else map(int, first.split("/"))
            for number in numbers:
                ref = f"{prefix}{number:02}"
                if ref not in case_ids:
                    raise ValueError(f"{case} unknown owner case {ref}")
                total += 1
    return total


if __name__ == "__main__":
    sec, val = source("SEC"), source("VAL")
    for doc, prefix, count in ((sec, "SEC-P", 16), (sec, "SEC-T", 28),
                               (val, "VAL-P", 12), (val, "VAL-IT", 30)):
        check_series(doc, prefix, count)
    print(f"Checked 28 security cases, 30 integration cases and {check_cases(val)} owner references")
