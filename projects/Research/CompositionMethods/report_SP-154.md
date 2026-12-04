# Report SP-154 — Multi-Tap Cross-Feedback Delay Synthesis (MTCD)

## Method Identity

| Field | Value |
|-------|-------|
| SP-ID | SP-154 |
| Name | Multi-Tap Cross-Feedback Delay Synthesis |
| Acronym | MTCD |
| Layer | absolute (sound production — Post-Processing / DSP) |
| One-line description | Reads N independent taps from a shared delay buffer with per-tap gain, pan, filter, feedback, and cross-feedback routing (L→R ping-pong) for rhythmic echo patterns and spatial effects. |
| Paradigm | DSP / Delay-Based Effect |
| Target Output | Multi-Tap Rhythmic Echo / Stereo Ping-Pong / Spatialized Ambience |
| Category | Post-Processing / DSP — time-based insert in the render chain |
| Candidate code path | `sound/effects/multitap_delay.py` |

## Summary Table Row

```
|| **SP-154** | Multi-Tap Cross-Feedback Delay Synthesis (MTCD) | **Post-Processing / DSP** | Multi-Tap Rhythmic Echo / Ping-Pong / Spatialized Delay | Reads N independent taps from a shared delay buffer with per-tap gain, pan, filter, feedback, and cross-feedback routing (L→R ping-pong). Six modes: feed-forward multi-tap, feedback multi-tap, ping-pong cross-feedback, filtered multi-tap, tempo-synced pattern delay, and allpass-diffused smear. O(N) per sample for N taps. Sits after per-row sources and before reverb/loudness in the render chain. Candidate: sound/effects/multitap_delay.py. |
```

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-154_MTCD.md`

## Database Line Count

Measured before/after appending SP-154 detailed section:

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| DB total lines | 34110 | 34242 | +132 |
| Summary table rows | SP-001..SP-153 (153 rows) | SP-001..SP-154 (154 rows) | +1 row |

## Verification

- `grep "SP-154" methods_db.md` — confirmed match in:
  1. Summary table row (line ~382)
  2. Detailed section heading "# Sound Production Method SP-154 — Multi-Tap Cross-Feedback Delay Synthesis (MTCD)"
- `grep "MTCD" methods_db.md` — confirmed all occurrences in detailed section
- Sound method file exists: `sound_method_SP-154_MTCD.md` (9343 bytes)
- Report file exists: `report_SP-154.md` (this file)

## Detailed Section Text Appended

The full detailed section was appended to `methods_db.md` under the Sound Production Methods Framework section, inserted after the SP-153 detailed section and before "Multi-Armed Bandit Composition (MABC) (Method 155)". Content includes:

- **Source**: 6 references spanning Zölzer DAFX, Eventide H90, Databroth, Smyth UC San Diego, Dattorro, and Audient tutorials.
- **Layer**: absolute — Post-Processing / DSP. No timing authority, no event emission, sample-count preserving.
- **Description**: Six canonical modes (feed-forward multi-tap, feedback multi-tap, ping-pong cross-feedback, filtered multi-tap, tempo-synced pattern, diffused/smeared).
- **Technical Mechanics**:
  - Core difference equation: $y[n] = b_0 x[n] + \sum b_i x[n - M_i]$
  - Per-tap feedback IIR comb with decay time $T_{60,i} = -3M_i / (f_s \log_{10} |g_{fb,i}|)$
  - Per-tap one-pole lowpass filtering
  - Stereo cross-feedback ping-pong routing
  - Constant-power panning law per tap
  - Tempo sync via note-value ratio
  - Allpass diffusion in feedback path
  - Envelope-follower ducking feedback modulation
- **Musical Elements Framework**: Covers PITCH (comb-filter coloration), RHYTHM (primary domain — echo patterns, spatial rhythm), HARMONY (subtle comb resonance), STRUCTURE (section-differentiation via delay preset changes), TEXTURE (K taps as texture dial).
- **UnitMatrix Integration**: Independent MTCD per voice, section-defined presets, sample-count preserving, buffer flush at boundaries.
- **Pitfalls**: 8 documented: comb-filter coloration, mode-locked feedback, cross-feedback build-up, mono sum phase cancellation, buffer length, zipper noise, allpass instability, sample-count preservation.
- **Candidate Code Path**: `sound/effects/multitap_delay.py` with `MultitapDelayDSP` class.

## Technical Mechanics Summary

| Component | Equation | Complexity |
|-----------|----------|------------|
| Feed-forward K-tap | $y[n] = b_0 x[n] + \sum_{i=1}^K b_i x[n-M_i]$ | $O(K)$/sample |
| Per-tap feedback (IIR comb) | $x[n+M_i] \mathrel{+}= g_{fb,i} \cdot y_i[n]$ | $O(K)$/sample |
| Per-tap LPF | $y_f[n] = \alpha y_f[n-1] + (1-\alpha) y[n]$ | $O(K)$/sample |
| Ping-pong cross-feed | $x_L[n+M] \mathrel{+}= g_{cross} \cdot y_R[n]$ | $O(1)$/sample |
| Per-tap constant-power pan | $g_L = \sqrt{1-p},\ g_R = \sqrt{p}$ | $O(K)$/sample |
| Allpass diffusion (J cascade) | $y_d[n] = -g_a y[n] + y[n-\Delta] + g_a y_d[n-\Delta]$ | $O(J)$/sample |
| Feedback ducking | $g_{fb}[n] = g_{fb}^0 (1 - \text{duc} \cdot e_{env}[n])$ | $O(1)$/sample |

Total: $O(K+J)$ per sample where $K \leq 16$ taps, $J \leq 4$ allpass stages.

## Quirks / Pitfalls Hit

1. **Summary table row format**: The SP-153 summary row on line 380 wraps across multiple display lines in the file but is a single line. The patch tool's replace mode works line-by-line — needed to match the exact content as it appears on the matched segment, not the file's wrapped display.

2. **LaTeX backslash escaping**: The old_string in the summary row contained `$O(1)$` which in the file appears as `$O(1)$`. No double-escape was observed in this row, so no backslash fix was needed.

3. **Table row prefix normalization**: The SP-154 summary row was added with the standard `|| **SP-154** | ... |` prefix format matching all existing rows. No `||` prefix normalization was needed.

4. **Insertion point**: The detailed section for SP-154 was inserted between the end of SP-153's Candidate Code Path line and the start of "Multi-Armed Bandit Composition (MABC) (Method 155)", which sits in the file between the SP method sections and the composition method sections. This is the correct location as SP detailed sections are all grouped before composition method sections.

5. **No LaTeX double-escape issue**: The patch inserted correct single-backslash LaTeX throughout. Re-read of the patched region confirmed single `\` throughout.

6. **Sound method file content**: Written with full extended math, Python/NumPy implementation sketch, and references.

## Next Free SP ID

The next free SP-ID after SP-154 is **SP-155**. This can be verified by checking the highest row in the SP summary table.

## Sound Method File Path

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-154_MTCD.md`

## Report File Path

`/opt/data/projects/Research/CompositionMethods/report_SP-154.md`