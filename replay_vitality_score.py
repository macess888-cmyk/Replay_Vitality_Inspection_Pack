import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).parent
CASES_DIR = ROOT / "sample_cases"
RECEIPTS_DIR = ROOT / "receipts"

RECEIPTS_DIR.mkdir(exist_ok=True)

def load_case(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def inspect_case(case):
    result = case.get("result", "HOLD")

    receipt = {
        "case_id": case.get("case_id"),
        "title": case.get("title"),
        "inspection_question": case.get("inspection_question"),
        "observed_result": result,
        "reason": case.get("reason"),
        "observer_boundary": "observer-only; non-authoritative; no execution approval",
        "generated_at_utc": datetime.now(timezone.utc).isoformat()
    }

    canonical = json.dumps(receipt, sort_keys=True, indent=2)
    receipt["receipt_sha256"] = sha256_text(canonical)

    return receipt

def main():
    case_files = sorted(CASES_DIR.glob("*.json"))

    if not case_files:
        print("No sample cases found.")
        return

    for path in case_files:
        case = load_case(path)
        receipt = inspect_case(case)

        output_path = RECEIPTS_DIR / f"{receipt['case_id']}_receipt.json"

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(receipt, f, indent=2)

        print(f"{receipt['case_id']}: {receipt['observed_result']} -> {output_path}")

if __name__ == "__main__":
    main()