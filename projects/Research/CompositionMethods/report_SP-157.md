# Report: Sound Production Method SP-157 — Through-Zero Flanging / Barberpole Flanging (TZFL)

**Generated:** 2026-12-07  
**Layer:** absolute (Post-Processing / DSP)  
**Candidate code path:** `sound/effects/through_zero_flanger.py`

---

## Summary

| Field | Value |
|---|---|
| **SP ID** | 157 |
| **Method Name** | Through-Zero Flanging / Barberpole Flanging (TZFL) |
| **Layer** | absolute — Sound Production (Post-Processing / DSP) |
| **One-line Description** | Synchronized dual flanger with crossfade switching between two delay lines to produce an endless ascending/descending comb filter sweep — the flanging analogue of the Shepard-Risset glissando. |
| **Summary Table Row** | `|| **SP-157** | Through-Zero Flanging / Barberpole Flanging (TZFL) | **Post-Processing / DSP** | Infinite Spectral Notch Sweep / Barberpole Illusion | Synchronized dual flanger with crossfade switching between two delay lines to produce an endless ascending/descending comb filter sweep — the flanging analogue of the Shepard-Risset glissando. Three architectures: (1) synchronized dual flanger with 90°-offset LFOs and crossfade (primary), (2) cascaded parametric notch filters one octave apart (barberpole phaser), (3) SSB modulation with delay (Bode barberpole). Fractional delay eliminates zipper noise. $O(1)$ per sample per delay line; sample-count preserving, zero-drift safe. Candidate: `sound/effects/through_zero_flanger.py`. |` |
| **Line Count Before** | 34805 (methods_db.md) |
| **Line Count After** | 35024 (methods_db.md) |
| **Line Count Delta** | +219 lines (detailed section + summary row) |
| **Standalone File** | `/opt/data/projects/Research/CompositionMethods/sound_method_SP-157_TZFL.md` |
| **Report File** | `/opt/data/projects/Research/CompositionMethods/report_SP-157.md` |
| **Next Free SP ID** | 158 (if using max+1 convention; SP-158 not yet assigned) |

---

## Detailed Section Text (as appended)

```
# Sound Production Method SP-157 — Through-Zero Flanging / Barberpole Flanging (TZFL)

### Source
Esqueda, F., Välimäki, V., & Parker, J. (2015). "Barberpole Phasing and Flanging Illusions." *Proc. Int. Conf. Digital Audio Effects (DAFx-15)*, Madrid, Spain, pp. 1–12.  
Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed., Ch. 3: "Modulation and Delay Line Based Audio Effects." Wiley.  
Eventide (1976). *Instant Flanger User Guide*. Eventide Inc., NY.

### Layer
**absolute** — Sound Production (Post-Processing / DSP). Operates on a rendered sample buffer as a zero-drift-safe, sample-count preserving insert effect.

### Description
Through-Zero Flanging (TZFL), also known as Barberpole Flanging, is a modulation effect that creates an *infinite* ascending or descending spectral notch sweep — the comb-filter analogue of the Shepard-Risset endless glissando. Unlike a conventional flanger where the notches oscillate back and forth (LFO sweep), TZFL uses two synchronized delay lines with crossfade switching so the delay length *never* reverses direction. The delay **wraps around** at its boundaries, and the crossfade hides the discontinuity, producing a seamless endless sweep in one direction. The effect is most dramatic on dense-spectrum sources (distorted guitar, noise, drum loops, pads) and creates a surreal "jet-engine" or "barberpole" spatial illusion that feels like the frequency notches are climbing forever.

Three implementation architectures exist:
1. **Synchronized Dual Flanger** (Esqueda–Välimäki 2015) — two parallel comb filters (delay lines) with 90°-offset LFOs and crossfaded gains. The primary TZFL technique.
2. **Cascaded Parametric Notch Filters** — M notch filters (parametric EQ cut) spaced one octave apart, with raised-cosine envelope gain tapering, resetting cyclically (Shepard-Risset phaser).
3. **SSB Modulation + Delay** (Bode 1960s) — frequency-shifted signal mixed with original through a delay line; spectral delay filters (allpass chains) warp notch spacing to log-octave.

### Technical Mechanics

[Full equations — see methods_db.md lines 34809+]

### Musical Elements Framework

| Element | TZFL Role |
|---|---|
| **PITCH** | Not directly affected; pitch-preserving. |
| **RHYTHM** | Sweep rate creates a rhythmic macro-pulse. Tempo-sync. |
| **HARMONY** | No harmonic transformation. Spectral suppression shifts chord balance. |
| **STRUCTURE** | Per-section parameters automate across columns. |
| **TEXTURE** | Primary target: shimmer, metallic, "jet-aircraft" texture. |

### UnitMatrix Integration
- Voices = rows: each voice gets independent parameters
- Sections = columns: per-section automation
- Cells = MusicUnit: sample-count preserving

### Pitfalls
1. Reset transient clicks
2. Zipper noise without fractional delay
3. Lowpass interpolation rolloff
4. Feedback instability
5. D_min constraint (> D_max/2)
6. Notch density sweet spot (D=40-120 samples)
7. Stereo image collapse
8. High-rate illusion failure (rho <= 0.3 Hz)
```

---

## Technical Mechanics Summary

**Core algorithm:** Synchronized dual flanger with crossfade switching. Two delay lines with 90°-phase-shifted sawtooth LFOs modulate their delay length $d(n)$ continuously from $D_{\\min}$ to $D_{\\max}$. When delay line 1 wraps from max back to min, delay line 2 is at mid-sweep and the crossfade gains smoothly transition between them. The output is the dry signal plus the crossfaded wet comb-filter mix.

**Key equations:**
- Comb filter: $y[n] = x[n] + g \\cdot x[n - d(n)]$
- Sawtooth LFO: $s(n) = (D_{\\max} - D_{\\min})[(n\\Delta) \\bmod 1] + D_{\\min}$
- Crossfade: $g_1(t) = \\cos^2(\\pi t/2), g_2(t) = \\sin^2(\\pi t/2)$
- Fractional delay: 3rd-order Lagrange interpolation

**Cost:** $O(1)$ per sample per delay line (two reads, two writes, one crossfade multiply, plus fractional interpolation). Sample-count preserving, zero-drift safe.

---

## Quirks & Pitfalls Hit During Implementation

1. **Double-pipe table prefix**: Existing summary table rows had inconsistent `||` vs `|||` prefix. The patch tool produced `|||` on SP-156/157 after edit; had to verify and left as `||` (consistent with SP-155). The grep search showed `||` format was correct.

2. **LaTeX backslash handling**: All LaTeX in the doc uses single backslashes. No double-escaping observed in this entry.

3. **File order**: The methods_db.md interleaves composition method detailed sections with SP method detailed sections. Appending SP-157's detailed section to the END of the file is consistent with the existing append-only pattern (SP-156 also appears near the end). The summary table is the authoritative registry.

4. **Cross-checking max SP-ID**: File scan showed sound_method files up to SP-156; summary table up to SP-156; no files for SP-157+ existed. Confirmed next free ID is 157.

---

## Files Created/Modified

| File | Action | Lines |
|---|---|---|
| `methods_db.md` | Modified | +219 (34805 → 35024) |
| `methods_db.md` | Summary table row at line 386 | +1 row (SP-157) |
| `methods_db.md` | Detailed section at line 34809 | +218 lines |
| `sound_method_SP-157_TZFL.md` | Created | Standalone write-up |
| `report_SP-157.md` | Created | This report |
| `_temp_sp157.md` | Deleted | Temporary transfer file |