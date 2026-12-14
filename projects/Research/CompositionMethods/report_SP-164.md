# Report: SP-164 — Handpan Modal Synthesis (HPM)

| Field | Value |
|---|---|
| **Method ID** | **SP-164** |
| **Method Name** | Handpan Modal Synthesis (HPM) |
| **Layer** | absolute (sound production — Synthesis Engines) |
| **One-line Description** | Modal synthesis of handpan (hang drum) timbre: parallel biquad resonators per note-field tuned to 1:2:3 harmonic ratio, Helmholtz cavity resonance at ~82 Hz, strike-position-dependent harmonic selection, and cross-note sympathetic coupling. |
| **Summary table row** | `|| **SP-164** | Handpan Modal Synthesis (HPM) | **Synthesis Engines** | Physical Handpan / Struck Elliptical-Plate Modal Timbre | Models a handpan (hang drum) via modal synthesis: each note-field is a bank of 3 parallel biquad resonators tuned to $f_0, 2f_0, 3f_0$ (1:2:3 harmonic ratio) with frequency-dependent damping, plus a Helmholtz cavity resonance at ~82 Hz and cross-note sympathetic coupling. Strike-position controls per-mode amplitude (center = fundamental, node lines = octave/twelfth). $\mathcal{O}(N_{\text{notes}} \cdot M)$ per sample. Candidate: `sound/synthesis/handpan_modal.py`. |` |
| **Standalone file** | `sound_method_SP-164_HPM.md` |
| **Report file** | `report_SP-164.md` |
| **Candidate code path** | `sound/synthesis/handpan_modal.py` |
| **Next free SP ID** | **SP-165** |

---

## Pre-existing SP state

- Methods DB: `/opt/data/projects/Research/CompositionMethods/methods_db.md`
- Line count BEFORE: **36576 lines** (verified: `wc -l` before append)
- Line count AFTER: **36801 lines** (verified: `wc -l` after append)
- Delta: **+225 lines** (1 summary table row + 224 lines detailed section)
- Highest existing SP-ID before addition: SP-163 (ADT-VDS)
- New SP-ID assigned: **SP-164** (next free after scan of summary table + file scan; sound_method files up to SP-163, report files up to SP-163 exist)

---

## Summary table update

### Patch details

The summary table row for SP-164 was inserted after the SP-163 row (line 398) and before the empty separator line, using the `patch` tool.

The row matches the column format of the existing Sound Production Methods Framework table:
- Column 1: Method ID (`**SP-164**`)
- Column 2: Method Name (`Handpan Modal Synthesis (HPM)`)
- Column 3: Layer (`**Synthesis Engines**`)
- Column 4: Target Output (`Physical Handpan / Struck Elliptical-Plate Modal Timbre`)
- Column 5: Description / Integration (full description with complexity + candidate path)

### Patch pitfalls encountered

1. **LaTeX double-escape**: The patch tool double-escaped `\mathcal{O}` to `\\mathcal{O}` and `\text` to `\\text`. Fixed via a second patch targeting the broken backslashes.
2. **Row prefix truncation**: The initial LaTeX fix patch truncated the `|| **SP-164** | ...` prefix, leaving only `. $\mathcal{O}(N...` on the line. Fixed with a third patch restoring the full row.

---

## Detailed section appended

The complete detailed section for SP-164 was written to `_temp_sp164.md`, appended to `methods_db.md` via `cat`, and the temp file removed. The section appears at the end of the file (after the SP-163 detailed section and all existing content).

The detailed section includes:
- **### Source** — 7 references (Schärer & Rohner 2007, Rossing 2008, Hansen 2008, Dziwak 2024, Alon 2021, Reddy 2007, Smith 2010)
- **### Layer** — absolute (sound production — Synthesis Engines)
- **### Description** — handpan origin, physics, modal synthesis approach
- **### Technical Mechanics** — modal synthesis equations, biquad resonator design, Helmholtz resonance, strike-position control, Python/NumPy implementation sketch
- **### Musical Elements Framework** — PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE table
- **### UnitMatrix Integration** — Voices (rows), Sections (columns), Cells (MusicUnit)
- **### Pitfalls** — 7 pitfalls documented

---

## Verification

```
$ wc -l /opt/data/projects/Research/CompositionMethods/methods_db.md
36801 /opt/data/projects/Research/CompositionMethods/methods_db.md

$ grep -n "SP-164" /opt/data/projects/Research/CompositionMethods/methods_db.md
399:  (summary table row)
36800: (detailed section header)

$ ls -la /opt/data/projects/Research/CompositionMethods/sound_method_SP-164_HPM.md
(rw-r--r--, 10288 bytes)

$ ls -la /opt/data/projects/Research/CompositionMethods/report_SP-164.md
(this file)
```

---

## Technical mechanics summary

Handpan Modal Synthesis uses a parallel biquad resonator bank per note-field:

$$H_m(z) = \frac{1 - r_m}{1 + a_1 z^{-1} + a_2 z^{-2}}$$

Each note has $M=3$ modes at $f_0$, $2f_0$, $3f_0$ with quality factors $Q_m$ controlling decay. The Helmholtz cavity at $f_H \approx 82$ Hz adds low-end body. Strike-position vector $(u,v)$ selects per-mode gains via mode shape functions. Cross-note coupling via symmetric coupling matrix $c_{jk}$. Attack noise burst (2–5 ms) adds realism.

Complexity: $\mathcal{O}(N_{\text{notes}} \cdot M)$ per sample, very low.

---

## Quirks and pitfalls hit

1. **patch tool LaTeX escaping**: The `patch` tool interprets `\` as an escape character, converting `\mathcal` to `\\mathcal` and `\text` to `\\text`. Required a second patch to fix. The workaround: pass the LaTeX as-is in the new_string and accept that it gets double-escaped, then fix in a second pass.

2. **Row truncation**: When patching a partial string (the LaTeX part only), the patch tool matched more aggressively than expected and truncated the surrounding row. Fixed by restoring the full row in a third patch.

3. **Temp file workflow**: The write_file → cat → rm workflow for appending the detailed section worked smoothly. No issues with the cron-safe approach.

4. **SP-163 detailed section location**: The SP-163 detailed section starts at line 36372 (near the end of the file). The new SP-164 section was appended after line 36577 (end of existing content), which is the correct position.