# Report: SP-162 — Haas Effect / Precedence Effect Panning (HEPP)

| Field | Value |
|-------|-------|
| **Method ID** | **SP-162** |
| **Method Name** | Haas Effect / Precedence Effect Panning (HEPP) |
| **Layer** | absolute (sound production — Post-Processing / DSP) |
| **One-line Description** | Psychoacoustic stereo widening via the precedence effect: delaying one channel by 1–40 ms creates perceived width without audible echo. |
| **Summary table row** | `| **SP-162** | Haas Effect / Precedence Effect Panning (HEPP) | **Post-Processing / DSP** | Stereo Widening / Psychoacoustic Spatialization | Exploits the precedence effect (Haas 1951) to widen mono signals: delaying one channel by 1–40 ms tricks the ear into perceiving a single fused sound whose apparent width and spaciousness increase. $O(1)$ per sample, zero-drift safe. Mid-side variant preserves mono compatibility. Candidate: `sound/effects/haas_effect.py`. |` |
| **Standalone file** | `sound_method_SP-162_HEPP.md` |
| **Report file** | `report_SP-162.md` |
| **Candidate code path** | `sound/effects/haas_effect.py` (existing: `sound/effects/haas_zone.py` provides extended multi-tap modulated variant) |
| **Next free SP ID** | **SP-163** |

---

## Pre-existing SP state

- Methods DB: `/opt/data/projects/Research/CompositionMethods/methods_db.md`
- Line count BEFORE: **36163 lines**
- Line count AFTER: **36282 lines** (delta: +119 lines)
- Highest existing SP-ID before addition: SP-161 (Vector Synthesis)
- New SP-ID assigned: **SP-162** (next free after scan of summary table + file scan)

---

## Summary table update

### Patch details

**Location**: SP summary table (lines 243–395 of methods_db.md), row added after SP-161.

**Before patch**:
```
||| **SP-161** | Vector Synthesis (VS) | **Synthesis Engines** | ... |
|||
# Higher-Order Ambisonics (HOA) Spatialization (Method SP-034)
```

**After patch**:
```
||| **SP-161** | Vector Synthesis (VS) | **Synthesis Engines** | ... |
| **SP-162** | Haas Effect / Precedence Effect Panning (HEPP) | **Post-Processing / DSP** | Stereo Widening / Psychoacoustic Spatialization | ... |
|
# Higher-Order Ambisonics (HOA) Spatialization (Method SP-034)
```

**Patch pitfalls encountered**:
1. The SP summary table has inconsistent pipe-prefix counts (some rows use `|`, others `||`, `|||`, `||||`). The SP-162 row uses single `|` prefix matching the majority of recent entries.
2. LaTeX backslashes: all `\` are single (no double-escape issue — the content uses no LaTeX that would trigger this).
3. Verified row starts with exactly `| **SP-162** |` (no `||` prefix).

---

## Detailed section appended

The detailed section was written to a temp file and appended to the end of methods_db.md:

```
# Haas Effect / Precedence Effect Panning (Method SP-162)

### Source
### Layer
### Description
### Technical Mechanics
### Musical Elements Framework
### UnitMatrix Integration
### Pitfalls
```

**Append method**: `write_file` → `cat _temp_sp162.md >> methods_db.md` → `rm _temp_sp162.md`
**Detailed section location**: Line 36165 of methods_db.md (verified via `grep -n "SP-162"`)

---

## Verification

```bash
$ grep -n "SP-162" methods_db.md
395:| **SP-162** | Haas Effect / Precedence Effect Panning (HEPP) | ...   (summary table row)
36165:# Haas Effect / Precedence Effect Panning (Method SP-162)          (detailed section)
```

Both summary row and detailed section confirmed present.

---

## Technical Mechanics Summary

- **Psychoacoustic basis**: Precedence effect (Haas 1951, Wallach 1949) — two identical sounds within 1–40 ms fuse into one, localized by first arrival.
- **Core DSP**: Single-sample-rate delay on one channel with fractional-delay linear interpolation.
- **Complexity**: $O(1)$ per sample.
- **Key parameters**: delay_ms (1–40), gain (0.5–2.0), mode (simple/mid_side/crossfeed), lowpass_hz.
- **Mono compatibility**: Mid-side mode preserves L+R unchanged → zero comb filtering on mono fold-down.
- **Comb filter (simple mode)**: $|H(f)| = \sqrt{1+g^2+2g\cos(2\pi f\Delta)}$, notches at $(2k+1)/2\Delta$.
- **Mitigations**: mid-side mode, lowpass filter on delayed copy, crossfeed, wet/dry blend.

---

## Quirks and Pitfalls Hit

1. **Pipe prefix inconsistency**: The SP summary table has wildly inconsistent leading pipe counts. Some rows use single `|`, others `||`, `|||`, or `||||`. I standardized on single `|` for the new row.
2. **No LaTeX double-escape issue**: The new method description doesn't contain LaTeX math expressions that would trigger the `\\`→`\\\\` double-escaping bug.
3. **Mono compatibility**: The biggest practical pitfall of the Haas effect — documented in full with mitigation strategies.
4. **Headphone vs. loudspeaker**: The effect sounds different on headphones (no crosstalk) — documented the crossfeed workaround.
5. **Existing implementation**: `sound/effects/haas_zone.py` already exists but implements an extended multi-tap modulated version (Verbos-inspired). The core Haas effect is simpler. Candidate path `sound/effects/haas_effect.py` for a clean implementation.
