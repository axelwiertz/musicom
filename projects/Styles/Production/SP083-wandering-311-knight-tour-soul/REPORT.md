# SP083-wandering — REPORT

**Random-style production job (SP method, layer-aligned) · 2026-12-18 · seed 20261218**

## 1. Selection

| Field | Value |
|---|---|
| Source composition | **Styles/Soul/311-knight-tour-soul** (nightly comp job 2026-11-18, method 126 Knight's Tour) |
| Source MIDI | `311-knight-tour-soul-perfect.mid` (grid-locked, 5 voices) |
| Method | **SP-083** — `sound.modular.wandering` (Non-LFO Wandering Engine + Portal + Drift Clouds Voice, Sound Dust "Drift Clouds"-style) |
| Registry | `workflows.musicom_workflow.SP_METHODS` (122 methods; SP-083 = `sound.modular.wandering`) |
| Selection | seeded `random.shuffle` over 441 well-formed / 440 meaningful MIDI candidates; method from pool of 114 (excluded recent 7-day: SP-037/071/090/097/111/123/134, baseline SP-001) |

Source DNA: F major (pcs {0,2,4,5,7,9,10}), 96 BPM, 4/4, 480 TPB, 40 bars
(Intro4·Verse8·Chorus8·Verse2 8·Chorus2 8·Outro4). Voices: Tenor Sax (66) lead,
Electric Piano 1 (4) comp, Electric Bass finger (33), Choir Aahs (53), Drums (ch9).

## 2. Preflight — RULES ADHERENCE GATE

Canonical 3-rule audit (grid / harmony / zero-drift). Harmony uses
`workflows.pitch_audit.audit_voice` (the same gate `verify.py` runs): strong
beats must be in-scale **and** in-chord, weak beats may be scale passing tones,
ornaments must resolve, no collisions.

| Rule | Perfect | Humanized |
|---|---|---|
| off-grid (16th=120) | **0** / 694 | 653 (jitter ran) |
| out-of-scale (untagged) | **0** | 0 |
| strong-beat chord violations | **0** | 0 |
| non-resolving ornaments | **0** | 0 |
| collisions | **0** | 0 |
| zero-drift (track len) | ✅ 76800 | ✅ 76800 |

**Verdict: PASS all three.** No rework required — the knight-tour soul piece is
already clean (its own `verify.py` → VERIFY_OK). Note: a naive "every note must
be a chord tone" audit would flag 189 weak-beat scale passing tones, but tiered
quantization (strong→chord tone, weak→scale tone) is the documented, correct
harmony rule — those passing tones are by design, not "crud".

## 3. Method application — SP-083 absolute layer

The piece is split into two layers (Drift Clouds semantics):

- **Cloud** (upper "meat and potatoes"): Tenor Sax + Electric Piano 1 + Choir Aahs.
- **Shadow** (lower rhythmic foundation): Electric Bass (finger) + Drums.

Then the **Wandering Engine** (non-LFO modulation) drives a **Portal** matrix
("happy drunk" modulation routing) that modulates, per 2048-sample block:

| Parameter | Route | Behaviour |
|---|---|---|
| Cloud/Shadow balance | `drift → layer_balance` (depth 0.40) | Cloud dominant (mod-wheel 0.62), balance ebbs/flows |
| Pan | `portal → pan` (depth 0.55) | equal-power stereo drift |
| Tone (LPF cutoff) | 350 Hz → ~3.95 kHz wander-driven | one-pole LP, cutoff sweeps with the wander |
| Volume | `portal → volume` (depth 0.12) | gentle level breathe |

Wander params: rate 0.35, wobble 0.5, roughness 0.03, stall_probability 0.3,
stall_length 0.8, slew 0.5. Portal `surprise(0.5)` re-rolled routings (one
`filter_cutoff` route re-pointed to `grain_position`). Full-rate control vector
(4.62 M samples) generated via `WanderingEngine.process(N)`.

**Module note (driver, not bug):** `DriftCloudsVoice.render()` advances the
wander by `frac × 40` samples per block (~40 steps/sec of program, length-
independent), freezing the control signal over a ~105 s piece. The production
driver advances `WanderingEngine` at full sample rate and applies `Portal` per
block instead — the same public API classes at a musically meaningful rate.

## 4. Render + master

Dry reference: FluidSynth `-ni -g 1.2 -R no -C no`. Master to
`target_for_style("soul")` = **−13.0 LUFS**, ceiling −1 dBTP.

| Metric | Value |
|---|---|
| Integrated LUFS | −13.19 |
| True peak | −1.00 dBTP |
| silence | 4.49 % |
| RMS (mean) | 0.1644 |
| wander ebb (near-halt) fraction | 0.023 |
| modulation diff vs static blend | 0.364 |

## 5. Verification

| Check | Result |
|---|---|
| Pitch (FFT dominant-peak hit-rate, in-key) | **PASS** — hit 1.000, valid 201/208 windows |
| Harmonic energy retention vs dry | **PASS** — HE 0.433 (dry 0.345, ret 1.255) |
| Modulation audible (wet ≠ static blend) | **PASS** — diff 0.364 |
| Stereo width fingerprint | **PASS** — width 0.200→0.258, corr 0.923→0.975 |

The wandering modulation is unambiguous (36% RMS distance from a static
Cloud/Shadow blend); the lowpass sweep + balance ebb + pan drift are all real
and audible. Pitch and harmonic content fully retained (tone filter is gentle;
no synthesis, so nothing to cave in).

## 6. Files

```
Production/SP083-wandering-311-knight-tour-soul/
├── SP083-wandering-311-knight-tour-soul.{wav,ogg}
├── dry_full_mix_sp001_reference.wav
├── MIDI/  311-knight-tour-soul-{perfect,humanized,phase1}.mid
├── Audio/stems_dry/  track00_Tenor_Sax .. track04_Drums (.wav)
├── Analysis/render_stats.json
├── Scripts/produce_sp083_cron.py
├── provenance.json
└── REPORT.md
```

WAV 18.5 MB, OGG 782 KB, 5 dry stems + dry full reference.

## 7. Notes

- No fixes to the composition were needed (preflight clean).
- The one deviation from the module's `DriftCloudsVoice.render` is documented
  in §3 (full-rate wander advance) and is the correct use of the engine at
  piece scale, not a bypass of the algorithmic method.
- `portal.surprise()` is seeded + deterministic (seed 20261219); routes recorded
  in provenance for reproducibility.
