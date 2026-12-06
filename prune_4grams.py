#!/usr/bin/env python3
"""Filter a character-level KenLM 4-gram ARPA using a jfconv mapping list."""

import argparse
import re
from pathlib import Path

COUNT = re.compile(rb"(ngram[ \t]+)([0-9]+)([ \t]*=[ \t]*)([0-9]+)([ \t]*)(\r?\n)?")
SECTION = re.compile(rb"\\([0-9]+)-grams:")
FIELD_SEPARATOR = re.compile(rb"[ \t]+")


def protected_tokens(mapping):
    protected = {b"<unk>"}
    seen = set()
    with mapping.open(encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            fields = line.rstrip("\r\n").split("\t")
            if len(fields) != 2 or len(fields[0]) != 1 or not fields[1]:
                raise ValueError(f"{mapping}:{number}: expected one input character and its candidates")
            source, candidates = fields
            if source in seen:
                raise ValueError(f"{mapping}:{number}: duplicate input character {source}")
            seen.add(source)
            choices = set(candidates)
            if len(choices) > 1:
                protected.update(char.encode("utf-8") for char in choices)
    if not seen:
        raise ValueError(f"{mapping}: empty mapping")
    return protected


def arpa_lines(file, protected):
    """Yield each line with its count-header match and 4-gram keep decision."""
    order = 0
    for number, line in enumerate(file, 1):
        text = line.strip(b" \t\r\n")
        section = SECTION.fullmatch(text)
        if section:
            order = int(section[1])
        elif text == b"\\end\\":
            order = 0
        elif order == 4 and text:
            fields = FIELD_SEPARATOR.split(text)
            if len(fields) != 5:
                raise ValueError(f"ARPA line {number}: expected a score and four tokens")
            yield line, None, any(token in protected for token in fields[1:])
            continue
        yield line, COUNT.fullmatch(line) if order == 0 else None, None


def prune(arpa, mapping, output):
    protected = protected_tokens(mapping)
    counts = {}
    seen = kept = 0
    with arpa.open("rb") as source:
        for _, count, keep in arpa_lines(source, protected):
            if count:
                order = int(count[2])
                if order in counts:
                    raise ValueError(f"ARPA: duplicate count for order {order}")
                counts[order] = int(count[4])
            if keep is not None:
                seen += 1
                kept += keep
        if set(counts) != {1, 2, 3, 4} or counts[4] != seen:
            raise ValueError("ARPA: expected a 4-gram model with a matching 4-gram count")
        if not kept:
            raise ValueError("No 4-grams would remain; check the model and mapping direction")

        source.seek(0)
        with output.open("xb") as target:
            for line, count, keep in arpa_lines(source, protected):
                if count and int(count[2]) == 4:
                    line = line[:count.start(4)] + str(kept).encode("ascii") + line[count.end(4):]
                if keep is not False:
                    target.write(line)
    return seen, kept


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mapping", type=Path, help="jianfan_all.txt or fanjian_all.txt")
    parser.add_argument("arpa", type=Path, help="uncompressed input ARPA from KenLM")
    parser.add_argument("output", type=Path, help="new pruned ARPA file")
    args = parser.parse_args()
    try:
        seen, kept = prune(args.arpa, args.mapping, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(f"Kept {kept:,} of {seen:,} 4-grams ({seen - kept:,} removed).")


if __name__ == "__main__":
    main()
