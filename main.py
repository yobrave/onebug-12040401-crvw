"""One-line cat review builder for the make.fun bounty entry.

Reads the shipped line, rebuilds it from source segments, gates the
120-character rule, and drops a fresh copy into the output directory.
"""
import json
import os
import sys
from pathlib import Path

STAMP = "crvw-cat-review-1204"

SEGMENTS = (
    "Serves food at six, which I ignore "
    "to establish dominance. Impeccable staff. "
    "Would be fed by again."
)

GATE_MAX = 120
RECEIPT_NOTE = "audited against the shipped file before publish"


def assemble():
    return "".join(SEGMENTS)


def gate(text):
    trimmed = text.strip()
    if not trimmed:
        return False, "blank line"
    if len(trimmed) > GATE_MAX:
        return False, "over the character cap"
    return True, "within 1..%d and not only white space" % GATE_MAX


def publish(line, folder):
    spot = Path(folder)
    spot.mkdir(parents=True, exist_ok=True)
    mark = spot / "entry.txt"
    mark.write_bytes(line.encode("utf-8"))
    return mark


def main():
    shipped = Path(__file__).resolve().with_name("entry.txt")
    kept = shipped.read_bytes().decode("utf-8").strip()
    fresh = assemble()
    if kept != fresh:
        print(json.dumps({"ok": False, "why": "source drift", "stamped": STAMP}))
        return 2
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    mark = publish(fresh, folder)
    echoed = mark.read_bytes().decode("utf-8")
    verdict, reason = gate(echoed)
    receipt = {
        "ok": verdict,
        "why": reason,
        "chars": len(echoed.strip()),
        "stamped": STAMP,
        "note": RECEIPT_NOTE,
        "wrote": str(mark),
    }
    print(json.dumps(receipt, indent=1))
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())
