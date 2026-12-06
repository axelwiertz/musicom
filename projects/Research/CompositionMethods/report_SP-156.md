# Research Report: SP-156 — Shimmer / Pitch-Shifted Feedback Reverb (SHRV)

## Identity

| Field | Value |
|-------|-------|
| **SP-ID** | 156 |
| **Acronym** | SHRV |
| **Name** | Shimmer / Pitch-Shifted Feedback Reverb |
| **Layer** | absolute — sound production (Post-Processing / DSP) |
| **Candidate code path** | `sound/effects/shimmer_reverb.py` |
| **One-line description** | Pitch-shifter inside the reverb's feedback loop generating infinite harmonic overtone cascades (ethereal "celestial" wash). |

## Summary Table Row

```
| **SP-156** | Shimmer / Pitch-Shifted Feedback Reverb (SHRV) | **Post-Processing / DSP** | Pitch-Shifted Harmonic-Cascade Ambience / Ethereal Reverb | Inserts a pitch shifter inside the reverb's feedback loop to generate infinite harmonic overtone cascades. Two architectures: cascaded allpass diffuser network (Valhalla) or FDN + phase-vocoder/granular pitch shifter (CCRMA). Per-voice independent +12/-12 semitone shifts produce ethereal, orchestral, or celestial "shimmer" wash. $O(M)$ per sample (cascaded allpass) + $O(W\log W)$ per frame (phase vocoder). Sample-count preserving, DC-blocked. Candidate: `sound/effects/shimmer_reverb.py`. |
```

## File Statistics

| Metric | Value |
|--------|-------|
| Line count before insert | **34575** |
| Line count after insert | **34696** |
| Delta | **+121 lines** (1 summary table row + 120 detailed section lines) |
| File | `methods_db.md` |
| Standalone method file | `sound_method_SP-156_SHRV.md` |
| Report file | `report_SP-156.md` |

## Detailed Section Text (appended)

```
# Sound Production Method SP-156 — Shimmer / Pitch-Shifted Feedback Reverb (SHRV)

### Source
[Zhang 2018 CCRMA, Valhalla DSP 2010, Eventide 2020, DuskVerb 2023,
 Zölzer 2011 DAFX, Laroche-Dolson 1999, Smith 2010 PASP]

### Layer
absolute — sound production (Post-Processing / DSP)

### Description
Shimmer Reverb inserts a pitch shifter inside the reverb's feedback loop.
Two families: (A) cascaded allpass diffuser + granular pitch shift (Valhalla),
(B) FDN + phase vocoder (CCRMA/DuskVerb). Generates infinite harmonic cascade.
Original 1980s Eno/Lanois hardware: AMS DMX 15-80S → Lexicon 224.

### Technical Mechanics
- Core loop: dry → (+) → reverb → pitch shifter → (+)
- FDN: N-channel Hadamard matrix, coprime prime delays, per-channel damping
- Cascaded allpass: M-stage series, Gaussian IR (Central Limit Theorem)
- PV pitch shift: STFT TSM + resampling, α=2^(r/12), phase locking
- Granular pitch shift: randomized grain boundaries for "orchestral warming"
- Feedback equation: x_loop[n] = x_dry[n] + g_fb·S(y_reverb[n-τ_ps])
- Power-complementary mix: y_wet = √(1-m)·x_dry + √m·y_reverb
- DC blocker: y[n] = x[n]-x[n-1]+0.999·y[n-1]

### Musical Elements Framework
- PITCH: Arithmetic overtone cascade preserving harmonic relationships
- RHYTHM: Secondary — smears transients. Best on sustained material
- HARMONY: Shift interval selects chord colour (+12 consonant, +7 dominant)
- STRUCTURE: Per-section automation of all params; cumulative cascade
- TEXTURE: Low fb=wider reverb. Med fb=orchestral swell. High fb=infinite drone

### UnitMatrix Integration
Rows=voices with per-voice shimmer params.
Columns=sections with automation curves.
Cells=shimmer_bypass/shimmer_reseed overrides.
Chain position: source → EQ → SHRV → spatialize → room → dynamics → loudness → dither

### Pitfalls
1. Metallic artefacts (mitigate with randomization, HF damp, high diffusion)
2. PV latency (2048–4096 samples; use granular for low-latency)
3. Percussive incompatibility (bypass shimmer on drums)
4. DC accumulation (use DC blocker)
5. Stereo collapse (use true-stereo networks)
6. CPU cost (partitioned FDN + optimised PV)
7. Novelty: "shimmer" only appears as descriptive adjective in 19 existing SP methods
```

## Technical Mechanics Summary

| Component | Algorithm | Complexity |
|-----------|-----------|------------|
| FDN reverb | N-channel Hadamard feedback matrix + coprime delay lines | $O(N)$ per sample |
| Cascaded allpass | M-stage series allpass | $O(M)$ per sample |
| Phase vocoder TSM | STFT + phase locking + OLA | $O(W \log W)$ per frame |
| Granular pitch shift | Overlapping randomized grains | $O(G)$ per sample |
| Feedback loop | Multiply-add + pitch shift call | $O(1)$ plus PS cost |
| DC blocker | 1-pole IIR highpass | $O(1)$ per sample |

## Quirks / Pitfalls Hit During Entry

1. **File concatenation formatting**: `cat temp >> target` without a leading newline in the temp file can merge the temp content onto the same line as the last content. Fixed by patching the merged line.
2. **Summary table `||` prefix**: Lines 379–382 have `|| **SP-151**` (double pipe). SP-155 at line 383 uses a single `|`. I matched the single `|` style of SP-155 since that's the immediate predecessor.
3. **LaTeX backslashes in summary table**: The patch tool preserved `$O(W\\log W)$` correctly, no double-escape issue occurred.
4. **Grep novelty check**: Searched `methods_db.md` for "shimmer" — 80 hits total but ALL are descriptive adjectives in existing SP methods. Zero dedicated shimmer reverb methods.
5. **Highest SP-ID confirmed**: SP-155 from sound_method files. SP-156 is the next free ID.

## Next Free SP ID

**SP-157**