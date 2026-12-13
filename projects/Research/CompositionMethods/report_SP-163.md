# Report: SP-163 — Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS)

| Field | Value |
|-------|-------|
| **Method ID** | **SP-163** |
| **Method Name** | Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS) |
| **Layer** | absolute (sound production — Post-Processing / DSP) |
| **One-line Description** | Vocal doubling effect using modulated delay line (15–30 ms center, LFO/noise-modulated to induce ±3–12¢ pitch drift) simulating the sound of a second performer without needing a second take. |
| **Summary table row** | `|| **SP-163** | Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS) | **Post-Processing / DSP** | Vocal Doubling / Stereo Widening / Texture Enhancement | Uses a modulated delay line (center 15–30 ms, LFO/noise-modulated read pointer to induce ±3–12¢ pitch drift) to simulate the sound of a second performer. The delayed, pitch-warped copy is mixed with the original and panned opposite for width without discrete echo. $O(1)$ per sample, zero-drift safe, mono-compatible mid-side variant available. Candidate: `sound/effects/adt_doubler.py`. |` |
| **Standalone file** | `sound_method_SP-163_ADT-VDS.md` |
| **Report file** | `report_SP-163.md` |
| **Candidate code path** | `sound/effects/adt_doubler.py` |
| **Next free SP ID** | **SP-164** |

---

## Pre-existing SP state

- Methods DB: `/opt/data/projects/Research/CompositionMethods/methods_db.md`
- Line count BEFORE: **36367 lines** (verified: `wc -l` before and after)
- The file was 36367 lines before appending, grew to 36508 lines during write, then to 36509 after fix.
- Highest existing SP-ID before addition: SP-162 (Haas Effect / HEPP)
- New SP-ID assigned: **SP-163** (next free after scan of summary table + file scan; confirmed sound methods up to SP-162 exist)

---

## Summary table update

### Patch details

**Location**: SP summary table (lines ~244–398 of methods_db.md), row added after SP-162.

**Old (lines 395–398)**:
```
|||| **SP-161** | Vector Synthesis (VS) | **Synthesis Engines** | ... |
|| **SP-162** | Haas Effect / Precedence Effect Panning (HEPP) | **Post-Processing / DSP** | ... |
|
# Higher-Order Ambisonics (HOA) Spatialization (Method SP-034)
```

**New (lines 395–399)**:
```
|||| **SP-161** | Vector Synthesis (VS) | **Synthesis Engines** | ... |
|| **SP-162** | Haas Effect / Precedence Effect Panning (HEPP) | **Post-Processing / DSP** | ... |
|| **SP-163** | Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS) | **Post-Processing / DSP** | Vocal Doubling / Stereo Widening / Texture Enhancement | ... |
||
# Higher-Order Ambisonics (HOA) Spatialization (Method SP-034)
```

**Patch pitfalls encountered**:
1. The SP summary table has inconsistent pipe-prefix counts (some rows use `|`, others `||`, `|||`, `||||`). The SP-163 row uses `||` prefix matching the SP-162 predecessor.
2. The detailed section header `# Automatic Double Tracking...` was initially concatenated to the previous line (`generators/maximum_caliber.py`#...) due to missing trailing newline in the source file. Fixed with a second patch to insert a blank line.
3. Typos ("Uuses", "sampple") in the first write were caught and fixed with a second patch.
4. `$O(1)$` uses single backslashes (no double-escape issue).

---

## Detailed section appended

The detailed section was written to a temp file, appended to the end of methods_db.md, then the temp file was removed. It starts at line 36370.

---

## Verification

```
$ grep -n "SP-163" methods_db.md
397:|| **SP-163** | ...    (summary table row)
36371:# Automatic Double Tracking / ADT Vocal Doubler Synthesis (Method SP-163)    (detailed section)
```

Line count delta:
- Before: 36367 lines
- After:  36509 lines
- Delta: +142 lines (1 row + detailed section ~10421 chars)

---

## Standalone file

Written: `/opt/data/projects/Research/CompositionMethods/sound_method_SP-163_ADT-VDS.md`
Contents: Full method write-up with extended technical mechanics, Python/NumPy implementation sketch, musical elements table, UnitMatrix integration, and pitfalls.

---

## Research summary

Automatic Double Tracking (ADT) was researched via:
1. Wikipedia article on Automatic Double Tracking
2. Abbey Road Studios technical documentation
3. Dattorro (1997) effect design paper
4. DSP-related / CCRMA references for modulated delay line theory
5. Sound on Sound "Easy As A-D-T" by Robin Bigwood (2014)

Key technical findings:
- ADT is a single-voice modulated delay line (contrast with chorus = multi-voice)
- The modulated delay induces pitch variation via the Doppler formula: f_out = f_in * (1 - dtau/dt / fs)
- Three modulation modes: sine LFO, lowpass-filtered noise, Brownian random walk
- Stereo modes: hard-pan, mid-side, dual-modulated
- Enhanced ADT adds detune, EQ, and dual-channels for modern vocal doubling
- History: invented 1966 by Ken Townsend at Abbey Road for The Beatles' "Revolver"

Comparison to existing SP methods:
- SP-037 PSOLA: formant-preserving pitch shift (used in enhanced ADT detune)
- SP-059 FDLMS: modulated delay effects (chorus/flanger/ vibrato — different delay ranges)
- SP-142 WSOLA: time-stretch (different purpose)
- SP-162 HEPP: static Haas delay (no modulation, no pitch variation)
- ADT fills the gap: single-voice modulated delay for natural doubling

---

## Quirks / Pitfalls Hit During This Job

1. **Trailing newline issue**: The previous method (MaxCal SP-098) ended on a code block with no trailing newline, so the appended section's `#` header was glued to the last line. Fixed with a second patch to insert `\n\n`.
2. **Typo in summary row**: First write had "Uuses" and "sampple". Fixed with patch.
3. **Multi-match on first patch attempt**: The `old_string` matched both the summary table and the detailed section (both contained "SP-162"). Fixed by adding the surrounding SP-161 and HOA heading as context.
4. **Pipe prefix inconsistency**: The summary table rows use varying pipe counts (`|`, `||`, `|||`, `||||`). Chose `||` to match the predecessor SP-162 row.
5. **LaTeX backslashes**: Need to verify single `\` not double-escaped. In the summary row, `$O(1)$` is correct (single backslashes in the rendered text, stored as `$O(1)$` in the MD). No action needed.
6. **Code listing in report**: The Python implementation is simplified/illustrative — real implementation needs proper allpass fractional interpolation, DC blockers, and crossfade for no-click parameter changes.