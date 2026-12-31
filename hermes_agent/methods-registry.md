# Sound Production Methods Registry

Catalog of researched sound production methods (SP-xxx). The Hermes agent's
production pipeline picks from this registry. Keep one entry per method;
update status when implementation lands in `sound/`.

Status: `implemented` = in sound/ package · `partial` = some pieces exist · `research` = documented only

## Synthesis Engines

| ID | Method | Status | Location |
|----|--------|--------|----------|
| SP-010 | FM Synthesizer Voicing | partial | sound/synthesis/phase_mod.py |
| SP-013 | Aperiodic Granular Synthesis | implemented | sound/synthesis/granular.py |
| SP-022 | Wave Terrain Synthesis (WTS) | research | — (2D terrain scan) |
| SP-032 | FDTD Physical Modeling | research | — (see methods KB; distinct from SP-003) |
| SP-003 | Modal Physical Modeling (Plate/Bar) | implemented | sound/synthesis/modal.py |
| SP-024 | Bowed String Physical Modeling (Friction Waveguide) | implemented | sound/synthesis/bowed.py |
| — | Mass-Spring Physical Modeling (ANUKARI-style) | implemented | sound/synthesis/mass_spring.py |
| — | Modular Node-Graph DSP (SynthEdit-style) | implemented | sound/modular/graph.py |
| — | Math Modulators + 24-step Sequencer (Altitude-style) | implemented | sound/modular/math_mod.py |
| — | Digital Chaos CV (Sofia2 / Leibniz-style) | implemented | sound/modular/chaos_cv.py |
|| — | JSON Patch Loader/Builder (Karst-style) | implemented | sound/modular/patch_loader.py |
|| — | Scale Quantizer + Probability Engine (Synterra-style) | implemented | sound/synthesis/scale_quantizer.py |
|| — | Voice Allocator + Modulation Matrix (ECHON-6-style) | implemented | sound/synthesis/voice_allocator.py |
|| — | Polyrhythmic Arpeggiator (Memory-V-style) | implemented | sound/synthesis/polyrhythm.py |
|| — | Binaural / Haas / Play Modes (DMNO-style) | implemented | sound/synthesis/binaural.py |
|| — | West Coast Wavefolder + LPG (Obsidian-style) | implemented | sound/synthesis/west_coast.py |
|| — | FDN Reverb (Rev-Ocean-style) | implemented | sound/effects/fdn_reverb.py |
|| — | Multiband Compressor + Synth (Rumble-style) | implemented | sound/effects/multiband.py |
|| — | Quantize Modulators + Routing (Radical1-style) | implemented | sound/effects/quantize_mod.py |
|| — | Dice Variation + Param Scopes (Karst-style) | implemented | sound/generators/dice.py |
|| — | Microtonal MIDI Export (KHÔRA-style) | implemented | sound/utils/midi.py |
|| — | Just Intonation / Microtonal (KHÔRA-style) | implemented | sound/tuning/just_intonation.py |
|| — | Polyphonic Multi-Engine (Astrolab-style) | implemented | sound/synthesis/polysynth.py |
|| SP-004 | Formant Vocal Synthesis | implemented | sound/synthesis/vocal.py |
|| — | Additive Synthesis (SoundWave) | implemented | sound/synthesis/additive.py |
|| — | Mono Subtractive Synth (AD-202 / MC-202-style) | implemented | sound/synthesis/mono_synth.py |
|| — | DX7 Voice Format Parser (Rithmatic-style) | implemented | sound/synthesis/dx7_voice.py |
|| — | Equation→Waveform Synthesis (MathSynth-style) | implemented | sound/synthesis/equation_synth.py |
|| — | Stacked-Oscillator Memorymoog-Style Voice (Memorymode 2-style) | implemented | sound/synthesis/memorymoog_synth.py |
|| SP-033 | Detuned Saw Swarm + Harmony Engine + Morph Pad (SuperStarSaw-style) | implemented | sound/synthesis/supersaw_swarm.py |
|| — | Scale/Chord-Pitch Quantizer (SuperStarSaw harmony engine) | implemented | sound/synthesis/supersaw_swarm.py (SCALES/CHORDS + quantize) |
|| SP-094 | Random Note Generator + Note Chance Sequencer (Maschine 3.7-style) | implemented | sound/generators/random_note_gen.py |
||| SP-095 | Euclidean Fill Sequencer w/ Live Rotation (Maschine 3.7-style) | implemented | sound/generators/euclidean_fill_seq.py |
|||| SP-096 | Multi-Tap Modulated Short-Delay Processor / Haas Zone (Verbos Haas Zone Processor-style) | implemented | sound/effects/haas_zone.py |
|||| SP-097 | Multi-Segment Envelope Generator for Parameter Modulation (Sync Audio MegaMorph-style) | implemented | sound/effects/mega_morph.py |
|||| SP-098 | Fractal Sequence Generator — Thue-Morse/Fibonacci/Sierpinski/Logistic Map (Kaona B.A.C.H. FRACTAL-style) | implemented | sound/generators/fractal_seq.py |
|||| SP-099 | Impulse Response Designer — 10 algorithmic IR synthesis techniques (Convolution Playground-style) | implemented | sound/effects/ir_designer.py |
|||| SP-100 | B.A.C.H. Composition Generator — 11 composition engines: FUGUE/CANON/PROBA/TINTINNABULI/MINIMAL/CELLULAR/TREE/MOTIF/HYBRID/GROOVE/GROOVE_MIX (Kaona B.A.C.H.-style) | implemented | sound/generators/bach_composer.py |
||||| SP-101 | BLOT-style Geometric Modal Resonator Network — 8-mode just-intonation resonators, waveguide strings, formant filters, ring modulation, multiband saturation, FDN memory (Laboratory 0 BLOT-style) | implemented | sound/synthesis/modal_blot.py |
||||| SP-102 | Raspel-style Saturated Cascade Filter + Wavefolder — 6 filter types (LP2/4/6, HP2/4, BP4), per-stage saturation drive, post-filter Character wavefolder (Kreuzberg Audio Raspel-style) | implemented | sound/effects/raspel_filter.py |
||| SP-172 | Orchid Chord Engine — 4 chord types × 4 extensions, independent Chord/Bass inversions, 24 key modes, 5 performance articulations (Telepathic Instruments Orchid V-style) | implemented | sound/generators/orchid_chord.py |
||| SP-173 | Riemann Zeta-Zero-Tuned Supersaw — 40-voice detuned saw using zeta-function zeros as tuning offsets, prime-number harmonic boost (Riemann Synth by Daniel Breyer-style) | implemented | sound/synthesis/riemann_synth.py |
||| SP-174 | Audio-Driven Bass Synth Processor — pitch-tracking 3-layer monophonic bass synth, A/B morph, SVF filter (Vexon Audio Tensile-style) | implemented | sound/effects/bass_synth_processor.py |
||| SP-175 | Resonant Delay Hybrid Voice — complex oscillator + per-voice 4-line resonant delay matrix (NUSofting Sinnah 2.0-style) | implemented | sound/synthesis/resonant_delay_voice.py |

## Interval-Based Composition (NEW)

| Method | Status | Location |
|--------|--------|----------|
| Forte Interval-Class Vectors (Set Theory) | implemented | structures/intervals.py |
| Hindemith Series 2 Harmonic Fluctuation | implemented | structures/intervals.py |
| Bartók Interval Expansion/Contraction | implemented | structures/intervals.py |
| Delta Encoding (Transposition-Invariant) | implemented | structures/intervals.py |
| Interval Markov Chain | implemented | generators/interval_chain.py |
| Interval L-System (Fractal Melodies) | implemented | generators/interval_lsystem.py |
| Just-Intonation Ratio Lattice | implemented | sound/tuning/ratio_lattice.py |

## Post-Processing / DSP

| ID | Method | Status | Location |
|----|--------|--------|----------|
| SP-001 | Multi-timbral SoundFont (SF2) | implemented | sound/render/fluidsynth.py |
| SP-002 | VST3 Polyphonic Stacking | implemented | sound/render/vst.py |
| SP-005 | Headless DAW/MTC Sync | implemented | sound/sync/clock.py |
| SP-006 | Zero-Drift Humanization | implemented | workflows/unitmatrix_composer.py |
| SP-007 | Spectral Masking EQ | partial | sound/effects/filter.py (DynamicEQ) |
| SP-008 | Dynamic Range Compression (DRC) | partial | sound/effects/mastering.py (Limiter) |
| SP-009 | Convolutive Reverberation | implemented | sound/effects/reverb.py (algorithmic) |
| SP-021 | Binaural Woodworth-Schlosberg Spatialization | research | — (HRTF ITD/ILD) |
| — | Vowel Filter Bank (Vowel-Blender-style) | implemented | sound/effects/vowel_filter.py |
| — | Tape Delay / Sample Player / Drum Machine (VST-Classics-style) | implemented | sound/effects/tape_delay.py |
| — | Rhythmic Spectral Gate (Spectdrum-style) | implemented | sound/effects/spectral_gate.py |
| — | Tilt EQ (Triton Tilt EQ-style) | implemented | sound/effects/tilt_eq.py |
| — | Gated-Decay Reverb + Shimmer (Liminal Space 2-style) | partial | sound/effects/liminal_reverb.py |
| — | Scale-Locked Granular FX (Lucid-style) | implemented | sound/effects/scale_locked_granular.py |
| SP-034 | BBD Chorus Ensemble (Thorus XT-style) | implemented | sound/effects/bbd_chorus.py |
| SP-035 | Fractional-Pitch Shimmer Reverb (3rd Wave Shimmer Verb-style) | implemented | sound/effects/shimmer_reverb.py |
| — | Overlapping-Band Parametric Compressor (Parish Audio-style) | implemented | sound/effects/overlap_comp.py |
| — | Micro-Timing Shift Sequencer (miniGRID-style) | implemented | sound/generators/micro_timing_seq.py |
| — | Trig-Condition Sequencer (Volca Drum alt-firmware-style) | implemented | sound/generators/trig_cond_seq.py |
| — | 606-Style Drum Synthesis Engine (Super 606-style) | implemented | sound/synthesis/drum_synth_606.py |
| — | Spectral Wavetable Extraction (3rd Wave Make Waves-style) | implemented | sound/synthesis/spectral_wavetable.py |
| — | Room Reverb with Slap/Wash/Tilt (bathROOMs-style) | implemented | sound/effects/room_reverb.py |
| — | Param-Lock Sequencer with Ratchet+Randomize (Asterism-style) | implemented | sound/generators/param_lock_seq.py |
| — | Auto Tempo/Pitch Detection + Sample Slicer (Bitwig 6.1 Sampler-style) | implemented | sound/generators/sample_slicer.py |

| SP-036 | Klatt-Cascade Formant Voice / Speech Synthesis (klattsch-style) | implemented | sound/synthesis/formant_voice.py |
| SP-037 | Pitch-Tracked 3-Band Sub-Harmonic Generator (Penteo 8 Synthesized LFE-style) | implemented | sound/effects/subharmonic.py |

> ⚠️ **ID-space conflict (found 2026-09-10):** `docs/methods.md` independently
> assigned **SP-033…SP-037** to different absolute-layer methods (Digital
> Waveguide, Higher-Order Ambisonics, GENDYN, Pulsar, PSOLA) while this
> registry used the same IDs for the 2026-09-03/09-07 surveillance replications
> (SuperStarSaw, Thorus XT, Shimmer Verb, klattsch, Penteo 8). Those five IDs
> are **duplicated across the two docs**. Reproduction is untouched (SP_METHODS
> resolves to the sound/ modules), but the ID space must be reconciled in a
> dedicated pass; new IDs from 2026-09-10 onward start above the global max
> (SP-069) so no *new* collisions can occur.

## Post-Processing / DSP (2026-09-10 scan additions)

| ID | Method | Status | Location |
|----|--------|--------|----------|
| SP-069 | Switched Discrete Distortion Topology Bank (FuzzBillion-style) | implemented | sound/effects/topology_distortion.py |
| SP-070 | Morphing Five-Character Resonant Filter (ZERO9 Fusion Filter-style) | implemented | sound/effects/morph_filter.py |
| SP-071 | Gated Reverb + Dual-Engine Delay + Glitch Chain + Parallel Band Compressor (ZERO9 Severed Space / Eccentric Echo / Fractured Frequency / Crushing Compressor-style) | implemented | sound/effects/severance.py |
| SP-072 | Three-Partial Pad Bank with Stochastic Microtonal Critters Layer (Crow Hill Brackish Pads-style) | implemented | sound/synthesis/critter_pad.py |
| SP-073 | Twin-Detuned-Comb Music Box Modal Synthesis (Muro Box N40-style) | implemented | sound/synthesis/music_box.py |
| SP-074 | Eight-Channel Sample Drum Machine + CV Lane Sequencer (Erica Synths Bullfrog Drums-style) | implemented | sound/generators/drum_machine.py |
| SP-075 | Image-Source Room Acoustics Synthesis (docs/methods.md ISRA; hybrid render) | implemented | sound/render/hybrid.py |
| SP-076 | Tuned LFSR Digital-Noise Voice (Noise Engineering AT Legio-style) | implemented | sound/synthesis/lfsr_voice.py |
| SP-077 | Through-Zero FM + Per-Note Waveform Stepping (Korg Prologue Elixir TZFM/STEPr-style) | implemented | sound/synthesis/tzfm.py |
| SP-078 | 16-Track Polymetric Step Sequencer with Per-Step Graphs (Rapid Flow omniGRID-style) | implemented | sound/generators/polymetric_grid.py |
| SP-079 | Scale-Locked Acid Sequencer + 303/202 Voice (BS-203 MacroAcidizer-style) | implemented | sound/generators/acid_seq.py |
| SP-080 | Cadence Engine Rhythmic Variator with Flux Randomizer (Emergence Audio Envoy-style) | implemented | sound/generators/cadence_variator.py |
| SP-081 | 8-Channel Quantized Random CV Source (Befaco/Mylar Melodies RANDOM8-style) | implemented | sound/modular/random8.py |
| SP-082 | Scale-Quantized String Arpeggiator Voice (Zlosynth Arplus-style) | implemented | sound/synthesis/string_scales.py |
| SP-083 | Non-LFO Wandering Engine + Portal + Drift Clouds Voice (Sound Dust Drift Clouds-style) | implemented | sound/modular/wandering.py |
| SP-084 | Flue-Pipe Physical Model with Air-Supply Modulation (Modartt Airteq-style) | implemented | sound/synthesis/air_pipe.py |
| SP-085 | Transient-Snapped Segment Chopper with Glitch/Reverse Probability (GlitchShredder-style) | implemented | sound/effects/glitch_chopper.py |
| SP-086 | Rule-Based Melody Harmony Writer with Voice Leading (HarmonyKeen-style) | implemented | sound/generators/harmony_writer.py |
| SP-090 | 3-Band Orbital Stereo Sculptor / AutoPanner (SoundGhost Orbit-style) | implemented | sound/effects/orbit_sculptor.py |
| SP-091 | Physics-Based Delta-Sigma Converter Saturation & Circuit Strain (Mixland Grey Matter-style) | implemented | sound/effects/delta_sigma_saturator.py |
|| SP-092 | 6-Band Multiband Saturator w/ 15 Selectable Algorithms & Per-Band M/S Routing (Kreuzberg Audio Oberton-style) | implemented | sound/effects/multiband_saturator.py |
|| SP-103 | 5-Parallel SEM Filter Bank — 5×12dB/oct parallel filters, Oberheim SEM-style, per-slot cutoff offset/resonance, LP/BP switching (Analogue Solutions Filtopia-style) | implemented | sound/effects/parallel_filter_bank.py |
|| SP-104 | Parameter Animator — 16-step modulation pattern generator for 4 synth parameters (cutoff/resonance/pitch_mod/gain), interpolation/depth/loop modes (Cherry Audio Pentaphonic-style) | implemented | sound/generators/param_animator.py |
||| SP-105 | Spectral Brightness Panner — frequency-dependent auto-panner driven by spectral centroid/brightness, per-channel paths, virtual centre, LFO blend, 3 pan profiles (Sound Particles Brightness Panner 2-style) | implemented | sound/effects/spectral_panner.py |
||| SP-106 | SSB Frequency Shifter w/ Spiral Feedback — stereo/mono quadrature modes, ratio-coupled channels, delay+blur+shelf filter feedback path (FAC Gravity-style) | implemented | sound/effects/frequency_shifter.py |
||| SP-107 | Bit Crusher / Fidelity Reducer — linked sample-rate/bit-depth macro, Iron/Worn character voicing, aliasing foldover emphasis (Modbap Fidelity Theory-style) | implemented | sound/effects/bit_crusher.py |
||| SP-108 | Polyphonic Arpeggiator + Step Sequencer — Up/Down/UpDown/Random/Assign arp, 1-4 octave, dotted/triplet/swing; 512-step poly seq, chords up to 10 notes, forward/backward/pendulum, transpose (Prophet Rev4 firmware-mod-style) | implemented | sound/generators/poly_arp_seq.py |
||| SP-109 | Tape-Stop / Turntable-Stop Processor — Classic (rate-ramp resample: pitch+time drop together), Modern (granular pitch-only drop, time-locked), Loop (capture+retrigger stutter); automatable speed curve (Cableguys TimeStop-style) | implemented | sound/effects/tape_stop.py |
||| SP-110 | Graph-Sequenced Granular Warp — drawable step graph (speed/direction/size/pitch/filter) driving granular engine; 7 per-grain sonic-imprint profiles (Clean/Flange/Degrade/Filter Spam/Harmo-Nicer/Fauxcoder/Lo-Fizzly); random patches (Baby Audio HyperWarp-style) | implemented | sound/effects/hyperwarp_granular.py |
||| SP-111 | Multi-Playhead Microsonic Granular Engine — 2 layers × 4 playheads, TIME PATH (forward/backward/freeze), independent pitch/speed, per-grain frequency-selective filter; SYNTH/LIVE (60 s rolling buffer)/LOOPS (phase-locked) modes (Oddment ODD-1-style) | implemented | sound/synthesis/odd1_engine.py |
||| SP-112 | Auto Divisi — chord-note distribution across instrument parts: per-part ranges, workload balancing, minimal-motion voice-leading, unison doublings; Note-off Revoice (Forma Labs Filament 1.2-style) | implemented | sound/generators/auto_divisi.py |
|||| SP-113 | Supervariable VCF — 4-D filter (cutoff/resonance/bandwidth/profile): continuous HP↔notch↔LP character morph via SVF blending, 2/3/4-pole LP cascade, BP/X/lp24 modes (Shear Electronics Relic-style) | implemented | sound/effects/supervariable_filter.py |
|||| SP-114 | Generic Modulation Matrix — 16 slots × 20 sources × 56 destinations, per-slot amount/enable, uni/bipolar-aware summing, A/B snapshot morph (Sequential Take 5 editor-style) | implemented | sound/modular/mod_matrix.py |
||||| SP-115 | Chord-Driven 3-Track Generative Arranger — input chords → chord/rhythm + arpeggiated melody + harmony-following bass tracks; ratchets/trills/swing/probability/accents/Euclidean muting; 8-macro + 16-step-lane modulation bus (Midicake UNA-style) | implemented | sound/generators/chord_arranger.py |
||||| SP-116 | Seven-Mode Sample Playback Engine — oneshot/loop/slice/granular/stretch/pluck/wave; equal/transient/manual slicing; WSOLA time-stretch; KS pluck from sample attack; wavetable scan; slide-trig parameter glide (Elektron Model-TG firmware-style) | implemented | sound/generators/multimode_sample_player.py |
||||| SP-117 | Reverse Reverb — reverse → IR convolution (decaying-noise reverb, pre-delay) → reverse back → wet/dry mix; align-to-hit trimming, boundary fades (Bixlab Reverse Reverb-style) | implemented | sound/effects/reverse_reverb.py |
||||| SP-118 | 10-Band Fixed-Frequency Resonant Filterbank — 29 Hz..11 kHz log-spaced BPFs, per-band boost/cut + bipolar resonance, global feedback loop, stereo Spread, LP/HP/BP/notch Filter mode, self-oscillating drone (Erica Synths Resonant Filterbank-style) | implemented | sound/effects/resonant_filterbank.py |
||||| SP-119 | Spectral Resonance Suppressor — STFT de-resonator: median-baseline excess peak detection, shaped suppression gains, frequency+time smoothing, midrange band focus (Newfangled Audio Fixate:Midrange-style) | implemented | sound/effects/spectral_resonance_suppressor.py |
||||| SP-120 | Wavetable Scan + Nonlinear Wave-Shaper Voice — frame-interpolated phase-accumulator scan, tanh/soft-clip/asym/Chebyshev transfer functions (harmonic generation), 16-step LFO on drive/position/pitch, two-layer blend, stereo spread (Roland n/vision-style) | implemented | sound/synthesis/waveshaper_voice.py |
|||||| SP-123 | Scale-Aware Harmonic EQ — key/scale-locked peaking bank: boosts only in-key note freqs, cuts only out-of-key; Live Band (bands at played MIDI notes); dynamic comp/exp per band; M/S Magic Shelf (low shelf on Mid, high shelf on Sides) (Scaler EQ Pro-style) | implemented | sound/effects/scale_eq.py |
|||||| SP-124 | Six-Oscillator Always-On Drone Voice — per-osc tuning ±3600 cents + Random Tune, per-osc tanh waveshaping, unison (More), Thick detune/stereo width, Unity knob scaling all tuning offsets, drone-length A/R envelope, resonant LP + Schroeder tail (Impact Soundworks Circle Drone Of Doom-style) | implemented | sound/synthesis/circle_drone.py |
|||||| SP-125 | Multi-Mode Algorithmic Reverb w/ Period-Accurate Lo-Fi Rates — 11 modes (plate/room/hall/cloud/flanged-hall/spring-tank/snappy/alternate-tank), two 32 kHz Abstract Hall modes (dark/gritty), gain-into-clipping drive (Synthesizers.com Q215-style) | implemented | sound/effects/lofi_reverb.py |
|||||| SP-126 | 8-Slot Granular × Spectral Morph Engine — complex-STFT journey crossfade across 8 slots, 15 partial effects (shift/stretch/compress/freeze/blur_freq/blur_time/prune/inharmonic/comb/tilt/formant/phase_rand/gate/mirror/ring), grain length controls time-frequency uncertainty (Blinksonic Holodrift-style) | implemented | sound/effects/spectral_journey.py |
|||||| SP-127 | Ten-Model Drum Synthesizer + Funk Humaniser — kick/snare/rim/closed+open hat/conga low+high/shaker/clap/tom, four params each (tone/decay/pitch/snap), seeded per-hit timing/pitch/level variation, dynamic HPF+LPF+compressor+drive filter (Teenage Engineering OP-XY drumline-style) | implemented | sound/generators/drumline.py |
|||||| SP-128 | Four-Corner XY Morph Multi-Effect — 4 effect chains (up to 4 processors each, 10 implemented), bilinear morph weights summing to 1, manual/auto/draw/16-step motion, smoothed per-sample weights for click-free gestures (Sample Logic Quadra-style) | implemented | sound/effects/quadra_morph.py |
|||||| SP-129 | Tine/Reed/Clav Keys Engine — inharmonic modal tine with bark transient, asymmetric-reed nonlinearity + 3.5×f0 body resonance, Karplus-Strong clav with pickup comb, diatonic Chord mode + scale quantise (TE OP-1 alt-firmware Keys-style) | implemented | sound/synthesis/keys_engine.py |
|||||| SP-130 | 16-Slot Sample Flipper — resample 'grab' into 16 slots (optionally through an FX callable), 16 flip modes (reverse/alternate/random/pingpong/ratchet2-4/gate_half/gate_quarter/odd_only/skip2/pitch_up/pitch_down/stutter_last/chop_ladder), seed-deterministic playback plan + rendering (Knobula Drum Farm Player-style) | implemented | sound/generators/sample_flipper.py |
|||||| SP-131 | In-Key Chord Transformer — white key → stacked scale thirds, black key → 9th/11th/13th colour, exact vs compact voicing, octave shift, seeded randomisation, strum onset spread + arpeggiate, performance-list capture (Denormal Guardrail-style) | implemented | sound/generators/key_chord_transformer.py |
|||||| SP-132 | Plaits-Style Multi-Model Synthesis Voice — 10 models (VA/wavefold/FM/formant/harmonic/wavetable/modal/string/drum/noise) sharing Harmonics/Timbre/Morph macros, ADSR or Plaits-style LPG envelope (Push and Groove MICRONIX-style) | implemented | sound/synthesis/plaits_models.py |
|||||| SP-133 | Lexicon 224-Style Diffuse Delay-Network Reverb — predelay, all-pass diffusers, 8 cross-coupled modulated delay lines, bass/treble decay in feedback loop, 6 programs, converter 'dirt' bit-depth + ZOH (Cineol-X 224-style) | implemented | sound/effects/lexicon_224_reverb.py |
|||||| SP-134 | BBD Resonator Voice — tuned clocked bucket-brigade delay line: stages×f0 clock, per-tick charge-transfer lowpass, ZOH grain, clock jitter, pre-emphasis, impulse/click/noise exciter (Morphor ECHON 6-style) | implemented | sound/synthesis/bbd_resonator.py |
|||||| SP-135 | Multi-Mode CV Generator — 3-phase LFO (phase-offset / phase-mod / freq-spread 1:8, saw→sine→tri→ramp morph, 1V/oct, audio-rate), Skew LFO (slope + exp→lin→log shape), digital S&H / T&H / Turing Machine (1-32 step probability loop, reverse), white noise, clock ratios 1:512..4:1 (WMD Modbox MKII-style) | implemented | sound/modular/modbox_cv.py |
|||||| SP-136 | 128-Step Drum Grid Sequencer — Euclidean (Björklund), straight/triplet/dotted grids, per-step velocity/pan/shift/probability/filter/resonance/bitrate/stretch lanes, 7 shuffle modes, ±64 ms per-track shift, rolls w/ interval/shape/curve, per-lane 8-slot play modes (Layer/Random/Cycle/Velocity/Morph), choke groups, synthesized drum render (Rapid Flow drumGRID-style) | implemented | sound/generators/drum_grid.py |
|||||| SP-137 | Waveform→Melody Generator — wave amplitude+slope mapped to scale degrees, 4 parallel lanes w/ length/speed (forward/backward/bounce scan), key/scale quantizer w/ chord-following, note probability + timing jitter, absolute-tick MIDI export (BangZilla Wave Theory-style) | implemented | sound/generators/wave_melody.py |
|||||| SP-138 | Spectral Sidechain — STFT log-band ducking from competing-track band energy (threshold/ratio/knee, attack/release smoothing, Hann OLA), plus blob-map pan/height/depth analysis (Art DSP Canvas 2.0-style) | implemented | sound/effects/spectral_sidechain.py |
|||||| SP-139 | Noise-Through-Resonance Voice — 8 noise families (white/pink/brown/blue/metallic/frying/rainforest/grain) exciting up to 3 resonators (VA / FM / harmonic / wavemap / acoustic modal+comb, pitch offsets + glide), multimode 12/24 dB filter, soft clipper, dual layers (Expressive E Noisy 2.6-style) | implemented | sound/synthesis/noise_resonator.py |
|||||| SP-140 | String Ensemble Voice — detuned sub-osc string core (8'/4'/2' stack, slow drift), Streichfett-style 3-tap modulated ensemble chorus, wavetable/FM layer blend, Flavour per-note pitch/waveform variation, shimmer tail; + Lines 8-voice VA (2 detunable saw/pulse osc, vibrato, stereo tremolo, PWM) (Waldorf Crema-style) | implemented | sound/synthesis/string_ensemble.py |
|||||| SP-141 | Controlled Patch Mutation — selectable/locked params, strength, correlated group perturbations (similarity-aware), offset/scale/randomize/swap ops, module scrambler w/ keep-set, 5-easing patch morph animator (Warsaw Wave Revolt / NI Massive XL Mutator-style) | implemented | sound/modular/patch_mutator.py |
|||||| SP-142 | Spectral AudioWarp — identity phase-locking + instantaneous-frequency propagation STFT stretch, spectral-flux transient detection with phase reset, cepstral-envelope formant preservation, frame-energy matching (Steinberg Cubase 16 Spectral AudioWarp-style) | implemented | sound/effects/spectral_warper.py |
|||||| SP-143 | Formant-Preserving Vocal Harmonizer — YIN CMND f0 tracking, PSOLA grain re-lay (duration preserved, grains reused, formants held), scale-snap pitch correction with retune glide, up to 3 diatonic harmony parts by scale degree, Clones/Droid/Vibrato/Tremolo characters (Klevgrand Altitude Harmony-style) | implemented | sound/effects/formant_harmonizer.py |
|||||| SP-144 | ARP 1601 Sequencer — 16 steps splittable into 2×8 patterns, per-step Skip/Reset switch positions, 3 gate buses with clocked Gate-1 accents, pulse-width + per-step PW CV (staccato→legato), scale quantiser after transpose, position-1 CV trigger (Behringer 1601-style) | implemented | sound/generators/arp1601_seq.py |
|||||| SP-145 | Key Editor Strum + Stretch Selection — chord-onset spreading (up/down/alternate/random, linear/ease/exp/s-curve, velocity ramp, jitter, chord grouping by onset) and passage time-warp to a target length with accel/rit/s-curve onsets and derivative-scaled note lengths (Steinberg Cubase 16-style) | implemented | sound/generators/strum_stretch.py |
|||||| SP-146 | Feedback-Loop Echo + Codec Loss — fractional delay with wobble (wow/flutter/drift), tanh drive, tone band-limiting, all-pass smear and bitrate-derived bit-depth/bandwidth reduction applied inside the feedback path, plus offline spectral codec (log-magnitude quantisation + band limit) (XLN Audio RC-20 V2 Echo/Loss-style) | implemented | sound/effects/feedback_loop_fx.py |
|||||| SP-147 | Boid-Flock Wavetable Synthesis — 1..24 wavetable oscillators per note flying over an nxn grid of single-cycle frames with Reynolds flocking (separation/alignment/cohesion), 12 attractor trajectories, up to 9 predators, tempo-synced motion, per-boid detune + own FM modulator, flock metrics as modulation sources (Morpheral Machines The Swarm-style) | implemented | sound/synthesis/boids_wavetable.py |
|||||| SP-148 | Modulation Function Generators — 4 multi-segment ramps with linear→exponential per-segment curves and tempo sync, 3 breakpoint trackers incl. 4-step stepped mode, one-pole lag processor with independent rise/fall (Oberheim Matrix-12-style) | implemented | sound/modular/mod_functions.py |
|||||| SP-149 | On-The-Fly Performance Sequencer — 8-step cell expanded to 16/32/64 steps, 8-pattern live chain, 24 sequence memories (pitch+duty), forward/reverse/bounce switchable while running, 6 step effects (skip/rest/tie/slide/ratchet/random), swing/lead-lag/note+gate length, 128-step loop recorder into 24 loop memories (Stylophone On-The-Fly-style) | implemented | sound/generators/perf_seq.py |
||||||| SP-150 | 4-Op FM Voice w/ Per-Operator Waveshaping — arbitrary routing matrix (drawn algorithms, cycles legal via 1-sample mod delay), harmonic/free/fixed operator tuning with Xmod/Regen/Detune/Spread, tri→sine→pulse per-op shaper, symmetric/asymmetric/soft wavefolder, sub osc + 6 noise types, 12/24 dB TPT SVF, modeled low-pass gate (Audio Damage Sandbender-style) | implemented | sound/synthesis/sandbender_fm.py |
||||||| SP-151 | 3D Resonator-Object Network — string/bar/plate/membrane/tube/bell mode banks (bar 1:2.76:5.40, bell 1:2.03:2.71) with frequency-dependent damping, spatial coupling 1/(1+(d/r)^2) through delayed ring buffers, pluck/strike/bow/mouthpiece exciters, movable Modulosphere object (Anukari 1.1-style) | implemented | sound/synthesis/anukari_modal.py |
||||||| SP-152 | Phrase Delay + Shimmer Multi-Stage Ambience — capture-window varispeed read heads (3 heads, per-head pan, stutter retrigger), asymmetric distortion, random-walk allpass Fluctuator, dual companded PT2399 delays (pre-emphasis, tone lowpass, slew limit), octave-up shimmer tail (Bram Bos MIDGAR-style) | implemented | sound/effects/phrase_delay_midgar.py |
||||||| SP-153 | Slot-Morphing Subtractive Voice — 8 stored oscillator configs + 8 filter configs sequenced (step/random) or swept at independent rates up to audio frequency, parameter locks, component-tolerance saw-core pair, ZDF 4-pole ladder with per-sample coefficients (Unusable Engineering Currents & Nostalgia-style) | implemented | sound/synthesis/slot_morph_synth.py |
||||||| SP-154 | Groove-Velocity Vinyl Model — Side control 51→21 cm/s drives 2nd-harmonic tracing distortion, v/(2λ) bandwidth limit, wow (once-around) + flutter, LP/45/78 formats, HiFi/DJ/Worn stylus profiles, dust ticks + scratch pop + bearing rumble, platter-brake resample (Modbap Wax Theory-style) | implemented | sound/effects/wax_theory_vinyl.py |
||||||| SP-155 | Harmonic-Locked Evolving Arpeggiator + Response-Curve Mod Matrix — JI-consonance-scored walk over chord tones with recency memory and register drift, 32-step classic arp with per-step velocity/gate, per-assignment depth with linear/exp/log/s-curve/inverse response (quietformat CERNION GILLA ARP-style) | implemented | sound/generators/gilla_arp.py |
||||||| SP-156 | Cooper Time Cube Hose Delay — time-of-flight fractional delay d=L/c per hose, odd-mode tube resonance spacing c/2L, wall-loss lowpass per 4 ms travel, 4-stage allpass dispersion, speaker compression, dual lines with mutual crosstalk, bass/treble shelves + HPF (UAD Cooper Time Cube-style) | implemented | sound/effects/hose_delay.py |
||||||| SP-157 | 48-Band Whole-Tone Filter Bank — 48 RBJ bandpass bands at 2-semitone spacing (40 Hz–9.1 kHz, 8 octaves), 12/24 dB slopes, per-band resonance, MIDI-playable band gains (nearest-band mapping), per-band ring modulation, odd/even band pan spread, FFT band-profile freeze + spectral transfer onto a target (AudioThing/Hainbach Seconds-style) | implemented | sound/effects/whole_tone_filterbank.py |
||||||| SP-158 | Arp 2.0 Probability/Iteration/Fill Arpeggiator — independent per-step Bernoulli probability, iteration ratchet subdividing the step, pass-level fill gating (every Nth pass + phase offset), direction modes up/down/updown/downup/converge/diverge/random/played, octave pool expansion, velocity-spread randomizer, absolute-tick note events (Synthstrom Deluge 1.3 Derbyshire-style) | implemented | sound/generators/arp2_seq.py |
||||||| SP-159 | Dual Complex Oscillator Voice — two AS3340 saw/pulse cores, comparator triangle→square morph with threshold-set pulse width, multi-stage sine wavefolder (identity below unity, odd-harmonic folding above), unipolar/bipolar VCA (ring mod), four-output phase-spread LFO, AD/AR envelope, L/R↔M/S width matrix (Larix Elektro Origami Duo-style) | implemented | sound/synthesis/origami_duo.py |
|||||||| SP-160 | Dual-Channel Feedback Instrument — 0–40 dB VCAs, TPT resonant LP/HP filters, companded PT2399 delay whose loop bandwidth falls with delay time, series/parallel routing, 4 feedback paths (self + cross) driving self-oscillation from thermal noise, global env/LFO modulator (10 ms–10 s) with 4 bipolar CV outs, output clipping limit cycle (Body Synths Laboratory-style) | implemented | sound/effects/feedback_lab.py |
|||||||| SP-161 | Three-Band Stereo SSB Frequency Shifter — flat-sum complementary crossover formed by subtraction (1..32 cascaded one-poles = 6–192 dB/oct, bit-exact bypass), windowed-FIR Hilbert analytic signal per band, per-band up/down/both sideband, quadrature fuzz, MIDI-anchored shift quantised to the nearest scale degree (FAC Shifter-style) | implemented | sound/effects/multiband_freq_shifter.py |
|||||||| SP-162 | Four-Operator FM Groovebox — 8 algorithm routings held as data (mod→carrier lists), per-step parameter locks on algorithm/index/feedback/operator ratio+level, 4-track step sequencer with ratchet sub-hits, seeded Bernoulli probability, tie (slide), swing, absolute-tick events + FM audio render voice (Pikoto-style) | implemented | sound/generators/fm_groovebox.py |
|||||||| SP-163 | Circuit-Topology Ladder Bass Voice — curved capacitor-discharge saw (exponential flank, asymmetric square), 4-pole ladder with per-stage tanh and soft-clipped resonance feedback, cutoff envelope in octaves, accent driving VCA + resonance + faster env decay together, slide portamento, full(4× oversampled)/economy quality modes (DW-303 topology-level; NOT the vendor's hardware-fitted coefficient sets) | implemented | sound/synthesis/tb303_circuit.py |
|||||||| SP-164 | Multi-Playhead Sequencer — 3 independent read heads per track each with own length, direction (fwd/bwd/pendulum/random-walk), clock division and output; 8 sequencer types (NOTE_GRID/EUCLID/ORBIT/TRAPDOOR/DEFLECTOR/PACHINKO/LOGIC/PATHWAYS); pool data preserved across type switches; polymetric phasing; absolute-tick events + minimal SMF writer (AARM ADEPT-style) | implemented | sound/generators/multi_playhead_seq.py |
|||||||| SP-165 | Two-Band Upward + Downward Dynamics w/ Tube Drive — zero-phase complementary raised-cosine FFT crossover (reconstruction error ~1e-17), peak/RMS hybrid detector, upward compression below threshold plus downward above with soft knee, tilt/bias asymmetric tanh saturation, dry/wet (Freqport FreqLift-style) | implemented | sound/effects/upward_dynamics.py |
|||||||| SP-166 | Structural Split EQ — differential fast/slow envelope decomposition into complementary transient/tonal elements (bit-exact sum), per-element 8-band zero-phase FFT EQ with 1/6-octave skirts, per-element comp/expand dynamics, constant-power pan per element, band-energy unmask suggestions (Eventide SplitEQ 2-style) | implemented | sound/effects/structural_split_eq.py |
|||||||| SP-167 | Formula-Driven Procedural Drum Kit — AST-whitelisted pitch/amp/cutoff formulas over t (no blind eval), layer waveforms sine/tri/saw/square/noise/metal(6 inharmonic squares)/FM, per-layer envelope-following one-pole cutoff, Live per-hit pitch+decay variation, HP→LP→saturator order, declarative kit specs (Drumlabooh 14-style) | implemented | sound/generators/formula_drumkit.py |
||||||||| SP-168 | Virus-Style VA Voice — 3 morphing oscillators (continuous saw→pulse morph, triangle blend, hard sync, linear FM), sub osc + noise + ring modulator, 2 TPT multimode filters (12/24 dB) with serial/parallel/stereo/bypass routing, 2 ADSR, 3 LFOs (sine/tri/saw/S&H), 6-slot modulation matrix (≤3 destinations/slot), unison/mono+glide poly allocation (InfeKt-FM1 firmware-style) | implemented | sound/synthesis/virus_va.py |
||||||||| SP-169 | Paraphonic Semi-Modular Voice — N oscillators sharing ONE filter chain + amp env (mono/2/4-note paraphonic, MK1 2-osc / MK2 4-osc), PWM + linear FM + hard sync + glide, tanh saturating mixer pre-filter, 4-pole Moog ladder, series/parallel/stereo dual-filter routing (Dubspot SM-1-style) | implemented | sound/synthesis/paraphonic_voice.py |
||||||||| SP-170 | Eight-Track Wavetable Drum Synth + Sequencer — dual wavetable oscillators (procedural 32-frame tables incl. metal/voice) + 5 noise types + 10 tick sources, 6 filter types (LP2/LP4/HP/BP/notch/comb) with filter envelope, amp envelope with tanh distortion, 3 mod sources (LFO/env/velocity) routed to named params, 16-step sequencer with substeps/trigger conditions/param locks/swing (Sonicware CyDrums'-style) | implemented | sound/generators/wavetable_drums.py |
||||||||| SP-171 | Drum Replacement / Reinforcement — envelope-peak hit detection (threshold min level, detail vs local median baseline, retrigger time anti-double-trigger), phase-vs-transient sample alignment, energy-scaled sample playout (velocity), manual add/remove hits, Keep Similar / Remove Similar by 4-dim hit feature distance (Drumagog 6-style) | implemented | sound/effects/drum_replacer.py |
||| SP-176 | FFT Spectral Reverb w/ Spectral Processing Blocks — configurable block/hop/smooth, spectral maps, freeze, 4 processing block slots (Spectral Gate, Spectral Ducker, Harmony Follow, Spectral Enhancer, Pitch Shifter, Frequency Shifter) (BLEASS Spectral Reverb-style) | implemented | sound/effects/spectral_reverb.py |
||| SP-177 | Drawable Modulation Shapes / Motion LFO — user-drawn breakpoint shapes with linear/cubic interpolation, Hz or tempo-synced rate, depth/offset/smoothing (Zero9 Earthwave-style) | implemented | sound/modular/drawable_shapes.py |
|||| SP-178 | Percolate Granular Engine — random impulse selector/combiner from transient-detected segments, controlled density/overlap/amplitude jitter/probability (ebbandflow Lanes Percolate-style) | implemented | sound/effects/percolate_granular.py |
||||| SP-179 | Event Modulator — per-note/audio-event modulation curves that move with the event; per-voice spread, breakpoint interpolation, multi-target (Bitwig Studio 6.2 Event Modulators-style) | implemented | sound/modular/event_modulator.py |
|||||| SP-180 | Reverb Designer — draw-in reverb with procedural IR generation from Level/Density/Width/Randomness/Noise/Filtering curves; presets (Plate/Hall/Room); convolution processing (MeldaProduction MReverbDesigner-style) | implemented | sound/effects/reverb_designer.py |
|||||| SP-181 | Image-to-Additive-Synthesis — image pixel columns as harmonic amplitude spectra for additive oscillator banks, frame interpolation, RGB→stereo mapping (MeldaProduction MSoundFactory ImageSounder-style) | implemented | sound/synthesis/image_sounder.py |
||||||| SP-182 | 2×8 Step Sequencer — transpose, custom scales (4 user), active step skip, step jump, slide/glide, MIDI clock sync, CV/Gate (V/Oct + Hz/V), 8 playback modes (Korg SQ-1 mkII-style) | implemented | sound/generators/sq1_seq.py |
||||||| SP-183 | Spectral Unmasking Delay — 32-band STFT overlap analysis between dry signal and delayed repeats, per-band attenuation of competing frequencies (PhotonDSP 3D GammaDelay-style) | implemented | sound/effects/spectral_unmasking.py |
||||||| SP-184 | Auto Articulations — rule-based articulation suggestion from note context, 15 built-in orchestral articulations (Orchestral Tools Eclectic-style) | implemented | sound/generators/auto_articulations.py |
||||||| SP-185 | Pitch-to-MIDI — monophonic YIN autocorrelation pitch detection, adaptive onset/offset segmentation, MIDI note event output (Akai MPC OS 3.11 Pitch-to-MIDI-style) | implemented | sound/effects/pitch_to_midi.py |
||||||| SP-186 | 5-Band Multiband Spatial Processor — LR8 crossovers, per-band pan/Haas/detune/width, Advanced Spatial mode, transient-aware spatial reduction (PhotonDSP 3D WideEngine-style) | implemented | sound/effects/multiband_spatial.py |
||||||| SP-187 | Time-Domain Cycle Slicer / Wavetable Scanner — zero-crossing cycle extraction, frame-interpolated scanning (VirSyn Tera Pro 3.4 Cycles Mode-style) | implemented | sound/effects/cycle_wavetable.py |
||||||| SP-188 | 5-Band M/S + Transient/Sustain Matrix Processor — per-band dynamics and saturation with continuous 2D matrix targeting (Mid↔Side × Transient↔Sustain), LR4 crossover, comp/expand, odd/even/both harmonics (Panorama Labs Panomatrix-style) | implemented | sound/effects/panomatrix.py |
||||||| SP-189 | Physically Modeled Struck-Bar / Chime Instrument — inharmonic modal synthesis (free-free bar mode series), material character (metal/wood/glass/synthetic), decay, detune, velocity controls (VirtualRobot Chime-style) | implemented | sound/synthesis/struck_bar.py |
| SP-190 | FFT Spectral Gate — per-frequency threshold gating with manual/auto modes, M/S detection, tilt slope, sharpness, attack/release smoothing, freeze/delta modes, energy compensation (BLEASS Spectral Gate-style) | implemented | sound/effects/bleass_spectral_gate.py |
| SP-191 | 4-Voice Chorus/Harmonizer — per-voice offset delay + HP/LP filters + 12 selectable effects + ±12 st pitch shift with key/scale harmonization + Vintage Character mode; randomisers; dry/wet (Instant Audio Tetrasonic-style) | implemented | sound/effects/multivoice_chorus.py |
| SP-192 | 8-Pattern Long-Form Euclidean Sequencer — Björklund N-pulse/M-step distribution, up to 100 steps/pattern, per-pattern rotation, interlocking polyrhythmic cycles, MIDI export (Chronologies Max-for-Live-style) | implemented | sound/generators/longform_euclidean.py |
| SP-193 | Subharmonic Synthesis + Polyrhythmic Sequencing — two oscillators each with /2 & /4 subharmonic divisions (six-tone voice), two 4-step pitch sequencers, four clock dividers (1..16) with OR/XOR pulse logic (Trambustissimo COPRIMIA-style) | implemented | sound/synthesis/coprimia_engine.py |
| SP-194 | Analog 808 Drum Voice Synthesis + Per-Step Sequencer — synthesized kick/snare/clap/hat/tom/rimshot/cowbell/cymbal recipes, per-step tuning + velocity, 16-step pattern/fill generator (AudioKit Pro Super 808-style) | implemented | sound/synthesis/super_808.py |
| SP-195 | Weather-to-Generative-Ambient Mapper — temperature→root pitch/scale, wind→tempo/density/gate, humidity→filter brightness/pad detune, radar→rain-tick probability/accent (WeatherGen-style) | implemented | sound/generators/weather_gen.py |
| SP-196 | Stereo-Field Morphing Engine — constant-power per-source pan/level positioning, A/B snapshot field morph with smoothstep easing + per-source animated pan LFO (OSCILL/R L/RRY-style) | implemented | sound/effects/stereo_field_morph.py |
|
## Mastering (from MusicTech workflow)

| Method | Status | Location |
|--------|--------|----------|
| LUFS Metering (ITU-R BS.1770-4) | implemented | sound/effects/mastering.py |
| Dynamic EQ (resonance control) | implemented | sound/effects/mastering.py |
| Stereo Imaging (mono-safe) | implemented | sound/effects/mastering.py |
| Peak Limiter | implemented | sound/effects/mastering.py |

## Generative Event Cores (Karst-style)

| Core | Status | Location |
|------|--------|----------|
| MarkovCore | implemented | sound/generators/event_core.py |
| StochasticCore (tendency mask) | implemented | sound/generators/event_core.py |
| EuclideanCore (Bjorklund) | implemented | sound/generators/event_core.py |
| LSystemCore | implemented | sound/generators/event_core.py |
| WeightedRandomCore | implemented | sound/generators/event_core.py |
| — | Ratchet Sequencer (SuperOS-808-style) | implemented | sound/generators/ratchet_seq.py |
| — | Complex Noise Generator (Q210-style) | implemented | sound/generators/complex_noise.py |
| — | Trig-Condition Sequencer (Volca Drum alt-firmware-style) | implemented | sound/generators/trig_cond_seq.py |

## Planned (from surveillance, see surveillance.md)

| Method | Priority | Notes |
|--------|----------|-------|
| Spectral processing (STFT + demucs) | medium | effects/spectral.py planned |
| Mass-spring physical modeling | low | synthesis/physical.py, JAX optional |
| Guitar Pro / tab export | future | transcription pipeline |
| Flat.io integration | future | integrations/flat_io.py |
| Liminal Space 2 full algorithm library | low | liminal_reverb.py has gated decay + shimmer; 4,636 profiled algorithms + per-tap DLFO need parameter-scan framework |
| Monochord chord library / strum | low | chord voicing engine needs hand-voiced chord data or algorithmic voicing generator |
| Instrument X neural orchestral modeling | low | proprietary neural nets + dodecahedral IR captures; articulation-by-pitch/length routing could be approximated with voice_allocator + bowed.py |
