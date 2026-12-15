# Report: SP-165 — Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB)

| Field | Value |
|---|---|
| **Method ID** | **SP-165** |
| **Method Name** | Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) |
| **Layer** | absolute (sound production — Synthesis Engines) |
| **One-line Description** | Physical modeling of a glass harmonica (Franklin's armonica, 1761): thin spherical-shell modal resonators whose (2,0) azimuthal mode is self-excited by a Stribeck stick-slip friction model, with asymmetry-induced mode splitting (Δf ≈ 4–8 Hz) producing the characteristic beating. |
| **Summary table row** | `|| **SP-165** | Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) | **Synthesis Engines** | Friction-Driven Bowl Timbre / Stick-Slip Sustained Tones | Models a glass harmonica (Franklin's armonica, 1761) as a friction idiophone: each bowl is a thin spherical-shell modal resonator whose (2,0) azimuthal mode is self-excited by a Stribeck stick-slip friction model. Asymmetry-induced mode splitting (Δf ≈ 4–8 Hz) produces the characteristic beating. Nearly pure-tone spectrum (few overtones) with ethereal, flute-like sustain. $\mathcal{O}(N_{\text{modes}})$ per sample. Candidate: `sound/synthesis/glass_harmonica.py`. |` |
| **Standalone file** | `sound_method_SP-165_GH-FDB.md` |
| **Report file** | `report_SP-165.md` |
| **Candidate code path** | `sound/synthesis/glass_harmonica.py` |
| **Next free SP ID** | **SP-166** |

---

## Pre-existing SP state

- Methods DB: `/opt/data/projects/Research/CompositionMethods/methods_db.md`
- Line count BEFORE: **36901 lines** (verified: `wc -l` before append)
- Line count AFTER: **37143 lines** (verified: `wc -l` after append)
- Delta: **+242 lines** (1 summary table row + 241 lines detailed section)
- Highest existing SP-ID before addition: SP-164 (HPM)
- New SP-ID assigned: **SP-165** (next free after scan of summary table + file scan; sound_method files up to SP-164, report files up to SP-164 exist)

---

## Summary table update

### Insert details

The summary table row for SP-165 was inserted after the SP-164 row (line 400) and before the empty separator line, using `sed -i` (since the `patch` tool had LaTeX escaping conflicts with `\mathcal` and `\text`).

The row matches the column format of the existing Sound Production Methods Framework table:
- Column 1: Method ID (`**SP-165**`)
- Column 2: Method Name (`Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB)`)
- Column 3: Layer (`**Synthesis Engines**`)
- Column 4: Target Output (`Friction-Driven Bowl Timbre / Stick-Slip Sustained Tones`)
- Column 5: Description / Integration (full description with complexity + candidate path)

### Patch pitfalls encountered

1. **LaTeX double-escape in patch tool**: The `patch` tool interprets `\` as an escape character. When trying to match the existing SP-164 row which contains `$\\mathcal{O}(N_{\\text{notes}} \\cdot M)$`, the patch tool could not find a unique match because `\t` in `\text` was treated as a tab character. Switched to `sed -i` for the insertion.

2. **sed ate `\mathcal` backslash**: The initial `sed` insertion command dropped the `\` before `\mathcal` because `\` is special in sed replacement strings. Fixed with a second `patch` call to restore `$\mathcal{O}$`.

3. **sed converted `\t` to tab**: The sed command converted `\t` (in `\text`) to an actual tab character (ASCII 0x09). Fixed with a third `sed` call replacing the tab with `\text`.

---

## Detailed section appended

The complete detailed section for SP-165 was written to `_temp_sp165.md`, appended to `methods_db.md` via `cat`, and the temp file removed. The section appears at the end of the file (after all existing content).

The detailed section includes:
- **### Source** — 8 references (Rossing 2004, French 1983, Jundt 2006, Serafin 2002, Wilkerson 2002, Inácio 2006, Efimovskaya 2018, Smith 2010)
- **### Layer** — absolute (sound production — Synthesis Engines)
- **### Description** — glass harmonica history, physics, stick-slip friction mechanism, modal synthesis approach
- **### Technical Mechanics** — spherical shell modal decomposition, Stribeck friction equations, mode-coupled driving, mode splitting/beating, biquad resonator design, Python/NumPy implementation sketch
- **### Musical Elements Framework** — PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE table
- **### UnitMatrix Integration** — Voices (rows), Sections (columns), Cells (MusicUnit)
- **### Pitfalls** — 8 pitfalls documented

---

## Verification

```
$ wc -l /opt/data/projects/Research/CompositionMethods/methods_db.md
37143 /opt/data/projects/Research/CompositionMethods/methods_db.md

$ grep -n "SP-165" /opt/data/projects/Research/CompositionMethods/methods_db.md
401:  (summary table row)
37142: (detailed section header — "### SP-165: Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB)")

$ ls -la /opt/data/projects/Research/CompositionMethods/sound_method_SP-165_GH-FDB.md
(rw-r--r--, 16550 bytes)

$ ls -la /opt/data/projects/Research/CompositionMethods/report_SP-165.md
(this file)
```

---

## Technical mechanics summary

Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) combines:

1. **Spherical shell modal decomposition**: Bowl eigenmodes $(2,0)$, $(3,0)$, $(4,0)$ with frequencies $f_{(2,0)} \approx 0.27\,h/a^2 \sqrt{E/[\rho(1-\nu^2)]}$.

2. **Stribeck stick-slip friction**: $\mu(v_r) = \mu_k + (\mu_s - \mu_k) e^{-(|v_r|/v_s)^\delta}$ with wet-glass coefficients $\mu_s \approx 0.3$, $\mu_k \approx 0.1$.

3. **Mode-coupled driving**: $\ddot{q}_m + 2\zeta_m\omega_m\dot{q}_m + \omega_m^2 q_m = \phi_m(\theta) \cdot F_f(t)$ where friction force $F_f$ is distributed by mode shape $\phi_m$.

4. **Mode splitting doublets**: $f_{(n,0)} \rightarrow f_n^+, f_n^-$ with $\Delta f_n \approx 4\!-\!8$ Hz producing the characteristic beating.

5. **Parallel biquad resonator bank**: Per-mode second-order IIR filters with frequency-dependent $Q$.

Complexity: $\mathcal{O}(N_{\text{modes}})$ per sample per bowl, very low.

---

## Quirks and pitfalls hit

1. **LaTeX escaping hell**: The `patch` tool treats `\` as an escape character, making LaTeX content extremely difficult to match. The `\t` in `\text` was interpreted as a tab character. Solution: use `sed -i` for the summary row insertion, then fix the broken LaTeX in two additional passes.

2. **sed backslash stripping**: sed interprets `\` in replacement strings, so `$\mathcal{O}$` lost its `\` before `mathcal`. Fixed with a targeted `patch` call.

3. **Tab character in LaTeX**: The sed command inserted an actual ASCII tab character (0x09) where `\text` should be, because `\t` in sed means tab. Fixed with a second `sed` call to replace the tab with `\text`.

4. **Temp file workflow**: The write_file → cat → rm workflow for appending the detailed section worked smoothly. No issues with the cron-safe approach.

5. **File growth**: +242 lines, consistent with the detailed section size (~241 lines of content + 1 summary row).