"""Check the current Markdown baseline, numbered cases and VAL owner references."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
COUNTS = {
    "AI": 28, "API": 10, "AUD": 36, "CON": 10, "EXP": 46, "HMI": 31,
    "INF": 15, "PLT": 9, "SEC": 28, "VEH": 25,
}


def baseline():
    index = (ROOT / "README.md").read_text(encoding="utf-8")
    documents = {}
    for family, path, version in re.findall(
            r"^\| \[IVX-([A-Z]+)\]\(([^)]+)\) \| (\d+\.\d+) \|", index, re.M):
        file = ROOT / path
        directory = "system/IVX-SYS-001" if family == "SYS" else "design/IVX-" + family
        if (family in documents or file.parent != ROOT / directory
                or not file.name.endswith(f"_v{version}.md")):
            raise ValueError(f"Duplicate or mismatched IVX-{family} baseline at {path}")
        documents[family] = file.read_text(encoding="utf-8")
    expected = set(COUNTS) | {"SYS", "DEV", "SW", "VAL", "IMP"}
    if set(documents) != expected:
        raise ValueError(f"Unexpected or missing baseline entries: {expected ^ set(documents)}")
    return documents


def check_series(doc, prefix, count, digits=2):
    found = re.findall(r"^\| " + prefix + r"(\d+)(?: · [^|]+)? \|", doc, re.M)
    if found != [f"{i:0{digits}d}" for i in range(1, count + 1)]:
        raise ValueError(f"{prefix} register has missing, duplicated or out-of-order IDs: {found}")
    return {prefix + number for number in found}


def references(field):
    # Parse the entire column so a malformed reference cannot silently disappear.
    match = re.fullmatch(r"V[0-8](?:,V[0-8])*(?:; | · )(.+)", field)
    if not match:
        raise ValueError(f"Bad evidence tier or missing references: {field}")
    for group in match[1].split(", "):
        if re.fullmatch(r"SW T[1-7]", group):
            yield group[3:]
            continue
        ref = re.fullmatch(r"((?:[A-Z]+-)+T)(\d{2}(?:/\d{2})*|\d{2}–\d{2})", group)
        if not ref:
            raise ValueError(f"Bad owner reference: {group}")
        first, _, last = ref[2].partition("–")
        if last and int(last) < int(first):
            raise ValueError(f"Reversed range: {group}")
        numbers = range(int(first), int(last) + 1) if last else map(int, first.split("/"))
        for number in numbers:
            yield f"{ref[1]}{number:02}"


def check_cases(docs):
    case_ids = check_series(docs["SW"], "T", 7, digits=1)
    for family, count in COUNTS.items():
        case_ids.update(check_series(docs[family], family + "-T", count))
    communication_doc = (ROOT / "design/IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md").read_text(encoding="utf-8")
    case_ids.update(check_series(communication_doc, "PLT-COM-T", 7))
    ota_doc = (ROOT / "design/IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md").read_text(encoding="utf-8")
    check_series(ota_doc, "PLT-OTA-", 6)
    case_ids.update(check_series(ota_doc, "PLT-OTA-T", 8))
    total = 0
    for row in docs["VAL"].splitlines():
        if not row.startswith("| VAL-IT"):
            continue
        _, case, stimulus, expected, refs, _ = row.split("|")
        if not stimulus.strip() or not expected.strip():
            raise ValueError(row)
        for ref in references(refs.strip()):
            if ref not in case_ids:
                raise ValueError(f"{case} unknown owner case {ref}")
            total += 1
    return len(case_ids), total


if __name__ == "__main__":
    docs = baseline()
    check_series(docs["SEC"], "SEC-P", 16)
    check_series(docs["VAL"], "VAL-P", 12)
    cases = check_series(docs["VAL"], "VAL-IT", 35)
    owners, refs = check_cases(docs)
    print(f"Checked {len(docs)} families, {owners} owner cases, "
          f"{len(cases)} integration cases and {refs} references")
