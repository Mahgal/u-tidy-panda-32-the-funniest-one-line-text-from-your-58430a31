"""The Funniest One-Line Text From Your Alarm Clock After the Fifth Snooze.

Draft thinking, kept with the entry. The brief wants the clock's own
voice after the fifth snooze, with concrete morning detail: blanket,
cold floor, the meeting about to be missed, last night's promises.
A generic "get up" loses; the clock needs a personality, and the
funniest available personality is a tired coworker filing a report.

First draft: "Fifth snooze. Last night you set me like a person with
plans. I'm now just the soundtrack to you missing them." Good image,
but "soundtrack" is a writer admiring their own metaphor. The revision
gives the clock actions instead: it has escalated. It has alerted the
boss, the calendar and the cold floor, in ascending order of dread,
and then it resigns from adulthood on the grounds that it is a clock.
The cold floor is the specific detail every reader's feet remember,
and putting it last in the list makes it the threat that lands.

Gate: 1 to 139 characters, one line. The audit layer (--selftest /
--audit) re-derives length, anchors, clause shape and a SHA-256 digest
twice and demands identical results. No network, no clock, no
randomness, standard library only.
"""

import hashlib
import json
import os
import sys

LINE = (
    "That's five snoozes. I've already alerted your boss, your calendar, and "
    "the cold floor — one of us has to be the adult, and I'm a clock."
)
LIMIT = 139
ANCHORS = ("five snoozes", "boss", "calendar", "cold floor", "adult")


def entry_line() -> str:
    """Return the text, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape a human can sanity-check against the line."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'—") for w in words]
    lengths = [len(w) for w in stripped if w]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped if w}),
    }


def escalation_profile(line: str) -> dict:
    """Boss, calendar, cold floor: the alert list must stay in order."""
    order = [line.index(word) for word in ("boss", "calendar", "cold floor")]
    return {
        "alert_order_ok": order == sorted(order),
        "alert_positions": order,
        "em_dashes": line.count("—"),
        "commas": line.count(","),
        "periods": line.count("."),
    }


def sentence_profile(line: str) -> dict:
    """Count, escalation, resignation: three beats, in that order."""
    parts = [p.strip() for p in line.split(".") if p.strip()]
    return {
        "sentences": len(parts),
        "sentence_chars": [len(p) for p in parts],
        "first_sentence": parts[0],
        "last_sentence": parts[-1],
    }


def anchor_check(line: str) -> dict:
    """Five snoozes, the alert list, the adult: all must survive."""
    return {anchor: (anchor in line) for anchor in ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "utf8_bytes": len(line.encode("utf-8")),
    }
    report.update(word_stats(line))
    report.update(escalation_profile(line))
    report.update(sentence_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    # Revision pass invariants: escalation order intact, and the clock
    # resigns from adulthood in the final clause, not earlier.
    assert report_a["alert_order_ok"]
    assert report_a["last_sentence"].endswith("I'm a clock")
    assert first.index("cold floor") < first.index("adult")
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
