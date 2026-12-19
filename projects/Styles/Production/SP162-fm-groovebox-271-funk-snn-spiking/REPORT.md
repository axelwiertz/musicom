# SP-162 Four-Operator FM Groovebox — REPORT

**Random-style production job (SP method, layer-aligned) · 2026-12-19 · seed 20261219**

## 1. Selection

| Field | Value |
|---|---|
| Source composition | **Styles/Funk/271-funk-snn-spiking** (nightly comp job 2026-10-28, method 109 SNN-C / Spiking Neural Network) |
| Source MIDI | `271-funk-snn-spiking-perfect.mid` (grid-locked, 5 voices) |
| Method | **SP-162** — `sound.generators.fm_groovebox` (Four-Operator FM Groovebox, Pikoto-style) |
| Registry | `workflows.musicom_workflow.SP_METHODS` (122 entries; SP-162 = `sound.generators.fm_groovebox`) |
| Selection | seeded `random.shuffle` over 445 well-formed / 559 candidate MIDIs; method from pool of 114 (excluded recent 7-day SP-037/071/083/090/097/111/134, already-on-source SP-097, baseline SP-001) |

Source DNA: **F major** (pcs {0,2,4,5,7,9,10}), 105 BPM, 4/4, 480 TPB,
20 bars, rondo A·B·A·C·A (4 bars each). Progression (1-based degrees):
`[1,4,6,5] [6,5,4,5] [1,4,6,5] [6,2,5,1] [1,4,6,5]`
= F Bb Dm C | Dm C Bb C | F Bb Dm C | Dm Gm C F | F Bb Dm C.
Voices: Clavinet (7) lead, Clean Guitar (27) counter, Brass Section (61),
Electric Bass (33), Drums (ch9). **SP-162 is a GENERATOR method** — no source
MIDI notes survive; only key/tempo/form/progression context is inherited
(same convention as the SP-094 / SP-100 / SP-098 generator runs).

## 2. Preflight — RULES ADHERENCE GATE

Source `-perfect.mid` is already a nightly-verified composition (its own
`verify.py → verify_report.json`). Canonical (tiered) verdict: **off-grid 0,
strong-beat violations 0, zero-drift TRUE**, with 4 *weak*-beat out-of-scale
passing tones (by design — the SNN lead carries tagged chromatic approach
ornaments). A **strict** chord-tone audit reads `out_chord = 127`, which are
weak-beat scale passing tones — the documented tiered-harmony nuance, NOT
compositional crud (cf. SP-083 report §2).

| Source audit | Result |
|---|---|
| off-grid (16th=120) | **0** |
| strong-beat chord violations (canonical) | **0** |
| zero-drift (track len = 38400) | ✅ |
| weak out-of-scale (tagged ornaments) | 4 (by design) |

**Verdict: PASS.** No rework required.

## 3. Method application — SP-162 absolute layer

SP-162 is the **absolute** production layer **and** the render carrier: a
4-operator phase-modulation (FM) voice under a 4-track, 16-step-per-bar
sequencer emitting absolute-tick events. The whole piece is re-composed in
F major / 105 BPM / 20-bar rondo with its own 4-op FM timbres (no FluidSynth
GM timbre — FluidSynth is unused here).

| Track | Algorithm | Ratios | Index | Role |
|---|---|---|---|---|
| bass | 1 (4>3>2>1 serial) | (1,2,1,3) | 4.0 | funk 16th root/5th/octave, decay 0.18 |
| keys | 3 | (1,3,2,1) | 2.2 | comp stabs (3rd/5th, alternate per bar) |
| lead | 2 (two mods→carrier) | (1,0.5,2,3) | 2.8 | 8th-grid contour melody |
| arp | 5 (feedback-ish) | (1,3.5,7,1) | 2.0 | high 16th arpeggio (root/3rd/5th/oct) |

Groovebox vocabulary exercised (grid-safe):
- **parameter lock** — `index` bumped 2.8→5.0 on the B-section slot 8 (one FM
  depth accent).
- **probability** — `prob=0.85` conditional step on the 'a' of 4 in A bars,
  resolved against the seeded RNG (deterministic re-run).
- **tie** — 303-slide equivalent merges the 'and' of 2 into the slot-4 note in
  Dm bars (extends duration, no new onset).
- **swing** = 0 (funk straight 16ths). **ratchet was authored then removed**
  (§7 Note) — a `ratchet=2` spawns 32nd-note sub-hits at 60-tick offsets,
  which break the 16th-grid rule (grid gate must read 0).

Phase 2 (rules) applied a chord-tone snap safety net over all 668 events; all
notes were already authored from chord tones so this was a verified no-op.

## 4. Render + master

FM mix rendered directly by `FMVoice` (4-op phase-modulation), panned to a
stereo bus (bass center, keys/arp left, lead right), then mastered.

| Metric | Value |
|---|---|
| Target LUFS (`target_for_style("funk")`) | −13.0 |
| Integrated LUFS | **−13.00** |
| True peak | −1.00 dBTP |
| silence | **3.51 %** (tail only) |
| RMS (mean) | 0.1597 |
| stereo width (side/mid) | 0.224 |

## 5. Verification

| Check | Result |
|---|---|
| Pitch — FFT dominant-peak hit-rate (in-key) | **PASS** — hit 0.935, valid 92/92 windows |
| Harmonic energy (≥ 0.30) | **PASS** — HE 0.518 (dry 0.522, retention 0.993) |
| Grid sync (16th) | **PASS** — 0 off-grid |
| Out-of-scale / out-of-chord | **PASS** — 0 / 0 |
| Zero-drift (all tracks = 38400) | **PASS** — ✓ |

FM synthesis frames a clean fundamental (hit-rate 0.935, harmonic energy
0.518 well above the 0.30 noise floor) — no broadband-noise failure mode
(contrast with the pre-fix SP-035 GENDYN at 4 % HE).

## 6. Files

```
Production/SP162-fm-groovebox-271-funk-snn-spiking/
├── SP162-fm-groovebox-271-funk-snn-spiking.{wav,ogg}
├── MIDI/  271-funk-snn-spiking.mid + 271-funk-snn-spiking-phase1.mid
├── Audio/stems_fm/  track_{bass,keys,lead,arp}.wav  (4-op FM mono stems)
├── Analysis/render_stats.json
├── Scripts/produce_sp162_cron.py
├── provenance.json
└── REPORT.md
```

WAV 8.3 MB, OGG 483 KB (Opus 48k voip), 4 FM stems, 2 MIDI (phase1 pre-snap +
final), provenance + render_stats sidecars.

## 7. Notes

- No fixes to the source composition were needed (preflight clean per
  canonical tiered rules).
- **The one deviation**: `ratchet=2` was removed from the lead after the first
  render — it produced 32nd-note sub-hits at 60-tick offsets (5 off-grid
  notes) that fail the 16th-grid rule. Replaced with `tie` + `probability` +
  `parameter-lock` (all grid-safe) so the groovebox vocabulary is still
  exercised while the grid gate reads exactly 0.
- FM is the authentic SP-162 render carrier (no FluidSynth); GM programs in
  the exported MIDI (Synth Bass 38 / E.Piano 4 / Lead square 80 / Celesta 8)
  are DAW placeholders only — the timbral truth is in the FM WAV/OGG.
- Selection is seeded + deterministic (seed 20261219); records in
  `Production/.selection_cron.json` + `select_job_20261219.py`.
