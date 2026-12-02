#!/usr/bin/env python3
"""
Anyons' Piano Learning Skill — Automated Score Validator (CCOM Standard)

Zero-dependency Python 3 quality gate for interactive piano score HTML files
(or raw SCORE_DATA JSON files). Ensures strict pitch accuracy, exact beat
conservation per measure, valid ties/slurs/fingerings/pedals, and beginner-
friendly playability before delivering a score to a learner.

Usage:
    python validate_score.py <path/to/score.html | path/to/score.json>
"""

import json
import math
import re
import sys
from pathlib import Path

VALID_KEYS = {"C", "G", "D", "A", "E", "B", "F#", "F", "Bb", "Eb", "Ab", "Db", "Gb"}
TIME_SIG_BEATS = {"4/4": 4.0, "3/4": 3.0, "2/4": 2.0, "6/8": 3.0}
VALID_DURATIONS = {0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0}
VALID_ARTICULATIONS = {"", "staccato", "tenuto", "accent"}
VALID_PEDAL_TYPES = {"down", "change", "up"}
LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
NOTE_RE = re.compile(r"^([A-G])([#b]?)([0-8])$")
SCRIPT_JSON_RE = re.compile(
    r'<script\s+id=["\']score-data["\']\s+type=["\']application/json["\']\s*>([\s\S]*?)</script>',
    re.IGNORECASE,
)


def parse_note(token: str):
    if token in ("R", "0"):
        return None
    m = NOTE_RE.match(token)
    if not m:
        raise ValueError(f"Invalid concert pitch token: {token!r} (expected e.g. 'C4', 'F#4', 'Bb3', or 'R')")
    letter, acc, oct_s = m.group(1), m.group(2), int(m.group(3))
    shift = 1 if acc == "#" else (-1 if acc == "b" else 0)
    return (oct_s + 1) * 12 + LETTER_PC[letter] + shift


def load_score_data(file_path: Path) -> dict:
    raw = file_path.read_text(encoding="utf-8")
    if file_path.suffix.lower() == ".json":
        return json.loads(raw)
    match = SCRIPT_JSON_RE.search(raw)
    if not match:
        raise ValueError('Could not find <script id="score-data" type="application/json"> block in HTML file.')
    return json.loads(match.group(1))


def validate(data: dict):
    errors = []
    warnings = []

    meta = data.get("meta")
    measures = data.get("measures")
    sections = data.get("sections", [])

    if not isinstance(meta, dict):
        return ["Missing or invalid 'meta' object."], warnings
    if not isinstance(measures, list) or len(measures) == 0:
        return ["Missing or empty 'measures' array."], warnings

    # 1. Validate meta
    key = meta.get("key")
    if key not in VALID_KEYS:
        errors.append(f"Invalid meta.key={key!r}. Allowed: {sorted(VALID_KEYS)}")

    time_sig = meta.get("timeSig")
    if time_sig not in TIME_SIG_BEATS:
        errors.append(f"Invalid meta.timeSig={time_sig!r}. Allowed: {sorted(TIME_SIG_BEATS)}")
        beats_per_measure = 4.0
    else:
        beats_per_measure = TIME_SIG_BEATS[time_sig]

    bpm = meta.get("bpm")
    if not isinstance(bpm, (int, float)) or not (30 <= bpm <= 220):
        errors.append(f"Invalid meta.bpm={bpm!r} (expected 30..220).")

    # 2. Validate sections
    total_m = len(measures)
    for idx, sec in enumerate(sections):
        s, e = sec.get("start"), sec.get("end")
        if not (isinstance(s, int) and isinstance(e, int) and 1 <= s <= e <= total_m):
            errors.append(f"Section #{idx + 1} ({sec.get('name')}) has invalid range {s}..{e} (total measures: {total_m}).")

    # 3. Measure-by-measure mathematical & CCOM validation
    pending_tie = {"rh": None, "lh": None}
    pending_slur = {"rh": None, "lh": None}
    pedal_open = False

    for i, m in enumerate(measures):
        expected_num = i + 1
        mnum = m.get("num")
        if mnum != expected_num:
            errors.append(f"Measure index {i}: expected num={expected_num}, got {mnum}.")

        # Check chords beat range
        for ch in m.get("chords", []):
            cb = ch.get("beat", -1)
            if not (isinstance(cb, (int, float)) and 0 <= cb < beats_per_measure):
                errors.append(f"m.{mnum}: chord {ch!r} beat out of range [0, {beats_per_measure}).")

        # Check pedal events (CCOM Ped. ... * pairing)
        peds = sorted(m.get("pedal", []), key=lambda p: p.get("beat", 0))
        for p in peds:
            pb = p.get("beat", -1)
            pt = p.get("type")
            if pt not in VALID_PEDAL_TYPES:
                errors.append(f"m.{mnum}: invalid pedal type {pt!r}.")
            if not (isinstance(pb, (int, float)) and 0 <= pb <= beats_per_measure):
                errors.append(f"m.{mnum}: pedal beat {pb} out of range [0, {beats_per_measure}].")
            if pt == "down":
                pedal_open = True
            elif pt == "change":
                if not pedal_open:
                    warnings.append(f"m.{mnum} beat {pb}: pedal 'change' used without prior 'down'.")
                pedal_open = True
            elif pt == "up":
                if not pedal_open:
                    warnings.append(f"m.{mnum} beat {pb}: pedal 'up' (*) without prior 'down'.")
                pedal_open = False

        # Validate both hands
        for hand in ("rh", "lh"):
            evs = m.get(hand)
            if not isinstance(evs, list) or len(evs) == 0:
                errors.append(f"m.{mnum} {hand.upper()}: missing or empty event list.")
                continue

            beat_sum = 0.0
            for j, ev in enumerate(evs):
                notes = ev.get("n")
                dur = ev.get("d")
                if not isinstance(notes, list) or len(notes) == 0:
                    errors.append(f"m.{mnum} {hand.upper()} ev#{j}: missing note list 'n'.")
                    continue
                if not isinstance(dur, (int, float)) or dur <= 0:
                    errors.append(f"m.{mnum} {hand.upper()} ev#{j}: invalid duration {dur!r}.")
                    continue
                if dur not in VALID_DURATIONS:
                    warnings.append(f"m.{mnum} {hand.upper()} ev#{j}: non-standard duration {dur} (prefer {sorted(VALID_DURATIONS)}).")

                # Parse pitches & check MIDI range + ascending chord order
                midis = []
                is_rest = False
                for tok in notes:
                    try:
                        midi = parse_note(tok)
                    except ValueError as exc:
                        errors.append(f"m.{mnum} {hand.upper()} ev#{j}: {exc}")
                        continue
                    if midi is None:
                        is_rest = True
                    else:
                        if not (21 <= midi <= 108):
                            errors.append(f"m.{mnum} {hand.upper()} ev#{j}: pitch {tok} (MIDI {midi}) outside 88-key piano [21..108].")
                        midis.append(midi)

                if is_rest and len(midis) > 0:
                    errors.append(f"m.{mnum} {hand.upper()} ev#{j}: cannot mix rest 'R' with pitched notes {notes}.")

                for k in range(1, len(midis)):
                    if midis[k] <= midis[k - 1]:
                        errors.append(f"m.{mnum} {hand.upper()} ev#{j}: chord notes must be strictly ascending low->high: {notes}.")

                # Beginner hand-span check (> octave = 12 semitones)
                if len(midis) >= 2 and (midis[-1] - midis[0]) > 12:
                    warnings.append(
                        f"m.{mnum} {hand.upper()} ev#{j}: chord span {midis[-1] - midis[0]} semitones ({notes}) exceeds 1 octave; verify beginner playability."
                    )

                # Sub-beat boundary check for clean CCOM beaming
                if dur < 1.0:
                    b_start = math.floor(beat_sum + 1e-6)
                    b_end = math.floor(beat_sum + dur - 1e-6)
                    if b_start != b_end:
                        errors.append(
                            f"m.{mnum} {hand.upper()} ev#{j}: sub-beat note (d={dur} at beat {beat_sum}) crosses integer beat boundary; split with tieStart/tieEnd."
                        )

                # Fingering check (CCOM 1..5)
                fing = ev.get("f")
                if fing is not None:
                    if not isinstance(fing, list) or len(fing) > len(notes):
                        errors.append(f"m.{mnum} {hand.upper()} ev#{j}: invalid fingering array {fing!r}.")
                    else:
                        for fn in fing:
                            if not (isinstance(fn, int) and 1 <= fn <= 5):
                                errors.append(f"m.{mnum} {hand.upper()} ev#{j}: fingering {fn!r} must be integer 1..5.")

                # Articulation check
                art = ev.get("art", "")
                if art not in VALID_ARTICULATIONS:
                    errors.append(f"m.{mnum} {hand.upper()} ev#{j}: unknown articulation {art!r}.")

                # Tie continuity & exact pitch match
                tie_start = bool(ev.get("tieStart"))
                tie_end = bool(ev.get("tieEnd"))
                if tie_end:
                    if pending_tie[hand] is None:
                        errors.append(f"m.{mnum} {hand.upper()} ev#{j}: tieEnd without matching prior tieStart.")
                    elif pending_tie[hand] != midis:
                        errors.append(
                            f"m.{mnum} {hand.upper()} ev#{j}: tie pitch mismatch (prev MIDI {pending_tie[hand]} vs cur MIDI {midis})."
                        )
                    pending_tie[hand] = None
                elif pending_tie[hand] is not None:
                    errors.append(f"m.{mnum} {hand.upper()} ev#{j}: previous tieStart was not closed by tieEnd.")
                    pending_tie[hand] = None

                if tie_start:
                    if not midis:
                        errors.append(f"m.{mnum} {hand.upper()} ev#{j}: cannot start tie on a rest.")
                    else:
                        pending_tie[hand] = midis

                # Slur pairing check
                if ev.get("slurStart"):
                    if pending_slur[hand] is not None:
                        warnings.append(f"m.{mnum} {hand.upper()} ev#{j}: nested slurStart before prior slur closed (from m.{pending_slur[hand]}).")
                    pending_slur[hand] = mnum
                if ev.get("slurEnd"):
                    if pending_slur[hand] is None:
                        warnings.append(f"m.{mnum} {hand.upper()} ev#{j}: slurEnd without matching slurStart.")
                    pending_slur[hand] = None

                beat_sum += dur

            if abs(beat_sum - beats_per_measure) > 1e-6:
                errors.append(
                    f"m.{mnum} {hand.upper()}: beat sum = {beat_sum:.4f} (expected {beats_per_measure:.4f} for {time_sig})."
                )

    for hand in ("rh", "lh"):
        if pending_tie[hand] is not None:
            errors.append(f"Dangling unclosed tieStart at end of score ({hand.upper()}).")
        if pending_slur[hand] is not None:
            warnings.append(f"Unclosed slurStart from m.{pending_slur[hand]} ({hand.upper()}).")

    if pedal_open:
        warnings.append("Damper pedal ('down'/'change') was not explicitly released with '*' ('up') at end of score.")

    return errors, warnings


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_score.py <path/to/score.html | score.json>")
        sys.exit(2)

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"ERROR: File not found: {target}")
        sys.exit(2)

    try:
        data = load_score_data(target)
    except Exception as exc:
        print(f"ERROR: Failed to parse score data: {exc}")
        sys.exit(1)

    errors, warnings = validate(data)
    meta = data.get("meta", {})
    print("=== Anyons' Piano Learning Skill — Score Validation Report ===")
    print(f"File     : {target.name}")
    print(f"Title    : {meta.get('title', 'N/A')}")
    print(f"Key/Time : 1={meta.get('key', '?')} | {meta.get('timeSig', '?')} | BPM={meta.get('bpm', '?')}")
    print(f"Measures : {len(data.get('measures', []))}")
    print(f"ERRORS   : {len(errors)}")
    print(f"WARNINGS : {len(warnings)}")

    if errors:
        print("\n[ERRORS — MUST FIX BEFORE DELIVERY]")
        for e in errors:
            print(f"  - {e}")
    if warnings:
        print("\n[WARNINGS — REVIEW RECOMMENDED]")
        for w in warnings:
            print(f"  - {w}")

    if not errors:
        print("\nPASS: Pitch accuracy, beat conservation, and CCOM structural checks succeeded!")
        sys.exit(0)
    sys.exit(1)


if __name__ == "__main__":
    main()
