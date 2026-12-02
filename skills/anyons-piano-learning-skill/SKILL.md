---
name: anyons-piano-learning-skill
description: >-
  Guides piano beginners to learn any favorite song from uploaded Jianpu (numbered notation)
  or Grand Staff (五线谱) sheet music images by accurately analyzing the score, applying
  Central Conservatory of Music (中央音乐学院, CCOM) notation, fingering, pedaling, and expression
  standards, validating every measure for exact pitch and rhythm accuracy, and generating a
  high-definition interactive SVG piano score with click-to-play audio, dual Staff/Jianpu view,
  hands-separate practice, A-B looping, and live piano keyboard visualization. Use whenever
  the user uploads a piano sheet image (Jianpu or Staff) or asks to turn a song/sheet into a
  beginner-friendly, click-to-play interactive piano score.
---

# Anyons' Piano Learning Skill

Help beginner pianists learn the songs they genuinely love — accurately, musically, and without bad habits. This skill converts uploaded **简谱 (Numbered Musical Notation)** or **五线谱 (Grand Staff)** sheet images into a **Central Conservatory of Music (中央音乐学院, CCOM)-compliant, HD vector SVG interactive piano score** where every measure can be clicked to play immediately, with verified pitch accuracy and exact rhythm.

## Core Quality Commitments (Non-Negotiable)

1. **声调标准（Pitch Accuracy）**：Strict key-signature fidelity (`1 = X` movable-Do for Jianpu; fixed-pitch key signature + bar-scoped accidentals for Staff). Zero off-by-one-semitone or octave-drift errors.
2. **节拍正确（Rhythm Integrity）**：Every single measure, for BOTH Right Hand and Left Hand, must sum to the exact declared beats per measure (e.g., `4.0` in `4/4`, `3.0` in `3/4`, `2.0` in `2/4`, `3.0` quarter-beats / `6.0` eighth-beats in `6/8`).
3. **中央音乐学院标准（CCOM Standard）**：Enforce CCOM conventions for Grand Staff brace, clefs, stem direction, beat beaming, bar-scoped accidentals, beginner fingerings (`1–5`), syncopated pedal markings (`Ped. ... *`), dynamics (`ppp`–`ff`), articulations (`.`, `-`, `>`, slur), and Italian tempo terms.
4. **验证先行（Validate Before Delivery）**：NEVER deliver an interactive HTML score before passing `scripts/validate_score.py` with **0 errors**.

---

## Step-by-Step Workflow

### Step 1: Inspect & Transcribe the Uploaded Sheet Image(s)

Read [references/sheet-image-ocr-workflow.md](./references/sheet-image-ocr-workflow.md) before transcribing multi-system or dense sheet images.

1. **Identify Sheet Type & Header Metadata**:
   - Determine whether the uploaded image(s) are **简谱**, **五线谱 (Grand Staff)**, or **简五对照谱**.
   - Extract exact **Title**, **Composer / Artist**, **Key Signature** (count sharps/flats carefully on Staff; read `1 = X` on Jianpu), **Time Signature** (`4/4`, `3/4`, `2/4`, `6/8`), and **Tempo** (`♩ = BPM` + Italian term).
   - If the image is low-resolution, multi-page, or has tiny octave dots / ledger lines / 16th-note beams, crop each system to a zoomed image first and inspect every system individually — never guess blurry symbols.
2. **Transcribe Measure-by-Measure (RH & LH Simultaneously)**:
   - Record every measure's Right Hand (`rh`) and Left Hand (`lh`) events strictly in beat order.
   - Track **cross-bar ties** (`tieStart` / `tieEnd`), **bar-scoped accidentals** (reset at every barline unless tied across the barline!), **repeat signs / volta endings** (`1.`, `2.` — unroll repeats cleanly into linear playable measures so click-to-play works seamlessly!), and **lyrics** if present.
   - Check every measure's beat sum mentally as you transcribe; if a measure does not add up to the time signature, re-inspect that exact measure in the image immediately before moving on.
3. **Clarify Ambiguities Only When Truly Blocked**:
   - If an uploaded image is cut off, unreadable, or missing pages, inform the user clearly which measure/page is obscured and ask for a clearer photo rather than inventing missing music.

---

### Step 2: Apply Central Conservatory of Music (CCOM) Pedagogical Markup

Read [references/ccom-notation-standard.md](./references/ccom-notation-standard.md) for the complete CCOM specification.

1. **Preserve Original Musical Markings**: Keep all original dynamics, articulations, fingerings, pedal markings, and phrasing slurs from the uploaded score.
2. **Enrich Missing Beginner Aids (Without Overcrowding)**:
   - **Fingerings (`1`–`5`)**: Add CCOM-standard fingerings on phrase starts, hand-position shifts, thumb-under (穿指) / cross-over (跨指) transitions, and chords. Never force awkward spans (`> 8th` for beginners; warn or re-voice/roll if unavoidable).
   - **Pedaling (`Ped. ... *`)**: Add clean syncopated damper pedal markings aligned with harmonic changes (one pedal change per chord; clear before dissonant passing bass notes).
   - **Dynamics & Tempo Terms**: Ensure every major section has an explicit dynamic (`p`, `mp`, `mf`, `f`, etc.) and expressive guidance (`Andante`, `cresc.`, `rit.`, `a tempo`).
   - **Practice Tips**: Write 2–4 concise, beginner-actionable practice tips tailored to the specific piece (e.g., which bars need slow hands-separate practice, thumb-under pivot points, pedal change timing).

---

### Step 3: Encode Structured `SCORE_DATA` JSON & Render Interactive HTML

Read [references/score-schema-spec.md](./references/score-schema-spec.md) for the exact field schema.

1. **Copy the Production Template**: Start from [resources/interactive-sheet-template.html](./resources/interactive-sheet-template.html).
2. **Replace the `SCORE_DATA` Object**:
   - Populate `meta` (`title`, `subtitle`, `key`, `timeSig`, `bpm`, `tempoTerm`, `defaultView`: `"staff"` if source was 五线谱 or `"jianpu"` if source was 简谱 — user can always toggle freely between both!).
   - Populate `sections` (named logical sections for one-click section jump & A–B loop selection).
   - Populate `measures` using exact **absolute concert pitch tokens** (e.g., `"C4"`, `"F#4"`, `"Bb3"`, `"R"` for rest) so that:
     - **五线谱大谱表视图** renders exact fixed-pitch treble/bass staff notation with CCOM key signature, ledger lines, stem directions, beat beams, accidentals, fingerings, articulations, slurs, ties, and `Ped. *` markings;
     - **简谱视图** automatically derives 100% accurate movable-Do scale degrees (`1`–`7`, `#`/`♭`, high/low octave dots) from the same concert pitches and key signature — mathematically guaranteeing both views are always in perfect pitch sync!
     - **Web Audio 钢琴合成器** synthesizes true equal-temperament A4=440Hz piano tone with click-to-play from any measure, A–B loop, hands-separate solo/mute, adjustable tempo, real-time transposition, metronome, and live visual piano keyboard illumination!
3. **Output Location**:
   - Save the generated interactive `.html` file as a standalone artifact (or workspace file requested by the user) with a clean filename like `<song_slug>_interactive_piano.html`.

---

### Step 4: Mandatory Automated Quality Gate

Run [scripts/validate_score.py](./scripts/validate_score.py) against the generated HTML file BEFORE replying to the user:

```bash
python skills/anyons-piano-learning-skill/scripts/validate_score.py <path_to_generated.html>
```

Verify the output reports **`ERRORS: 0`**. If ANY error or critical warning appears:
- **Beat sum mismatch** → Re-check the flagged measure against the original sheet image and fix note/rest durations.
- **Tie pitch mismatch / dangling tie** → Fix `tieStart` / `tieEnd` pitch pairing across the flagged barline.
- **Chord ordering or out-of-range pitch** → Sort chord notes low-to-high and verify octave against clef/dots.
- **Invalid fingering or unclosed pedal** → Fix fingering to `1`–`5` and ensure every `ped: "down"` has a matching `"change"` / `"up"`.
- Re-run `validate_score.py` until **`ERRORS: 0`**.

---

### Step 5: Deliver & Guide the Beginner

Present the clickable link to the generated interactive piano score, briefly summarize:
1. Detected key, time signature, tempo, total measures, and section breakdown.
2. Key CCOM annotations added (fingerings, pedal strategy, dynamics) and any tricky measures beginners should slow-practice with the A–B Loop and Hands-Separate controls.
3. Invite the user to click-test any section and report any measure they'd like simplified (e.g., C-major transposition or simplified left-hand accompaniment).
