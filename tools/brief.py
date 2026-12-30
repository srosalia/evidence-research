"""Render a local evidence packet or an attributed brief. Python 3.9+, standard library."""
import argparse
import json
from pathlib import Path
import re

RATINGS = {"Supported", "Conditional", "Conflicting", "Insufficient"}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field {key!r}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(row, required, optional=(), lists=()):
    require(isinstance(row, dict), "Expected an object")
    wanted = set(required.split())
    require(wanted <= row.keys() <= wanted | set(optional), f"Expected fields {required}")
    for key, value in row.items():
        if key in lists:
            require(isinstance(value, list), f"{key} must be an array")
        else:
            require(isinstance(value, str) and value and value == value.strip() and len(value.splitlines()) == 1,
                    f"{key} needs one nonempty line")


def sources(packet):
    fields(packet, "profile question as_of scope records", lists=("records",))
    records = {}
    for row in packet["records"]:
        fields(row, "id origin locator text")
        rid = row["id"]
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", rid), f"Invalid ID {rid}")
        require(rid.casefold() not in records, f"Duplicate ID {rid}")
        records[rid.casefold()] = row
    require(records, "A packet needs records")
    return {r["id"]: r for r in records.values()}


def validate(packet, findings):
    records = sources(packet)
    fields(findings, "headline claims challenge method", lists=("claims",))
    require(findings["claims"], "No findings")
    seen = set()
    for row in findings["claims"]:
        fields(row, "claim answer rating why refs", optional=("excluded",), lists=("refs", "excluded"))
        claim = row["claim"].strip().casefold()
        require(claim not in seen, f"Duplicate claim {claim}")
        seen.add(claim)
        require(row["rating"] in RATINGS, "Unknown evidence rating")
        refs = row["refs"]
        all_ids = refs + row.get("excluded", [])
        require(all(isinstance(i, str) and i in records for i in all_ids), f"Unknown ID in {claim}")
        require(len(set(all_ids)) == len(all_ids), f"Repeated or overlapping IDs in {claim}")
        if row["rating"] != "Insufficient":
            require(refs, f"No citations for {claim}")
        if row["rating"] == "Conflicting":
            require(len(refs) >= 2, "Conflict requires at least two records")
        if row["rating"] == "Supported":
            require(row["answer"].lower().strip() != "unknown", "Unknown cannot be Supported")


def render(packet, findings=None, *, example=False):
    records = sources(packet)
    lines = [f'# {packet["profile"]}', "", packet["question"], "",
             f'**As of** {packet["as_of"]}', "", packet["scope"], ""]
    if example:
        lines += ["*Fictional example. Use only the supplied records. IDs are local citations.*", ""]
    if findings is not None:
        validate(packet, findings)
        lines += ["## Decision", "", f'**{findings["headline"]}**', "",
                  "| Claim | Answer | Rating | Reason and sources |", "|---|---|---|---|"]
        for row in findings["claims"]:
            why = row["why"]
            if row["refs"]:
                why += " " + ", ".join(row["refs"])
            if row.get("excluded"):
                why += " · Excluded " + ", ".join(row["excluded"])
            cells = [row["claim"], row["answer"], row["rating"], why]
            lines.append("| " + " | ".join(s.replace("|", r"\|") for s in cells) + " |")
        lines += ["", "## What could change the decision", "", findings["challenge"], ""]
        lines += ["**Review method** " + findings["method"], ""]
    lines += ["## Records", ""]
    for rid, row in records.items():
        lines += [f'- **{rid}** · {row["origin"]} · {row["locator"]}. {row["text"]}']
    origins = [r["origin"] for r in records.values() if r["origin"].casefold() != "withheld"]
    counts = f'{len(records)} records · {len(set(origins))} stated origins'
    if len(origins) < len(records):
        counts += f' · {len(records) - len(origins)} with origin withheld'
    lines += ["", counts + ". Copies do not add corroboration.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("findings", nargs="?", type=Path)
    parser.add_argument("--example", action="store_true", help="Label the output as a fictional worked example")
    args = parser.parse_args()
    try:
        print(render(read(args.packet), read(args.findings) if args.findings else None,
                     example=args.example), end="")
    except (OSError, ValueError) as error:
        parser.error(str(error))
