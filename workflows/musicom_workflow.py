# -*- coding: utf-8 -*-
"""Musicom workflow — single entry points for the design → realization loop.

This is the reorganization spine: instead of each project re-inventing a
bespoke compose.py / regen.py / produce_*.py, the workflow exposes ONE
compose() and ONE produce() that wire the knowledge (methods, styles,
instruments, sound) into the engine.

DESIGN (composition):
    from workflows.musicom_workflow import compose
    result = compose(
        style="pop",                 # style_registry key (or "flamenco", ...)
        method="001",                # composition method (methods_db) or "HC-012"
        form="verse-chorus",         # pop form template
        key="C", bpm=120,
        voices=[("Lead", "Flute"), ("Pad", "Piano"), ("Bass", "Double Bass"),
                ("Arp", "Clarinet"), ("Drums", "Drum Kit")],
    )
    result.midi_path          # validated, zero-drift MIDI
    result.provenance         # provenance.json sidecar

REALIZATION (production):
    from workflows.musicom_workflow import produce
    audio = produce(
        midi_path=result.midi_path,
        method="SP-011",             # sound production method (methods_db)
        params={"loop_gain": 0.996}, # method-specific knobs
        out_dir="Audio",
    )
    audio.wav_path / audio.ogg_path

If you only need the current best path without choices, call:
    compose(style="pop", ...)  # picks a default method per style
    produce(midi_path, "SP-001")  # SoundFont render (FluidSynth), always available

The registry functions build the tables that should live in docs/:
    method_table()  -> markdown table of composition methods
    sp_method_table() -> markdown table of sound production methods
    style_table()   -> markdown table of style templates
"""

import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# --- engine imports (editable install; no sys.path hacks needed) ------------
from structures import MidiInstrument, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit
from workflows.provenance import write_provenance
from sound.render.fluidsynth import discover_soundfont
from utilities.env import repo_root

# --- instruments (Phase 1b: real Instrument objects) ------------------------
_INSTR_DIR = str(Path(repo_root()) / "projects" / "Instruments")
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
try:
    from instrument_registry import ALL_INSTRUMENTS, by_name as _instr_by_name
except ImportError:
    ALL_INSTRUMENTS = {}
    def _instr_by_name(n):
        raise KeyError(n)


# --- style registry: extracted from the 53 genre dirs (Phase 1b) ------------
# Each style: typical tempo, time signature, form template, characteristic
# rhythm/motion, default voice roles.
STYLE_REGISTRY = {
    "pop": {
        "bpm": 120, "time_sig": "4/4",
        "form": "intro-verse-chorus-bridge-outro",
        "motion": "16th arp + backbeat",
        "default_voices": [("Lead", "Flute"), ("Pad", "Piano"),
                           ("Bass", "Double Bass"), ("Arp", "Clarinet"),
                           ("Drums", "Drum Kit")],
    },
    "bossa_nova": {
        "bpm": 100, "time_sig": "4/4",
        "form": "intro-A-A-B-A",
        "motion": "clave-ish guitar + soft brushes",
        "default_voices": [("Lead", "Flute"), ("Guitar", "Acoustic Guitar"),
                           ("Bass", "Double Bass"), ("Drums", "Drum Kit")],
    },
    "flamenco": {
        "bpm": 130, "time_sig": "3/4",
        "form": "intro-falseta-letra-falseta-cierre",
        "motion": "12-beat compas, Andalusian cadence",
        "default_voices": [("Lead", "Flute"), ("Guitar", "Acoustic Guitar"),
                           ("Bass", "Double Bass"), ("Drums", "Drum Kit")],
    },
    "jazz": {
        "bpm": 140, "time_sig": "4/4",
        "form": "head-solos-head",
        "motion": "swing 8ths, walking bass",
        "default_voices": [("Lead", "Trumpet"), ("Harmony", "Piano"),
                           ("Bass", "Double Bass"), ("Drums", "Drum Kit")],
    },
    "techno": {
        "bpm": 128, "time_sig": "4/4",
        "form": "intro-break-drop-outro",
        "motion": "4-on-floor kick, 16th hats",
        "default_voices": [("Bass", "Double Bass"), ("Arp", "Clarinet"),
                           ("Drums", "Drum Kit")],
    },
    "chanson": {
        "bpm": 126, "time_sig": "4/4",
        "form": "intro-verse-chorus-verse-chorus-outro",
        "motion": "march-like 4/4, strummed acoustic guitar, musette accordion, light brass",
        "default_voices": [("Lead", "Trumpet"), ("Accordion", "Accordion"),
                           ("Bass", "Double Bass"), ("Guitar", "Acoustic Guitar"),
                           ("Drums", "Drum Kit")],
    },
    "sinterklaas": {
        "bpm": 112, "time_sig": "4/4",
        "form": "intro-verse-chorus-verse-chorus-outro",
        "motion": "march oom-pah + dotted 'arrival' lilt + bell glitter",
        "default_voices": [("Lead", "Recorder"), ("Pad", "Celesta"),
                           ("Bass", "Tuba"), ("Arp", "Glockenspiel"),
                           ("Drums", "Drum Kit")],
    },
    "axel": {
        "bpm": 115, "time_sig": "4/4",
        "form": "through-composed",
        "motion": "evolving hybrid: ABS set-theory harmony + variation operators + balanced 8th-note flow",
        "default_voices": [("Lead", "Violin"), ("Pad", "Piano"),
                           ("Bass", "Double Bass"), ("Arp", "Acoustic Guitar"),
                           ("Drums", "Drum Kit")],
    },
}

# --- form palette: name -> (section names, bars per section, hint styles) ---
# Single source of truth for form/section layout, shared by compose() and the
# nightly composition cron (which imports pick_form()). Every entry is a
# (names, bars, style-hints) triple. Style-hints are substring-matched against
# the style name. Loop forms are special-cased in pick_form() (occasional).
FORM_PALETTE = {
    "loop":            (["Loop"], [8], ["loop"]),
    "loop4":           (["Loop"], [4], ["loop"]),
    "loop16":          (["Loop"], [16], ["loop"]),
    "aabb":            (["A", "A", "B", "B"], [4, 4, 4, 4], ["folk", "country", "chanson"]),
    "intro-a-a-b-a":   (["Intro", "A", "A", "B", "A"], [4, 8, 8, 8, 8], ["bossa", "jazz", "latin"]),
    "aba":             (["A", "B", "A"], [8, 8, 8], ["jazz", "classical", "chanson"]),
    "blues-12":        (["Blues"], [12], ["blues"]),
    "verse-chorus":    (["Intro", "Verse", "Chorus", "Verse2", "Chorus2", "Outro"],
                        [4, 8, 8, 8, 8, 4],
                        ["pop", "rock", "soul", "country", "chanson"]),
    "intro-verse-chorus-bridge-outro":
                       (["Intro", "Verse", "Chorus", "Bridge", "Outro"],
                        [4, 8, 8, 4, 4], ["pop"]),
    "head-solos-head": (["Head", "Solo1", "Solo2", "Head"], [8, 8, 8, 8], ["jazz"]),
    "intro-falseta-letra-falseta-cierre":
                       (["Intro", "Falseta", "Letra", "Falseta", "Cierre"],
                        [4, 8, 8, 8, 4], ["flamenco"]),
    "intro-break-drop-outro":
                       (["Intro", "Break", "Drop", "Outro"], [4, 8, 8, 4],
                        ["techno", "edm", "house"]),
    "intro-verse-chorus-verse-chorus-outro":
                       (["Intro", "Verse", "Chorus", "Verse", "Chorus", "Outro"],
                        [4, 8, 8, 8, 8, 4], ["chanson"]),
    "through-composed": (["S1", "S2", "S3", "S4", "S5", "S6"], [4] * 6,
                         ["ambient", "experimental", "classical", "axel"]),
    "rondo":           (["A", "B", "A", "C", "A"], [4] * 5, ["classical"]),
    "cinematic-build": (["Intro", "Build", "Rise", "Peak", "Resolve"],
                        [4, 8, 8, 8, 4], ["cinematic", "ambient"]),
    "strophic":        (["Verse", "Verse", "Verse", "Verse"], [8, 8, 8, 8],
                        ["folk", "chanson", "sinterklaas", "kinderlied"]),
}


def form_to_sections(form_name):
    """Resolve a form name to (section_names, bars_per). Returns None if unknown."""
    if not form_name:
        return None
    key = str(form_name).lower().replace(" ", "-")
    entry = FORM_PALETTE.get(key)
    if entry is None:
        return None
    names, bars, _ = entry
    return list(names), list(bars)


LOOP_FORMS = ("loop", "loop4", "loop16")


def pick_form(style=None, rng=None, loop_prob=1.0 / 7.0):
    """Pick a random form, weighted by style-hints. Loops are occasional.

    Loops are an occasional option (loop_prob, default ~1/7) — NOT the default;
    otherwise every style's candidate pool would be loop-dominated. Style is
    substring-matched against each non-loop form's hint-styles; if nothing
    matches (or style is None), the full non-loop palette is the pool.
    """
    rng = rng or __import__("random")
    if rng.random() < loop_prob:
        return rng.choice(LOOP_FORMS)
    s = (style or "").lower()
    candidates = [n for n, (_, _, hints) in FORM_PALETTE.items()
                  if n not in LOOP_FORMS and any(h in s for h in hints)]
    if not candidates:
        candidates = [n for n in FORM_PALETTE if n not in LOOP_FORMS]
    return rng.choice(candidates)


# --- method defaults (composition methods by ID → short description) -------
# Keys = methods_db.md method IDs. Values = (short desc, style hint).
COMPOSITION_METHODS = {
    "001": "Skeleton-First Refinement (rules, form-first)",
    "002": "Markov Probabilistic Transitions (stochastic)",
    "012": "Euclidean Groove Locking (rules, rhythm)",
    "018": "Schillinger System (rhythm interference)",
    "023": "Tendency Masking Stochastic Bounds",
    "026": "Deconstructive Phase-Shift Minimalism",
    "032": "Isorhythmic Talea-Color Mapping",
    "040": "Perlin Noise Composition (nature-led)",
    "043": "Strange Attractor Trajectory Mapping",
    "048": "Reflected Brownian Motion Pitch Diffusion",
    "059": "Echo State Network Reservoir Composition",
    "HC-012": "Flamenco Compas & Falseta (human method)",
    "HC-007": "Lyric-Melody Prosody (human method)",
}

# --- sound production methods (SP table → implementation path) -------------
# Maps SP method ID to the shared sound/ module that implements it.
SP_METHODS = {
    "SP-001": ("sound.render.fluidsynth", "Multi-timbral SoundFont (FluidSynth)"),
    "SP-011": ("sound.synthesis.karplus_strong", "Karplus-Strong String Synthesis"),
    "SP-021": ("sound.synthesis.binaural", "Binaural HRTF Spatialization"),
    "SP-024": ("sound.synthesis.bowed", "Bowed String Physical Modeling"),
    "SP-026": ("sound.effects.phase_vocoder", "Spectral Phase Vocoder Resynthesis"),
    "SP-028": ("sound.effects.lpc_synth", "Linear Predictive Coding Synthesis"),
    "SP-032": ("sound.effects.fdn_reverb", "Feedback Delay Network Reverb"),
    "SP-033": ("sound.synthesis.supersaw_swarm", "Detuned Saw Swarm + Scale/Chord Quantize + Morph Pad"),
    "SP-034": ("sound.effects.bbd_chorus", "BBD Chorus Ensemble (Clock/Compander/Per-Voice Variation)"),
    "SP-035": ("sound.effects.shimmer_reverb", "Fractional-Pitch Shimmer Reverb (SOLA Shift in Feedback)"),
    "SP-036": ("sound.synthesis.formant_voice", "Klatt-Cascade Formant Voice / Speech Synthesis (klattsch-style)"),
    "SP-037": ("sound.effects.subharmonic", "Pitch-Tracked 3-Band Sub-Harmonic Generator (Penteo 8 Synthesized LFE-style)"),
    # NOTE (2026-09-10): docs/methods.md already reserves SP-038..SP-068 for the
    # absolute-layer catalog (VOSIM, FDTD, DDSP, ...).  The LAYER DISCIPLINE
    # union (SP_METHODS ∪ methods-registry.md) therefore under-counts; the true
    # next free SP-ID is the global max across all three docs + 1 = SP-069.
    "SP-069": ("sound.effects.topology_distortion", "Switched Discrete Distortion Topology Bank (FuzzBillion-style)"),
    "SP-070": ("sound.effects.morph_filter", "Morphing Five-Character Resonant Filter (ZERO9 Fusion Filter-style)"),
    "SP-071": ("sound.effects.severance", "Gated Reverb + Dual-Engine Delay + Glitch Chain + Parallel Band Compressor (ZERO9-style)"),
    "SP-072": ("sound.synthesis.critter_pad", "Three-Partial Pad Bank with Stochastic Microtonal Critters Layer (Brackish Pads-style)"),
    "SP-073": ("sound.synthesis.music_box", "Twin-Detuned-Comb Music Box Modal Synthesis (Muro Box N40-style)"),
    "SP-074": ("sound.generators.drum_machine", "Eight-Channel Sample Drum Machine + Sequencer (Bullfrog Drums-style)"),
    "SP-075": ("sound.render.hybrid", "Voice-Like Instrument Hybrid Render (synthesized voice tracks + SoundFont backing)"),
    # 2026-09-14 scan (adopted + registered 2026-09-17)
    "SP-076": ("sound.synthesis.lfsr_voice", "Tuned LFSR Digital-Noise Voice (Noise Engineering AT Legio-style)"),
    "SP-077": ("sound.synthesis.tzfm", "Through-Zero FM + Per-Note Waveform Stepping (Korg Prologue Elixir-style)"),
    "SP-078": ("sound.generators.polymetric_grid", "16-Track Polymetric Step Sequencer w/ Per-Step Graphs (Rapid Flow omniGRID-style)"),
    "SP-079": ("sound.generators.acid_seq", "Scale-Locked Acid Sequencer + 303/202 Voice (BS-203 MacroAcidizer-style)"),
    "SP-080": ("sound.generators.cadence_variator", "Cadence Engine Rhythmic Variator w/ Flux Randomizer (Emergence Audio Envoy-style)"),
    "SP-081": ("sound.modular.random8", "8-Channel Quantized Random CV Source (Befaco/Mylar Melodies RANDOM8-style)"),
    "SP-082": ("sound.synthesis.string_scales", "Scale-Quantized String Arpeggiator Voice (Zlosynth Arplus-style)"),
    "SP-083": ("sound.modular.wandering", "Non-LFO Wandering Engine + Portal + Drift Clouds Voice (Sound Dust-style)"),
    # 2026-09-17 scan
    "SP-084": ("sound.synthesis.air_pipe", "Flue-Pipe Physical Model w/ Air-Supply Modulation (Modartt Airteq-style)"),
    "SP-085": ("sound.effects.glitch_chopper", "Transient-Snapped Segment Chopper w/ Glitch/Reverse Probability (GlitchShredder-style)"),
    "SP-086": ("sound.generators.harmony_writer", "Rule-Based Melody Harmony Writer w/ Voice Leading (HarmonyKeen-style)"),
    # 2026-09-21 scan
    "SP-090": ("sound.effects.orbit_sculptor", "3-Band Orbital Stereo Sculptor / AutoPanner (SoundGhost Orbit-style)"),
    "SP-091": ("sound.effects.delta_sigma_saturator", "Physics-Based Delta-Sigma Converter Saturation & Circuit Strain (Mixland Grey Matter-style)"),
    # 2026-09-24 scan
    "SP-092": ("sound.effects.multiband_saturator", "6-Band Multiband Saturator w/ 15 Selectable Algorithms & Per-Band M/S Routing (Kreuzberg Audio Oberton-style)"),
    # 2026-09-28 scan
    "SP-094": ("sound.generators.random_note_gen", "Random Note Generator + Note Chance Sequencer (Maschine 3.7 Random Note Gen / Note Event Chance-style)"),
    "SP-095": ("sound.generators.euclidean_fill_seq", "Euclidean Fill Sequencer w/ Live Rotation (Maschine 3.7 Euclidean Sequencer-style)"),
    # 2026-10-01 scan
    "SP-096": ("sound.effects.haas_zone", "Multi-Tap Modulated Short-Delay Processor / Haas Zone (Verbos Haas Zone Processor-style)"),
    "SP-097": ("sound.effects.mega_morph", "Multi-Segment Envelope Generator for Parameter Modulation (Sync Audio MegaMorph-style)"),
    "SP-098": ("sound.generators.fractal_seq", "Fractal Sequence Generator — Thue-Morse/Fibonacci/Sierpinski/Logistic Map (Kaona B.A.C.H. FRACTAL-style)"),
    # 2026-10-05 scan
    "SP-099": ("sound.effects.ir_designer", "Impulse Response Designer — 10 algorithmic IR synthesis techniques (Convolution Playground-style)"),
    "SP-100": ("sound.generators.bach_composer", "B.A.C.H. Composition Generator — 11 algorithmic composition engines: FUGUE/CANON/PROBA/TINTINNABULI/MINIMAL/CELLULAR/TREE/MOTIF/HYBRID/GROOVE/GROOVE_MIX (Kaona B.A.C.H.-style)"),
    # 2026-10-08 scan
    "SP-101": ("sound.synthesis.modal_blot", "BLOT-style Geometric Modal Resonator Network — 8-mode just-intonation resonators, waveguide strings, formant filters, ring modulation, multiband saturation, FDN memory (Laboratory 0 BLOT-style)"),
    "SP-102": ("sound.effects.raspel_filter", "Raspel-style Saturated Cascade Filter + Wavefolder — 6 filter types (LP2/4/6, HP2/4, BP4), per-stage saturation drive, post-filter Character wavefolder (Kreuzberg Audio Raspel-style)"),
    # 2026-10-12 scan
    "SP-103": ("sound.effects.parallel_filter_bank", "Filtopia-style 5-Parallel SEM Filter Bank — 5 parallel 12dB/oct filters (Oberheim SEM-inspired), per-filter cutoff offset/resonance, switchable LP/BP on slots 1&5 (Analogue Solutions Filtopia-style)"),
    "SP-104": ("sound.generators.param_animator", "Pentaphonic-style Parameter Animator — 16-step modulation pattern generator for 4 synthesis parameters (cutoff/resonance/pitch_mod/gain), per-lane interpolation/depth/speed, 4 loop modes (Cherry Audio Pentaphonic-style)"),
    "SP-105": ("sound.effects.spectral_panner", "Spectral Brightness Panner — frequency-dependent auto-panner driven by spectral centroid/brightness analysis, independent per-channel paths, virtual centre mode, LFO blend, 3 pan profiles (Sound Particles Brightness Panner 2-style)"),
    # 2026-10-15 scan
    "SP-106": ("sound.effects.frequency_shifter", "SSB Frequency Shifter w/ Spiral Feedback — stereo/mono quadrature modes, ratio-coupled channels, delay+blur+shelf filter feedback path (FAC Gravity-style)"),
    "SP-107": ("sound.effects.bit_crusher", "Bit Crusher / Fidelity Reducer — linked sample-rate/bit-depth macro, Iron/Worn character voicing, aliasing foldover emphasis (Modbap Fidelity Theory-style)"),
    "SP-108": ("sound.generators.poly_arp_seq", "Polyphonic Arpeggiator + Step Sequencer — Up/Down/UpDown/Random/Assign arp modes, 1-4 octave, dotted/triplet/swing; 512-step polyphonic sequencer with forward/backward/pendulum, chord recording, transpose (Prophet Rev4 firmware-mod-style)"),
    # 2026-10-19 scan
    "SP-109": ("sound.effects.tape_stop", "Tape-Stop / Turntable-Stop Processor — Classic (rate-ramp resample: pitch+time drop together), Modern (granular pitch-only drop, time-locked), Loop (capture+retrigger stutter) modes; automatable speed curve (Cableguys TimeStop-style)"),
    "SP-110": ("sound.effects.hyperwarp_granular", "Graph-Sequenced Granular Warp — 16-step drawable graph (speed/direction/size/pitch/filter lanes) driving a granular engine; 7 per-grain sonic-imprint profiles: Clean/Flange/Degrade/Filter Spam/Harmo-Nicer/Fauxcoder/Lo-Fizzly; one-click random patches (Baby Audio HyperWarp-style)"),
    "SP-111": ("sound.synthesis.odd1_engine", "Multi-Playhead Microsonic Granular Engine — 2 layers x 4 playheads with TIME PATH (forward/backward/freeze), independent pitch/speed, grain spacing/size morph, per-grain frequency-selective filter; SYNTH/LIVE (60s rolling buffer)/LOOPS (phase-locked independent loops) modes (Oddment ODD-1-style)"),
    "SP-112": ("sound.generators.auto_divisi", "Auto Divisi — chord-note distribution across N instrument parts: per-part ranges, workload balancing, minimal-motion voice-leading, unison doublings; Note-off Revoice (Forma Labs Filament 1.2-style)"),
    "SP-113": ("sound.effects.supervariable_filter", "Supervariable VCF — 4-D filter (cutoff/resonance/bandwidth/profile): continuous HP->notch->LP character morph via SVF output blending, 2/3/4-pole LP cascade, BP/X/lp24 modes, voltage-controlled profile modulation (Shear Electronics Relic-style)"),
    "SP-114": ("sound.modular.mod_matrix", "Generic Modulation Matrix — 16 slots x 20 sources x 56 destinations, per-slot amount/enable, uni/bipolar-aware summing, seeded S&H/noise, A/B snapshot morph slider (Sequential Take 5 editor-style)"),
    # 2026-10-22 scan
    "SP-115": ("sound.generators.chord_arranger", "Chord-Driven 3-Track Generative Arranger — input chords -> chord/rhythm + arpeggiated melody + harmony-following bass tracks; ratchets/trills/swing/probability/accents/Euclidean muting; 8-macro + 16-step-lane modulation bus (Midicake UNA-style)"),
    "SP-116": ("sound.generators.multimode_sample_player", "Seven-Mode Sample Playback Engine — oneshot/loop/slice/granular/stretch/pluck/wave; equal/transient/manual slicing; WSOLA time-stretch; KS pluck from sample attack; wavetable scan; slide-trig parameter glide (Elektron Model-TG firmware-style)"),
    "SP-117": ("sound.effects.reverse_reverb", "Reverse Reverb — reverse -> IR convolution (decaying-noise reverb, pre-delay) -> reverse back -> wet/dry mix, align-to-hit trimming + boundary fades (Bixlab Reverse Reverb-style)"),
    "SP-118": ("sound.effects.resonant_filterbank", "10-Band Fixed-Frequency Resonant Filterbank — 29Hz..11kHz log-spaced BPFs, per-band boost/cut + bipolar resonance, global feedback loop, stereo Spread, LP/HP/BP/notch Filter mode, self-oscillating drone (Erica Synths Resonant Filterbank-style)"),
    "SP-119": ("sound.effects.spectral_resonance_suppressor", "Spectral Resonance Suppressor — STFT de-resonator: median-baseline excess peak detection, shaped suppression gains, freq+time smoothing, midrange band focus (Newfangled Audio Fixate:Midrange-style)"),
    "SP-120": ("sound.synthesis.waveshaper_voice", "Wavetable Scan + Nonlinear Wave-Shaper Voice — phase-accumulator frame-interpolated scan, tanh/soft-clip/asym/Chebyshev transfer functions (harmonic generation), 16-step LFO on drive/position/pitch, two-layer blend, stereo spread (Roland n/vision-style)"),
    # 2026-10-22 scan, late additions (SP-121/SP-122 held by in-flight
    # CompositionMethods drafts — VDPS, HCSC — at scan time; not in the
    # registries; skipped to avoid collision, see surveillance.md)
    "SP-123": ("sound.effects.scale_eq", "Scale-Aware Harmonic EQ — key/scale-locked peaking bank: boosts only in-key note freqs, cuts only out-of-key; Live Band (bands at played MIDI notes); dynamic comp/exp per band; M/S Magic Shelf (low shelf on Mid, high shelf on Sides) (Scaler EQ Pro-style)"),
    "SP-124": ("sound.synthesis.circle_drone", "Six-Oscillator Always-On Drone Voice — per-osc tuning ±3600 cents + Random Tune, per-osc tanh waveshaping, unison (More), Thick detune/stereo width, Unity knob scaling all tuning offsets, drone-length A/R envelope, resonant LP + Schroeder tail (Impact Soundworks Circle Drone Of Doom-style)"),
    "SP-125": ("sound.effects.lofi_reverb", "Multi-Mode Algorithmic Reverb w/ Period-Accurate Lo-Fi Rates — 11 modes (plate/room/hall/cloud/flanged-hall/spring-tank/snappy/alternate-tank), two 32 kHz Abstract Hall modes (dark/gritty), gain-into-clipping drive (Synthesizers.com Q215-style)"),
    # 2026-10-26 scan
    "SP-126": ("sound.effects.spectral_journey", "8-Slot Granular × Spectral Morph Engine — complex-STFT journey crossfade across 8 slots, 15 partial effects (shift/stretch/compress/freeze/blur/prune/inharmonic/comb/tilt/formant/phase_rand/gate/mirror/ring), grain length sets time-frequency uncertainty (Blinksonic Holodrift-style)"),
    "SP-127": ("sound.generators.drumline", "Ten-Model Drum Synthesizer + Funk Humaniser — kick/snare/rim/closed+open hat/conga low+high/shaker/clap/tom, four params each (tone/decay/pitch/snap), per-hit timing+pitch variation, dynamic HPF+LPF+compressor+drive filter (Teenage Engineering OP-XY drumline-style)"),
    "SP-128": ("sound.effects.quadra_morph", "Four-Corner XY Morph Multi-Effect — 4 effect chains of up to 4 processors (10 implemented), bilinear morph weights, manual/auto/draw/16-step motion, smoothed weights for click-free gestures (Sample Logic Quadra-style)"),
    "SP-129": ("sound.synthesis.keys_engine", "Tine/Reed/Clav Keys Engine — inharmonic modal tine w/ bark, asymmetric-reed + body resonance, Karplus-Strong clav w/ pickup comb, diatonic Chord mode + scale quantise (TE OP-1 alt-firmware Keys-style)"),
    "SP-130": ("sound.generators.sample_flipper", "16-Slot Sample Flipper — resample 'grab' into 16 slots, 16 flip modes (reverse/alternate/random/pingpong/ratchet2-4/gates/pitch/stutter/chop-ladder), deterministic playback plan rendering (Knobula Drum Farm Player-style)"),
    "SP-131": ("sound.generators.key_chord_transformer", "In-Key Chord Transformer — white key -> stacked scale thirds, black key -> 9th/11th/13th colour, exact vs compact voicing, octave shift, seeded randomisation, strum + arpeggiate, performance list capture (Denormal Guardrail-style)"),
    # 2026-10-29 scan
    "SP-132": ("sound.synthesis.plaits_models", "Plaits-Style Multi-Model Synthesis Voice — 10 models (VA/wavefold/FM/formant/harmonic/wavetable/modal/string/drum/noise) sharing Harmonics/Timbre/Morph macros, ADSR or Plaits-style LPG envelope (Push and Groove MICRONIX-style)"),
    "SP-133": ("sound.effects.lexicon_224_reverb", "Lexicon 224-Style Diffuse Delay-Network Reverb — predelay, all-pass diffusers, 8 cross-coupled modulated delay lines, bass/treble decay in feedback loop, 6 programs, converter 'dirt' bit-depth + ZOH (Cineol-X 224-style)"),
    "SP-134": ("sound.synthesis.bbd_resonator", "BBD Resonator Voice — tuned clocked bucket-brigade delay line: stages*f0 clock, per-tick charge-transfer lowpass, ZOH grain, clock jitter, pre-emphasis, impulse/click/noise exciter (Morphor ECHON 6-style)"),
    # 2026-11-02 scan
    "SP-135": ("sound.modular.modbox_cv", "Multi-Mode CV Generator — 3-phase LFO (phase-offset/phase-mod/freq-spread 1:8 modes, saw->sine->tri->ramp morph), Skew LFO (slope + exp->lin->log shape, 1V/oct), digital S&H/T&H/Turing Machine (1-32 step probability loop), noise, clock ratios 1:512..4:1 (WMD Modbox MKII-style)"),
    "SP-136": ("sound.generators.drum_grid", "128-Step Drum Grid Sequencer — Euclidean (Björklund), per-step velocity/pan/shift/probability/filter/resonance/bitrate/stretch lanes, 7 shuffle modes, +/-64ms per-track shift, rolls w/ interval/shape/curve, per-lane 8-slot play modes (Layer/Random/Cycle/Velocity/Morph), choke groups (Rapid Flow drumGRID-style)"),
    "SP-137": ("sound.generators.wave_melody", "Waveform->Melody Generator — wave-shape amplitude+slope mapped to scale degrees, 4 parallel lanes w/ length/speed, key/scale quantizer w/ chord-following, note probability + timing jitter, MIDI export (BangZilla Wave Theory-style)"),
    "SP-138": ("sound.effects.spectral_sidechain", "Spectral Sidechain — STFT log-band ducking driven by competing-track band energy (threshold/ratio/knee, attack/release smoothing), plus blob-map pan/height/depth analysis (Art DSP Canvas 2.0-style)"),
    "SP-139": ("sound.synthesis.noise_resonator", "Noise-Through-Resonance Voice — 8 noise families (white/pink/brown/blue/metallic/frying/rainforest/grain) exciting up to 3 resonators (VA/FM/harmonic/wavemap/acoustic modal+comb), multimode 12/24dB filter, soft clipper, dual layers (Expressive E Noisy 2.6-style)"),
    "SP-140": ("sound.synthesis.string_ensemble", "String Ensemble Voice — detuned sub-osc string core (8'/4'/2' stack, slow drift), Streichfett-style 3-tap ensemble chorus, wavetable/FM layer blend, Flavour per-note variation, shimmer tail; + Lines 8-voice VA (Crema Texture/Lines engines) (Waldorf Crema-style)"),
    "SP-141": ("sound.modular.patch_mutator", "Controlled Patch Mutation — selectable/locked params, strength, correlated group perturbations (similarity-aware), offset/scale/randomize/swap ops, module scrambler w/ keep-set, 5-easing patch morph animator (Warsaw Wave Revolt / NI Massive XL Mutator-style)"),
    # 2026-11-05 scan
    "SP-142": ("sound.effects.spectral_warper", "Spectral AudioWarp — phase-locked (identity) STFT time-stretch/pitch-shift with instantaneous-frequency propagation, transient detection + phase reset, cepstral-envelope formant preservation and frame-energy matching (Steinberg Cubase 16 Spectral AudioWarp-style)"),
    "SP-143": ("sound.effects.formant_harmonizer", "Formant-Preserving Vocal Harmonizer — YIN f0 tracking, PSOLA grain shifts (grain reuse, duration preserved, formants held), scale-snap pitch correction w/ retune glide, up to 3 diatonic harmony parts by scale degree, Clones/Droid/Vibrato/Tremolo characters (Klevgrand Altitude Harmony-style)"),
    "SP-144": ("sound.generators.arp1601_seq", "ARP 1601 Sequencer — 16 steps splittable into 2x8 patterns, per-step Skip/Reset switch positions, 3 gate buses w/ clocked Gate-1 accents, pulse-width + per-step PW CV for staccato→legato, scale quantiser after transpose, position-1 CV trigger (Behringer 1601-style)"),
    "SP-145": ("sound.generators.strum_stretch", "Key Editor Strum + Stretch Selection — chord-onset spreading (up/down/alternate/random, linear/ease/exp/s-curve, velocity ramp, jitter, chord grouping) and time-warp of a passage to a target length with accel/rit/s-curve onsets and derivative-scaled note lengths (Steinberg Cubase 16-style)"),
    "SP-146": ("sound.effects.feedback_loop_fx", "Feedback-Loop Echo + Codec Loss — fractional delay whose wobble (wow/flutter/drift), tanh drive, tone band-limiting, all-pass smear and bitrate-derived bit-depth/bandwidth reduction run inside the feedback path, plus offline spectral codec (log-magnitude quantisation + band limit) (XLN Audio RC-20 V2 Echo/Loss-style)"),
    # 2026-11-09 scan
    "SP-147": ("sound.synthesis.boids_wavetable", "Boid-Flock Wavetable Synthesis — 1..24 wavetable oscillators per note flying over an nxn grid of single-cycle frames with Reynolds flocking (separation/alignment/cohesion), 12 attractor trajectories, up to 9 predators, tempo-synced motion, per-boid detune + own FM modulator, flock metrics as modulation sources (Morpheral Machines The Swarm-style)"),
    "SP-148": ("sound.modular.mod_functions", "Modulation Function Generators — 4 multi-segment ramps with linear→exponential per-segment curves and tempo sync, 3 breakpoint trackers incl. 4-step stepped mode, one-pole lag processor with independent rise/fall (Oberheim Matrix-12-style)"),
    # 2026-11-12 scan
    "SP-150": ("sound.synthesis.sandbender_fm", "4-Op FM Voice w/ Per-Operator Waveshaping — arbitrary routing matrix (drawn algorithms), harmonic/free/fixed operator tuning, tri→sine→pulse per-op shaper, symmetric/asymmetric/soft wavefolder, sub + 6 noise types, SVF filter, modeled low-pass gate (Audio Damage Sandbender-style)"),
    "SP-151": ("sound.synthesis.anukari_modal", "3D Resonator-Object Network — string/bar/plate/membrane/tube/bell mode banks with material damping, 1/(1+(d/r)^2) spatial coupling through delayed rings, pluck/strike/bow/mouthpiece exciters, movable Modulosphere (Anukari 1.1-style)"),
    "SP-152": ("sound.effects.phrase_delay_midgar", "Phrase Delay + Shimmer Multi-Stage Ambience — capture-window varispeed read heads w/ stutter retrigger and per-head pan, asymmetric distortion, random-walk allpass Fluctuator, dual companded PT2399 delays, octave-up shimmer tail (Bram Bos MIDGAR-style)"),
    "SP-153": ("sound.synthesis.slot_morph_synth", "Slot-Morphing Subtractive Voice — 8 stored oscillator configs + 8 filter configs sequenced or swept at independent rates up to audio frequency, parameter locks, component-tolerance saw-core pair, ZDF ladder w/ per-sample coefficients (Unusable Engineering Currents & Nostalgia-style)"),
    "SP-154": ("sound.effects.wax_theory_vinyl", "Groove-Velocity Vinyl Model — Side control = 51→21 cm/s linear velocity driving 2nd-harmonic tracing distortion, v/(2λ) bandwidth limit, wow/flutter, LP/45/78 formats, HiFi/DJ/Worn stylus profiles, dust ticks + scratch pop + bearing rumble, platter brake (Modbap Wax Theory-style)"),
    "SP-155": ("sound.generators.gilla_arp", "Harmonic-Locked Evolving Arpeggiator + Response-Curve Mod Matrix — JI-consonance-scored walk over chord tones w/ recency memory and register drift, 32-step classic arp w/ per-step velocity/gate, per-assignment depth with linear/exp/log/s-curve/inverse response (quietformat CERNION GILLA ARP-style)"),
    "SP-156": ("sound.effects.hose_delay", "Cooper Time Cube Hose Delay — time-of-flight fractional delay (d = L/c) per hose, odd-mode tube resonances, per-4 ms wall-loss lowpass, 4-stage allpass dispersion, speaker compression, dual lines with mutual crosstalk, bass/treble shelves + HPF (UAD Cooper Time Cube-style)"),
    "SP-157": ("sound.effects.whole_tone_filterbank", "48-Band Whole-Tone Filter Bank — 48 RBJ bandpass bands spaced in whole tones over 8 octaves (40 Hz–9.1 kHz), 12/24 dB slopes, per-band resonance, MIDI-playable band gains, per-band ring mod, odd/even panning, FFT band-profile freeze + spectral transfer (AudioThing/Hainbach Seconds-style)"),
    "SP-158": ("sound.generators.arp2_seq", "Arp 2.0 Probability/Iteration/Fill Arpeggiator — independent per-step probability, iteration ratchet, pass-level fill gating (Nth-pass + phase), direction modes (up/down/updown/downup/converge/diverge/random), octave pool, velocity-spread randomizer, absolute-tick events (Synthstrom Deluge 1.3 Derbyshire-style)"),
    "SP-159": ("sound.synthesis.origami_duo", "Dual Complex Oscillator Voice — two AS3340 saw/pulse cores, comparator triangle→square morph with threshold pulse width, multi-stage sine wavefolder, unipolar/bipolar VCA (ring mod), four-output phase-spread LFO, AD/AR envelope, L/R↔M/S width matrix (Larix Elektro Origami Duo-style)"),
    "SP-160": ("sound.effects.feedback_lab", "Dual-Channel Feedback Instrument — 0–40 dB VCAs, TPT resonant LP/HP filters, companded PT2399 delay whose bandwidth falls with delay time, series/parallel routing, 4 feedback paths (self + cross) driving self-oscillation, global env/LFO modulator with 4 bipolar CV outs, output clipping limit cycle (Body Synths Laboratory-style)"),
    "SP-161": ("sound.effects.multiband_freq_shifter", "Three-Band Stereo SSB Frequency Shifter — flat-sum complementary crossover (1..32 cascaded poles = 6–192 dB/oct), Hilbert analytic per band, per-band up/down/both sideband, quadrature fuzz, MIDI-anchored scale-snapped shift amounts (FAC Shifter-style)"),
    "SP-162": ("sound.generators.fm_groovebox", "Four-Operator FM Groovebox — 8 algorithm routings as data, per-step ratio/index/feedback/algorithm parameter locks, 4-track step sequencer with ratchet/probability/tie/swing, absolute-tick events + audio render (Pikoto-style)"),
    "SP-163": ("sound.synthesis.tb303_circuit", "Circuit-Topology Ladder Bass Voice — curved capacitor-discharge saw, 4-pole ladder with per-stage tanh and soft-clipped resonance feedback, exponential cutoff env in octaves, accent driving VCA+resonance+env retrigger together, slide portamento, full(4x OS)/economy quality modes (DW-303 topology-level)"),
    "SP-164": ("sound.generators.multi_playhead_seq", "Multi-Playhead Sequencer — 3 independent read heads per track with own length/direction/clock division/output, 8 sequencer types (NOTE_GRID/EUCLID/ORBIT/TRAPDOOR/DEFLECTOR/PACHINKO/LOGIC/PATHWAYS), polymetric phasing, absolute-tick events + SMF export (AARM ADEPT-style)"),
    "SP-165": ("sound.effects.upward_dynamics", "Two-Band Upward + Downward Dynamics w/ Tube Drive — zero-phase complementary raised-cosine FFT crossover (bit-exact reconstruction), upward compression below threshold + downward above, peak/RMS hybrid detector, tilt/bias asymmetric saturation, dry/wet (Freqport FreqLift-style)"),
    "SP-166": ("sound.effects.structural_split_eq", "Structural Split EQ — differential fast/slow envelope decomposition into transient/tonal elements (bit-exact complementary sum), per-element 8-band zero-phase EQ, per-element dynamics, constant-power pan, band-energy unmask analysis (Eventide SplitEQ 2-style)"),
    "SP-167": ("sound.generators.formula_drumkit", "Formula-Driven Procedural Drum Kit — AST-whitelisted pitch/amp/cutoff formulas over t, layer waveforms (sine/tri/saw/square/noise/metal/FM), per-layer envelope-following cutoff, Live per-hit variation, HP/LP/saturator order, declarative kit specs (Drumlabooh 14-style)"),
    # 2026-11-23 scan
    "SP-168": ("sound.synthesis.virus_va", "Virus-Style VA Voice — 3 morphing oscillators (saw->pulse morph, tri blend, hard sync, linear FM), sub/noise/ring mod, 2 multimode filters w/ serial/parallel/stereo/bypass routing, 2 ADSR, 3 LFOs, 6-slot mod matrix, unison/mono+glide poly (InfeKt-FM1 firmware-style)"),
    "SP-169": ("sound.synthesis.paraphonic_voice", "Paraphonic Semi-Modular Voice — N oscs sharing one filter chain + amp env (mono/2/4-note), PWM + linear FM + sync + glide, tanh saturating mixer, Moog ladder, series/parallel/stereo dual-filter routing (Dubspot SM-1-style)"),
    "SP-170": ("sound.generators.wavetable_drums", "Eight-Track Wavetable Drum Synth + Sequencer — dual wavetable oscs + 5 noise types + 10 tick sources, 6 filter types w/ filter env, amp env w/ distortion, 3 mod sources, 16-step seq w/ substeps/trigger conditions/param locks/swing (Sonicware CyDrums'-style)"),
    "SP-171": ("sound.effects.drum_replacer", "Drum Replacement / Reinforcement — threshold/detail/retrigger hit detection, phase-vs-transient sample alignment, velocity-scaled sample playout, manual add/remove + Keep/Remove Similar by hit feature (Drumagog 6-style)"),
    # 2026-12-03 scan
    "SP-172": ("sound.generators.orchid_chord", "Orchid Chord Engine — chord generation from single-note/two-finger input: 4 chord types, 4 extensions, independent Chord/Bass inversions, 12 major/minor key modes, 5 performance modes (Strum/Slop/Harp/Arpeggiate/Pattern) (Telepathic Instruments Orchid V-style)"),
    "SP-173": ("sound.synthesis.riemann_synth", "Riemann Zeta-Zero-Tuned Supersaw — detuned saw stack using Riemann zeta-function nontrivial zeros as tuning offsets, prime-number harmonic shaping, prime-rate LFO (Riemann Synth by Daniel Breyer-style)"),
    "SP-174": ("sound.effects.bass_synth_processor", "Audio-Driven Bass Synth Processor — pitch-tracking 3-layer monophonic bass synth (SUB/ROOT/UPPER), A/B morph engine, SVF filter with LP/BP/HP modes, drive saturation (Vexon Audio Tensile-style)"),
    "SP-175": ("sound.synthesis.resonant_delay_voice", "Resonant Delay Hybrid Voice — single complex oscillator (5 waveshapes + harmonics + noise) feeding a per-voice 4-line resonant delay matrix with chorus/tuned/random/slapback modes (NUSofting Sinnah 2.0-style)"),
    # 2026-12-07 surveillance scan
    "SP-176": ("sound.effects.spectral_reverb", "FFT Spectral Reverb w/ Spectral Processing Blocks — configurable block/hop/smooth, spectral maps, freeze, 4 block slots (Spectral Gate/Ducker/Harmony Follow/Enhancer/Pitch Shift/Freq Shift) (BLEASS Spectral Reverb-style)"),
    "SP-177": ("sound.modular.drawable_shapes", "Drawable Modulation Shapes / Motion LFO — user-drawn breakpoint shapes with linear/cubic interpolation, Hz or tempo-synced rate, depth/offset/smoothing (Zero9 Earthwave-style)"),
    "SP-178": ("sound.effects.percolate_granular", "Percolate Granular Engine — random impulse selector/combiner from transient-detected segments, controlled density/overlap/amplitude jitter/probability (ebbandflow Lanes Percolate-style)"),
    # 2026-12-10 surveillance scan
    "SP-179": ("sound.modular.event_modulator", "Event Modulator — per-note/event modulation curves that move with the event; per-voice spread, breakpoint interpolation, multi-target (Bitwig Studio 6.2 Event Modulators-style)"),
    "SP-180": ("sound.effects.reverb_designer", "Reverb Designer — draw-in reverb with procedural IR generation from Level/Density/Width/Randomness/Noise/Filtering curves; presets (Plate/Hall/Room); convolution processing (MeldaProduction MReverbDesigner-style)"),
    # 2026-12-14 surveillance scan
    "SP-181": ("sound.synthesis.image_sounder", "Image-to-Additive-Synthesis — image pixel columns as harmonic amplitude spectra for additive oscillator banks, frame interpolation, RGB→stereo mapping (MeldaProduction MSoundFactory ImageSounder-style)"),
    "SP-182": ("sound.generators.sq1_seq", "2×8 Step Sequencer — transpose, custom scales (4 user), active step skip, step jump, slide/glide, MIDI clock sync, CV/Gate (V/Oct + Hz/V), 8 playback modes (Korg SQ-1 mkII-style)"),
    # 2026-12-17 surveillance scan
    "SP-183": ("sound.effects.spectral_unmasking", "Spectral Unmasking Delay — 32-band STFT overlap analysis between dry signal and delayed repeats, per-band attenuation of competing frequencies in repeats only (PhotonDSP 3D GammaDelay-style)"),
    "SP-184": ("sound.generators.auto_articulations", "Auto Articulations — rule-based articulation suggestion from note context (length/velocity/interval/phrase position), 15 built-in orchestral articulations (Orchestral Tools Eclectic-style)"),
    "SP-185": ("sound.effects.pitch_to_midi", "Pitch-to-MIDI — monophonic YIN autocorrelation pitch detection, adaptive onset/offset segmentation, MIDI note event output (Akai MPC OS 3.11 Pitch-to-MIDI-style)"),
    # 2026-12-21 surveillance scan
    "SP-186": ("sound.effects.multiband_spatial", "5-Band Multiband Spatial Processor — LR8 crossovers (150/400/2000/6000 Hz), per-band pan/Haas delay/detune/width, Advanced Spatial mode (asymmetric nonlinear, comb filtering, early reflections, phase decorrelation), transient-aware spatial reduction (PhotonDSP 3D WideEngine-style)"),
    "SP-187": ("sound.effects.cycle_wavetable", "Time-Domain Cycle Slicer / Wavetable Scanner — zero-crossing cycle extraction from waveforms, per-cycle normalisation, frame-interpolated wavetable scanning with variable scan rate/offset (VirSyn Tera Pro 3.4 Cycles Mode-style)"),
    # 2026-12-24 surveillance scan
    "SP-188": ("sound.effects.panomatrix", "5-Band M/S + Transient/Sustain Matrix Processor — per-band dynamics and saturation with continuous 2D matrix targeting (Mid↔Side × Transient↔Sustain), LR4 crossover, comp/expand, odd/even/both harmonics (Panorama Labs Panomatrix-style)"),
    "SP-189": ("sound.synthesis.struck_bar", "Physically Modeled Struck-Bar / Chime Instrument — inharmonic modal synthesis (free-free bar mode series), material character (metal/wood/glass/synthetic), decay, detune, velocity controls (VirtualRobot Chime-style)"),
    # 2026-12-28 surveillance scan
    "SP-190": ("sound.effects.bleass_spectral_gate", "FFT Spectral Gate — per-frequency threshold gating with manual/auto modes, M/S detection, tilt slope, sharpness, attack/release smoothing, freeze/delta modes, energy compensation (BLEASS Spectral Gate-style)"),
    "SP-191": ("sound.effects.multivoice_chorus", "4-Voice Chorus/Harmonizer — per-voice offset delay + HP/LP filters + 12 selectable effects + ±12 st pitch shift with key/scale harmonization + Vintage Character mode; randomisers; dry/wet (Instant Audio Tetrasonic-style)"),
    "SP-192": ("sound.generators.longform_euclidean", "8-Pattern Long-Form Euclidean Sequencer — Björklund N-pulse/M-step distribution, up to 100 steps/pattern, per-pattern rotation, interlocking polyrhythmic cycles, MIDI export (Chronologies Max-for-Live-style)"),
    # 2026-12-31 surveillance scan
    "SP-193": ("sound.synthesis.coprimia_engine", "Subharmonic Synthesis + Polyrhythmic Sequencing — two oscillators each with /2 & /4 subharmonic divisions (six-tone voice), two 4-step pitch sequencers, four clock dividers (1..16) with OR/XOR pulse logic driving the sequences at independent rates (Trambustissimo COPRIMIA-style)"),
    "SP-194": ("sound.synthesis.super_808", "Analog 808 Drum Voice Synthesis + Per-Step Sequencer — synthesized kick/snare/clap/hat/tom/rimshot/cowbell/cymbal recipes, per-step tuning + velocity, 16-step pattern/scene/fill generator (AudioKit Pro Super 808-style)"),
    "SP-195": ("sound.generators.weather_gen", "Weather-to-Generative-Ambient Mapper — temperature→root pitch/scale, wind→tempo/density/gate, humidity→filter brightness/pad detune, radar→rain-tick probability/accent, deterministic per snapshot (WeatherGen-style)"),
    "SP-196": ("sound.effects.stereo_field_morph", "Stereo-Field Morphing Engine — constant-power per-source pan/level positioning, A/B snapshot field morph with smoothstep easing + per-source animated pan LFO (OSCILL/R L/RRY-style)"),
}


@dataclass
class ComposeResult:
    midi_path: str
    provenance_path: str
    method: str
    voices: list
    bpm: int
    perfect_midi_path: str = ""   # grid-locked twin (humanize=True only)
    phase1_midi_path: str = ""    # raw single-voice draft (compose_nightly emit_phase1)


@dataclass
class ProduceResult:
    wav_path: str
    ogg_path: str = None
    method: str = None
    info: dict = field(default_factory=dict)


def _unit_from_events(events, section_len=None):
    """Build a MusicUnit from MusicEvent list.

    If `section_len` given, the terminal landmark lands exactly at
    section_len (the section's full length in ticks) — this guarantees
    every voice's section unit has the same length (zero-drift gate).
    """
    from structures import MusicUnit
    from structures import MusicEvent as _ME
    unit = MusicUnit()
    for ev in events:
        unit.add_event(ev)
    if section_len is None:
        section_len = max((ev.end_tick for ev in events), default=0)
    unit.add_event(_ME(0, 0, section_len, section_len))
    return unit


def _resolve_instrument(voice_name, instrument_name, voice_idx=0):
    """Return (voice_label, midi_program, channel). Drums → ch9.

    Pitched voices get a UNIQUE channel = their voice index (0,1,2,...). This
    fixes the all-on-channel-0 collision: FluidSynth's full-mix render keeps only
    the LAST program_change on a channel, so every voice used to sound like the
    last instrument (recorder melody lost, tuba near-silent).
    """
    if instrument_name.lower() in ("drum kit", "drums", "percussion"):
        return voice_name, 0, 9
    inst = _instr_by_name(instrument_name)
    return voice_name, inst.midi_program, voice_idx


def _fill_loop_section(composer, voices, chord_roots, num_bars):
    """Fill the single 'Loop' section with per-bar chords (loop mode).

    Progressions cycle I–V–vi–IV; the IV→I plagal return at the seam is the
    loop's harmonic closure. Continuous arpeggio/pad voices run across the
    seam so the restart reads as continuous, not cut. Zero-drift: every voice
    is padded to the exact section boundary by _unit_from_events.
    """
    from structures import MusicEvent
    BAR = 1920
    section_len = num_bars * BAR

    def bar_tones(b):
        root_midi, qual = chord_roots[b % len(chord_roots)]
        third = 3 if qual == "min" else 4
        return [root_midi, root_midi + third, root_midi + 7]

    def _clip(events):
        # clamp any note tail that crosses the section seam so all voices
        # land exactly on section_len (zero-drift invariant).
        for e in events:
            if e.end_tick > section_len:
                e.end_tick = section_len
        return events

    # Lead: 8th-note arpeggio, chord tones per bar (octave up)
    lead_evs = []
    for b in range(num_bars):
        tones = bar_tones(b)
        base = b * BAR
        for e in range(8):
            step = tones[e % 3] + 12
            lead_evs.append(MusicEvent(step, 90, base + e * 240, base + e * 240 + 480))
    composer.fill_voice_section(voices[0][0], "Loop", _unit_from_events(_clip(lead_evs), section_len))

    # Pad: sustained chord per bar
    pad_evs = []
    for b in range(num_bars):
        tones = bar_tones(b)
        base = b * BAR
        for t in tones:
            pad_evs.append(MusicEvent(t, 60, base, base + BAR))
    composer.fill_voice_section(voices[1][0], "Loop", _unit_from_events(_clip(pad_evs), section_len))

    # Bass: root on beats 1 & 3
    bass_evs = []
    for b in range(num_bars):
        root_midi, _ = chord_roots[b % len(chord_roots)]
        base = b * BAR
        bass_evs.append(MusicEvent(root_midi, 95, base, base + 900))
        bass_evs.append(MusicEvent(root_midi, 90, base + 960, base + 960 + 900))
    composer.fill_voice_section(voices[2][0], "Loop", _unit_from_events(_clip(bass_evs), section_len))

    # Arp: 16th-note arpeggio (if 4th voice present)
    if len(voices) > 3:
        arp_evs = []
        for b in range(num_bars):
            tones = bar_tones(b)
            base = b * BAR
            for e in range(16):
                note = tones[e % 3] + 12
                arp_evs.append(MusicEvent(note, 70, base + e * 120, base + e * 120 + 240))
        composer.fill_voice_section(voices[3][0], "Loop", _unit_from_events(_clip(arp_evs), section_len))

    # Drums: kick 1, snare 3, hats 8ths
    if len(voices) > 4 and voices[4][1].lower() in ("drum kit", "drums", "percussion"):
        drum_evs = []
        for b in range(num_bars):
            base = b * BAR
            drum_evs.append(MusicEvent(36, 100, base, base + 120))
            drum_evs.append(MusicEvent(38, 90, base + 960, base + 1080))
            for h in range(8):
                drum_evs.append(MusicEvent(42, 60, base + h * 240, base + h * 240 + 120))
        composer.fill_voice_section(voices[4][0], "Loop", _unit_from_events(_clip(drum_evs), section_len))


def _humanize_seed(seed, style, method, key, bpm, form):
    """Stable humanization seed.

    An explicit ``seed`` wins (so ``compose(..., seed=7)`` is reproducible
    exactly). When ``seed`` is None, derive a deterministic seed from the
    piece identity (style/method/key/bpm/form) so always-on humanization is
    still reproducible run-to-run. Uses hashlib, not Python's per-process
    ``hash()``, so it is stable across interpreter restarts.
    """
    import hashlib
    if seed is not None:
        try:
            return int(seed) & 0x7FFFFFFF
        except (TypeError, ValueError):
            pass
    ident = repr((style, method, key, bpm, form))
    return int(hashlib.md5(ident.encode("utf-8")).hexdigest()[:8], 16)


# per-section method table (P2): style -> {section_name: method_id}. IDs MUST
# resolve via registry_method() (implemented methods only). Opt-in via
# compose(section_methods=SECTION_METHODS["pop"]).
SECTION_METHODS = {
    "pop": {"Intro": "023", "Verse": "002", "Chorus": "040",
            "Bridge": "018", "Outro": "012"},
    "jazz": {"Head": "002", "Solo1": "023", "Solo2": "040"},
}


def _method_raw(mctx, role, method_id, raw_fn, sname, section_idx):
    """Produce (resolved_role, raw_notes) for a method-driven cell.

    ``raw_fn`` (spec-only methods — no registry adapter) wins: it is a callable
    ``raw_fn(ctx, section_name, section_idx, role) -> Sequence[MethodOutput]``.
    Otherwise the registry adapter's ``resolve_role`` + ``generate`` run.
    """
    from workflows.method_contract import registry_method
    if raw_fn is not None:
        return role, list(raw_fn(mctx, sname, section_idx, role))
    method = registry_method(method_id)
    resolved = method.resolve_role(mctx)
    return resolved, method.generate(mctx, resolved)


def _fill_method_cell(composer, vname, sname, ctx, role, method_id,
                      voice_idx, instrument_name, variation=None, section_idx=0,
                      raw_fn=None):
    """Fill one (voice, section) cell from a method, realized through the spine.

    Builds a method CellContext with a role-appropriate register, runs the
    method's ``generate`` (or the injected ``raw_fn`` for a spec-only method),
    and realizes raw notes via ``realize_spine.realize`` (snap -> harmonize ->
    grid-lock -> vary -> zero-drift landmark). 16th-note grid lock so 8th/16th
    method onsets all land on-grid. ``variation`` (a string or spec list)
    enables method/style-dependent variation; the seed is section-offset so
    each section varies differently.
    """
    from workflows.cell_engine import CellContext
    from workflows.method_adapters import ROLE_REGISTER
    from workflows.realize_spine import realize

    reg = ROLE_REGISTER.get(role, (48, 72))
    mctx = CellContext(
        key=ctx.key, pattern=ctx.pattern, chord_tones=ctx.chord_tones,
        register=reg, density=ctx.density, root_midi=ctx.root_midi,
        section_bars=ctx.section_bars, section_len=ctx.section_len,
        bar_ticks=ctx.bar_ticks, seed=ctx.seed, style=ctx.style,
        voice_idx=voice_idx, instrument_name=instrument_name,
        harmony_plan=getattr(ctx, "harmony_plan", None),
        intensity=getattr(ctx, "intensity", None),
        swing=getattr(ctx, "swing", None),
        scale_pcs=getattr(ctx, "scale_pcs", None),
    )
    resolved, raw = _method_raw(mctx, role, method_id, raw_fn, sname, section_idx)
    vseed = ((ctx.seed or 0) * 1009 + section_idx) if variation else None
    unit = realize(raw, mctx, resolved, grid=120, variation=variation,
                   method_id=method_id, variation_seed=vseed)
    composer.fill_voice_section(vname, sname, unit)


def _fill_poly_section(composer, sname, ctx, method_id, role_voice, filled,
                       variation, section_idx):
    """One correlated (poly) method -> N streams -> N pitched voices (P3).

    GENERATION_DIVERSITY_PLAN.md §2b wiring: a method with ``generate_poly``
    (strange attractor 043, flocking 031) emits N CORRELATED streams in one pass
    — its identity is the *correlation between voices*, which the single-voice
    ``generate`` path cannot carry. Here each stream maps to a distinct
    method-driven pitch role (lead/pad/bass/arp, stable order, skipping
    already-filled roles like the harmonizer's pad), is realized into that
    role's register, and fills its voice — turning the poly method into a
    genuinely multi-voice texture instead of collapsing it to one lead.
    """
    from workflows.cell_engine import CellContext as _CC
    from workflows.method_adapters import ROLE_REGISTER
    from workflows.method_contract import registry_method as _reg
    from workflows.realize_spine import realize

    method = _reg(method_id)
    order = [r for r in ("lead", "pad", "bass", "arp") if r in role_voice]
    roles = [r for r in order if r not in filled]
    if not roles:
        return
    streams = method.generate_poly(ctx, roles[0])
    for role, stream in zip(roles, streams):
        vi, vname, inst_name = role_voice[role]
        reg = ROLE_REGISTER.get(role, (48, 72))
        mctx = _CC(
            key=ctx.key, pattern=ctx.pattern, chord_tones=ctx.chord_tones,
            register=reg, density=ctx.density, root_midi=ctx.root_midi,
            section_bars=ctx.section_bars, section_len=ctx.section_len,
            bar_ticks=ctx.bar_ticks, seed=ctx.seed, style=ctx.style,
            voice_idx=vi, instrument_name=inst_name,
            harmony_plan=getattr(ctx, "harmony_plan", None),
            intensity=getattr(ctx, "intensity", None),
            swing=getattr(ctx, "swing", None),
            scale_pcs=getattr(ctx, "scale_pcs", None),
        )
        vseed = ((ctx.seed or 0) * 1009 + section_idx) if variation else None
        unit = realize(stream, mctx, role, grid=120, variation=variation,
                       method_id=method_id, variation_seed=vseed)
        composer.fill_voice_section(vname, sname, unit)
        filled.add(role)


def _role_events(ctx, role, method_id, voice_idx, instrument_name,
                 variation=None, section_idx=0, raw_fn=None):
    """Generate (not fill) the concrete events for one role in a section.

    Mirrors the fill path exactly — ``_fill_method_cell`` for method-driven
    cells, ``style_fillers`` for the legacy filler path — but returns the
    realized ``MusicEvent`` list (pitch>0) instead of writing it into the
    matrix. This is what lets the lead-first harmonisation path (SATB) hand the
    lead to the harmoniser *before* the harmony voice is filled.
    """
    if method_id is not None:
        from workflows.cell_engine import CellContext as _CellContext
        from workflows.method_adapters import ROLE_REGISTER
        from workflows.realize_spine import realize
        reg = ROLE_REGISTER.get(role, (48, 72))
        mctx = _CellContext(
            key=ctx.key, pattern=ctx.pattern, chord_tones=ctx.chord_tones,
            register=reg, density=ctx.density, root_midi=ctx.root_midi,
            section_bars=ctx.section_bars, section_len=ctx.section_len,
            bar_ticks=ctx.bar_ticks, seed=ctx.seed, style=ctx.style,
            voice_idx=voice_idx, instrument_name=instrument_name,
            harmony_plan=getattr(ctx, "harmony_plan", None),
            intensity=getattr(ctx, "intensity", None),
            swing=getattr(ctx, "swing", None),
            scale_pcs=getattr(ctx, "scale_pcs", None),
        )
        resolved, raw = _method_raw(mctx, role, method_id, raw_fn, None, section_idx)
        vseed = ((ctx.seed or 0) * 1009 + section_idx) if variation else None
        unit = realize(raw, mctx, resolved, grid=120, variation=variation,
                       method_id=method_id, variation_seed=vseed)
        return [e for e in unit.events if e.pitch > 0]
    from workflows.style_rhythm import style_fillers
    return style_fillers(getattr(ctx, "style", "") or "")[role](ctx)


def _uniquify_sections(names):
    """Guarantee unique section names (fill_voice_section resolves by
    FIRST-match name, so a repeated form name like Verse..Verse collides onto one
    column). Repeats get a numeric suffix (Verse, Verse2, Verse3). Already-unique
    names pass through unchanged (idempotent, byte-neutral for the common case).
    """
    out = []
    used = set()
    for nm in names:
        cand = nm
        k = 2
        while cand in used:
            cand = f"{nm}{k}"
            k += 1
        used.add(cand)
        out.append(cand)
    return out


def compose(style="pop", method=None, form=None, key="C", bpm=None,
            voices=None, num_bars=32, seed=None, out_dir=None,
            sections=None, loop=False, humanize=True, section_methods=None,
            harmonizer=None, variation=None, intensity=None, swing=None,
            raw_fn=None):
    """Compose a piece through the musicom engine (zero-drift guaranteed).

    Uses the UnitMatrixComposer with the requested voices. If `method` is
    None, picks a default per style. Returns ComposeResult with paths.

    loop=True composes a single seamless loop of `num_bars` (default off —
    multi-section form otherwise). The I–V–vi–IV cycle closes IV→I at the
    seam, and continuous arp/pad voices run across it.

    humanize=True (default) applies always-on, style-derived, seeded
    humanization (timing/velocity/duration imperfection) to every voice
    BEFORE validate()+to_midi(), preserving zero-drift. Pass humanize=False
    for byte-neutral engine tests (golden hashes) or raw/quantized output.

    Note: the UnitMatrixComposer needs actual note material per section.
    This entry point sets up the framework; a composition agent fills the
    cells (via the engine API) and calls to_midi. For a ready-to-run
    example see `examples/compose_demo.py`.

    intensity (RHYTHM_VARIATION_PLAN.md P0, opt-in): None = off (byte-neutral
    flat density, golden hashes pinned). ``"form"`` = derive a per-bar
    intensity arc per section (``rhythm_curve.curve_for_section``) so the
    rhythm layer breathes (subdivision ramp, phrase-boundary fills, section
    drop). A callable ``bar -> float`` is used directly.

    swing (RHYTHM_VARIATION_PLAN.md P2, opt-in): None = off (fixed swing
    constant). ``"form"`` = derive a per-bar swing curve (``rhythm_curve.
    swing_curve``) so swung styles drift straight->swung->straight. A callable
    ``bar -> float`` is used directly. Only affects swing-jazz fillers.
    """
    bpm = bpm or STYLE_REGISTRY.get(style, {}).get("bpm", 120)
    form = form or STYLE_REGISTRY.get(style, {}).get("form", "intro-verse-chorus-bridge-outro")
    from workflows.style_instruments import instrument_palette
    voices = voices or instrument_palette(style) or STYLE_REGISTRY.get(
        style, {}).get("default_voices",
        [("Lead", "Flute"), ("Pad", "Piano"), ("Bass", "Double Bass"),
         ("Arp", "Clarinet"), ("Drums", "Drum Kit")])
    method = method or "001"  # Skeleton-First default

    # Style -> key mode (a native workflow concern, not cron-specific): minor
    # styles (cinematic / metal / trap / latin / ...) default to a MINOR key so
    # harmony resolves aeolian. A bare major key gains the "m" suffix; an
    # already-minor key ("Am") is left alone.
    from rules.harmony import KEY_OFFSET, scale_pcs_for_key, style_mode  # noqa: E402
    if (key and not key.endswith("m") and key in KEY_OFFSET
            and style_mode(style) == "minor"):
        key = key + "m"
    # key-correct scale snap: weak (off-beat) notes snap to the KEY's scale
    # pitch classes, not the C-anchored SCALE_PATTERNS['major'] default. Fixes
    # the off-key snap for non-C keys (F/G/D/Bb + their relative minors).
    _scale_pcs = scale_pcs_for_key(key)

    out_dir = Path(out_dir or f"outputs/{style.title()}/workflow-demo")
    midi_dir = out_dir / "MIDI"
    midi_dir.mkdir(parents=True, exist_ok=True)
    midi_path = midi_dir / f"{style}-{method}.mid"

    composer = UnitMatrixComposer(bpm=bpm, ticks_per_beat=480, beats_per_bar=4)

    # sections per form (default pop: intro/verse/chorus/bridge/outro)
    if loop:
        section_names = ["Loop"]
        bars_per = [num_bars]
    else:
        resolved = form_to_sections(form)
        if resolved is not None:
            section_names, bars_per = resolved
        else:
            section_names = sections or ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
            bars_per = ([4, 8, 8, 4, 4] if len(section_names) == 5
                        else [num_bars // len(section_names)] * len(section_names))
    # F2: unique names + dynamic section count (was hardcoded 5 — 6-section
    # forms IndexError'd and repeated-name forms collided).
    section_names = _uniquify_sections(section_names)
    num_sections = len(section_names)
    composer.create_matrix(num_voices=len(voices), num_sections=num_sections)
    for i, (vname, inst_name) in enumerate(voices):
        label, prog, ch = _resolve_instrument(vname, inst_name, i)
        composer.add_voice(label, program=prog, channel=ch)

    for sname, nbars in zip(section_names, bars_per):
        composer.add_section(sname, bars=nbars)

    # --- fill cells with a real harmonic framework (style- + mode-aware) ----
    # The progression comes from the style's PROGRESSIONS flavor (fallback pop
    # I-V-vi-IV); each degree resolves root+quality in the KEY's mode via
    # degree_chord() — so "cinematic" gets aeolian i-VI-III-VII (minor key),
    # "jazz" gets ii-V-I-vi, instead of a forced I-V-vi-IV for every style.
    from rules.harmony import (PROGRESSIONS, QUALITY_INTERVALS,
                               degree_chord)  # noqa: E402
    _prog_degrees = None
    for _flavor, _degs in PROGRESSIONS.items():
        if _flavor in (style or "").lower():
            _prog_degrees = _degs
            break
    _prog_degrees = list(_prog_degrees or ["I", "V", "vi", "IV"])
    BAR = 1920
    # ---- abstract path: ABS-* method -> subset-network progression --------
    # LAYER_ARCHITECTURE.md: abstract layer designs the harmony as a walk
    # through 12TET subsets (z-relations, tension curve); concrete layer
    # realizes it. When method is ABS-*, run the subset walk and derive the
    # per-section chord tones from the walked patterns instead of the
    # hardcoded I–V–vi–IV.
    _is_abs = str(method).startswith("ABS")
    chord_tones_by_section = []
    if _is_abs and not harmonizer:
        from rules.subset_network import (patterns_from_degrees,
                                          PatternNetwork, standard_patterns,
                                          interval_vector, tension)
        # The abstract->concrete bridge now lives in rules/realize.py instead
        # of being six hardcoded inline lines here. realize_tonal_cluster()
        # is byte-identical to the previous inline formula (pinned by
        # tests/test_realize_bridge.py), so this refactor is provably
        # output-neutral rather than approximately equivalent.
        from rules.realize import realize_tonal_cluster
        rng = __import__("random").Random(seed)
        net_lib = PatternNetwork(standard_patterns())
        # anchor: tonic-major plus its P/L/R-close neighbors for the walk
        anchor_ids = ["maj0", "min9", "maj5", "min2", "dom70", "maj70"]
        anchor_pats = [net_lib.patterns[i] for i in anchor_ids]
        net = PatternNetwork(anchor_pats)
        # tension curve over the sections: rise into chorus, peak bridge,
        # resolve outro (values are tension deltas; walk picks by closeness).
        # Pop's 5-section curve is pinned byte-identical (ABS golden hash);
        # other section counts get a smooth ramp of the same span.
        if len(section_names) == 5:
            curve = [0.0, 0.5, 1.0, 1.5, 0.2]
        else:
            n = max(len(section_names), 2)
            curve = [1.5 * i / (n - 1) for i in range(n)]
        walk = net.walk("maj0", len(section_names), rng=rng,
                        tension_curve=curve, home="maj0")
        # per-section chord tones: pattern subset transposed into a register
        # (root ~48 = C3), plus the root itself for the bass
        chord_tones_by_section = []
        for pid in walk:
            pat = net_lib.patterns[pid]
            chord_tones_by_section.append(realize_tonal_cluster(pat))
        # provenance hook: the walk is embedded in the method string below
        method = f"{method}:subset_walk={','.join(walk)}"
    chord_roots = [degree_chord(d, key) for d in _prog_degrees]
    # --- harmonization method (HARMONIZATION_METHOD_PLAN.md P0) -------------
    # When ``harmonizer`` is set, build a per-bar HarmonyPlan and let the fillers
    # + realize_spine snap to the chord active in each bar (instead of one chord
    # per section). Loop mode keeps its own per-bar cycle (P2 wires it).
    full_plan = None
    if harmonizer and not loop:
        from workflows.harmony_method import harmonizer_plan
        full_plan = harmonizer_plan(
            harmonizer, key, section_names, bars_per, style=style,
            seed=seed if seed is not None else 0)
    # --- harmonization voicing + order (COMPOSITION_SEQUENCE_PLAN P0/P1) ----
    # When a harmoniser is selected, the harmony (pad) voice is voiced by the
    # harmoniser's voice() (not the static pad filler), and the lead/harmony
    # generation order follows the harmoniser's compose_order. lead-first (SATB)
    # composes the lead before the harmony so voice() has a melody to work from.
    harmonizer_obj = None
    harm_order = None
    if harmonizer and not loop and full_plan is not None:
        from workflows.harmony_method import compose_order_for, voice_harmonizer
        harmonizer_obj = voice_harmonizer(harmonizer)
        harm_order = compose_order_for(harmonizer)
    # build per-voice material — role-first cell engine (VOICE_ROLE_WORKFLOW_PLAN.md P0)
    from workflows.cell_engine import CellComposer, CellContext, default_resolve_role
    cell = CellComposer(composer)
    bar_offset = 0
    for s, sname in enumerate(section_names):
        if loop:
            _fill_loop_section(composer, voices, chord_roots, num_bars)
            continue
        section_bars = bars_per[s]
        # find the chord for this section's first bar (framework: hold chord per section)
        if harmonizer and full_plan is not None:
            plan_slice = full_plan.slice(bar_offset, section_bars)
            first = plan_slice.chord_at(0)
            chord_tones = list(first.chord_tones())
            root_midi = first.root_midi
            harmony_plan = plan_slice
        elif _is_abs:
            # abstract path: chord tones come from the walked subset
            chord_tones = chord_tones_by_section[s]
            root_midi = chord_tones[0]
            harmony_plan = None
        else:
            root_midi, qual = chord_roots[s % len(chord_roots)]
            ivs = QUALITY_INTERVALS.get(qual, QUALITY_INTERVALS["maj"])
            chord_tones = [root_midi + i for i in ivs]
            harmony_plan = None
        section_len = section_bars * BAR
        # per-bar rhythm intensity arc (RHYTHM_VARIATION_PLAN.md P0) — opt-in.
        # None = flat legacy fill (byte-neutral). "form" derives a curve from
        # the section's type/bars/index; a callable bar->float is used verbatim.
        intensity_fn = None
        if intensity == "form":
            from workflows.rhythm_curve import curve_for_section
            intensity_fn = curve_for_section(sname, section_bars, s)
        elif callable(intensity):
            intensity_fn = intensity
        swing_fn = None
        if swing == "form":
            from workflows.rhythm_curve import swing_curve
            _sw = swing_curve(section_bars, style=style)
            swing_fn = (lambda sw=_sw: lambda bar: sw[bar] if 0 <= bar < len(sw) else sw[-1])()
        elif callable(swing):
            swing_fn = swing
        ctx = CellContext(
            key=key, pattern="major", chord_tones=tuple(chord_tones),
            register=(0, 127), density=1.0, root_midi=root_midi,
            section_bars=section_bars, section_len=section_len, bar_ticks=BAR,
            seed=seed if seed is not None else 0, style=style,
            harmony_plan=harmony_plan, intensity=intensity_fn, swing=swing_fn,
            scale_pcs=_scale_pcs,
        )
        method_id = (section_methods or {}).get(sname)

        def fill_one(vname, role, vi, inst_name):
            if method_id is not None and role != "rhythm":
                _fill_method_cell(composer, vname, sname, ctx, role, method_id,
                                  vi, inst_name, variation=variation,
                                  section_idx=s, raw_fn=raw_fn)
            else:
                cell.fill_cell(vname, sname, ctx, role)

        # voice-index -> role map (0=lead, 1=pad/harmony, 2=bass, 3=arp, 4=rhythm)
        role_voice = {}
        for vi, (vname, inst_name) in enumerate(voices):
            r = default_resolve_role(vi, inst_name, ctx)
            if r is not None:
                role_voice.setdefault(r, (vi, vname, inst_name))

        # --- harmoniser voicing + order-aware fill (P0/P1) ---
        filled = set()
        if harmonizer_obj is not None and "pad" in role_voice:
            lead_dicts = None
            if harm_order == "lead-first" and "lead" in role_voice:
                vi, vname, inst_name = role_voice["lead"]
                lead_events = _role_events(ctx, "lead", method_id, vi, inst_name,
                                           variation=variation, section_idx=s,
                                           raw_fn=raw_fn)
                composer.fill_voice_section(
                    vname, sname, _unit_from_events(lead_events, section_len))
                filled.add("lead")
                lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                               "start_tick": e.start_tick, "end_tick": e.end_tick}
                              for e in lead_events]
            pvi, pname, pinst = role_voice["pad"]
            plan = ctx.harmony_plan
            if plan is None:  # defensive: no per-bar plan -> single-chord fallback
                from workflows.harmony_plan import HarmonyPlan
                plan = HarmonyPlan.single(tuple(ctx.chord_tones), root_midi=ctx.root_midi)
            harm_events = harmonizer_obj.voice(
                plan, key=key,
                seed=seed if seed is not None else 0, lead=lead_dicts)
            composer.fill_voice_section(
                pname, sname, _unit_from_events(harm_events, section_len))
            filled.add("pad")

        # --- poly method: one correlated generation -> N voices (P3) ---
        if (method_id is not None and raw_fn is None
                and harm_order != "lead-first"):
            from workflows.method_contract import registry_method as _reg_method
            _poly_m = _reg_method(method_id)
            if hasattr(_poly_m, "generate_poly"):
                _fill_poly_section(composer, sname, ctx, method_id, role_voice,
                                   filled, variation, s)

        for vi, (vname, inst_name) in enumerate(voices):
            role = default_resolve_role(vi, inst_name, ctx)
            if role is None or role in filled:
                continue
            fill_one(vname, role, vi, inst_name)
        bar_offset += section_bars

    # --- humanization (style-derived, seeded, zero-drift safe) -------------
    # Dual-version contract (2026-10-17): humanize=True exports BOTH a
    # grid-locked `-perfect` MIDI AND a `-humanized` MIDI, so the listener can
    # A/B the humanization. humanize=False keeps the single-file byte-identical
    # path (pinned by the golden-hash gates).
    humanize_summary = None
    humanize_seed = None
    perfect_midi_path = ""
    if humanize:
        from workflows.humanize import export_dual
        humanize_seed = _humanize_seed(seed, style, method, key, bpm, form)
        hz_instruments = {}
        for vname, inst_name in voices:
            dna = None
            try:
                dna = _instr_by_name(inst_name).humanize_dna
            except Exception:
                dna = None
            hz_instruments[vname] = dna
        base = str(midi_path)
        if base.endswith(".mid"):
            base = base[:-4]
        perfect_midi_path = base + "-perfect.mid"
        humanized_midi_path = base + "-humanized.mid"
        humanize_summary = export_dual(
            composer, perfect_midi_path, humanized_midi_path,
            style=style, seed=humanize_seed, bpm=bpm, instruments=hz_instruments)
        midi_path = humanized_midi_path
    else:
        ok, msg = composer.validate()
        if not ok:
            raise RuntimeError(f"validate() failed: {msg}")
        composer.to_midi(str(midi_path))

    prov_path = write_provenance(
        artifact_path=str(midi_path),
        classification="ai-assisted",
        generator=f"musicom_workflow.compose(style={style}, method={method})",
        sources=[f"style_registry:{style}", f"method:{method}"],
        parameters={
            "bpm": bpm, "form": form, "voices": voices, "seed": seed,
            "humanize": humanize_summary is not None,
            "humanize_seed": humanize_seed,
            "humanize_profiles": humanize_summary,
            "perfect_midi_path": perfect_midi_path or None,
            **({"section_methods": section_methods} if section_methods else {}),
            **({"harmonizer": harmonizer} if harmonizer else {}),
        },
    )
    return ComposeResult(
        midi_path=str(midi_path),
        provenance_path=str(prov_path) if prov_path else "",
        method=method,
        voices=voices,
        bpm=bpm,
        perfect_midi_path=perfect_midi_path,
    )


def _raw_to_event(note, lo, hi, dur=240):
    """Map a RawNote (crude, unquantized) onto a concrete MusicEvent for the
    phase-1 draft. MusicEvent passes through unchanged."""
    from structures import MusicEvent as _ME
    if isinstance(note, _ME):
        return note
    p = lo + note.pitch_index * (hi - lo)     # deliberately unquantized
    onset = int(round(note.onset))
    return _ME(int(round(p)), note.velocity, onset, onset + dur)


def _emit_phase1(result, style, method_id, section_names, bars_per, key, bpm,
                 seed, voices, raw_fn):
    """Emit the raw single-voice phase-1 draft (the two-phase 'compare' artifact).

    Re-runs the method's raw ``generate`` for the LEAD in each section (or the
    injected ``raw_fn`` for a spec-only method), maps RawNote -> unquantized
    MusicEvent, and exports a single-voice MIDI alongside the realized piece.
    Deterministic per seed, so it matches the raw material the spine consumed.
    """
    from structures import MidiInstrument, MusicEvent as _ME, MusicUnit
    from workflows.unitmatrix_composer import UnitMatrixComposer
    from workflows.cell_engine import CellContext
    from workflows.method_adapters import ROLE_REGISTER
    from workflows.method_contract import RawNote, registry_method
    from workflows.rhythm_curve import curve_for_section

    BAR = 1920
    lo, hi = ROLE_REGISTER.get("lead", (60, 84))
    # key-correct tonic triad for the raw-draft attractors (NOT hardcoded C major)
    from rules.harmony import infer_mode, scale_pcs_for_key, tonic_offset
    _root_pc = tonic_offset(key)
    _third = 3 if infer_mode(key) == "minor" else 4
    _root_midi = 60 + _root_pc
    _tones = (_root_midi, _root_midi + _third, _root_midi + 7)
    _pattern = "natural_minor" if infer_mode(key) == "minor" else "major"
    _scale_pcs = scale_pcs_for_key(key)
    # resolve the concrete method once (may raise -> raw_fn path)
    try:
        method_obj = registry_method(method_id)
    except (KeyError, NotImplementedError):
        method_obj = None

    composer = UnitMatrixComposer(bpm=bpm or 120, ticks_per_beat=480,
                                  beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(section_names))
    composer.add_voice("RawDraft", program=MidiInstrument.FLUTE, channel=0)

    for s, (sname, nbars) in enumerate(zip(section_names, bars_per)):
        composer.add_section(sname, bars=nbars)
        section_len = nbars * BAR
        ctx = CellContext(
            key=key, pattern=_pattern, chord_tones=_tones,
            register=(lo, hi), density=1.0, root_midi=_root_midi,
            section_bars=nbars, section_len=section_len, bar_ticks=BAR,
            seed=seed if seed is not None else 0, style=style,
            intensity=curve_for_section(sname, nbars, s),
            scale_pcs=_scale_pcs,
        )
        if raw_fn is not None:
            raw = raw_fn(ctx, sname, s, "lead")
        elif method_obj is not None:
            raw = method_obj.generate(ctx, "lead")
        else:
            raw = []
        events = [_raw_to_event(n, lo, hi) for n in raw]
        events = [e for e in events if e.pitch > 0]
        unit = MusicUnit()
        for e in events:
            unit.add_event(e)
        unit.add_event(_ME(0, 0, section_len, section_len))
        composer.fill_voice_section("RawDraft", sname, unit)

    ok, msg = composer.validate()
    if not ok:
        raise RuntimeError(f"phase-1 zero-drift validation failed: {msg}")
    base = result.midi_path
    if base.endswith(".mid"):
        base = base[:-4]
    for _suf in ("-humanized", "-perfect"):
        if base.endswith(_suf):
            base = base[: -len(_suf)]
            break
    phase1_path = base + "-phase1.mid"
    composer.to_midi(phase1_path)
    write_provenance(
        artifact_path=phase1_path, classification="ai-assisted",
        generator=f"musicom_workflow.compose_nightly(phase=1, method={method_id})",
        sources=[f"method:{method_id}"],
        parameters={"phase": 1, "bpm": bpm, "seed": seed})
    return phase1_path


def _enrich_provenance(prov_path: str, **extra) -> None:
    """Merge ``extra`` keys into an existing provenance JSON (P1 layering)."""
    import json
    import os
    if not prov_path or not os.path.exists(prov_path):
        return
    with open(prov_path, encoding="utf-8") as f:
        record = json.load(f)
    record.setdefault("parameters", {}).update(extra)
    with open(prov_path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)


def compose_nightly(style="pop", method=None, form=None, key="C", bpm=None,
                    voices=None, seed=None, out_dir=None, harmonizer=None,
                    sections=None, raw_fn=None, intensity="form",
                    swing="form", variation="style-per-bar", humanize=True,
                    emit_phase1=True, layers=None):
    """Generic nightly composition — ONE engine entry point for BOTH cron jobs.

    Wraps ``compose()`` and turns ON the rhythm time-axis (intensity arc +
    swing curve + bar-scoped variation) while routing the selected method:

      - concrete method (a registry adapter exists) -> routed uniformly across
        sections via ``section_methods``, realized through the shared spine;
      - spec-only method (no adapter) -> realized through the injected
        ``raw_fn(ctx, section_name, section_idx, role) -> [RawNote]``, the SAME
        spine snaps/harmonizes/variates it.

    Emits the dual-version (perfect + humanized) piece plus (optionally) the
    phase-1 raw single-voice draft. Returns a ``ComposeResult`` with
    ``phase1_midi_path`` set when ``emit_phase1``.

    This replaces the cron jobs' bespoke two-phase fill loops: the cron only
    supplies selection (style/method/form/harmoniser/seed) + the spec-only
    ``raw_fn``; everything else (realize, intensity, swing, variation,
    harmonize, humanize, provenance) is generic.
    """
    from workflows.method_contract import registry_method

    explicit_method = method            # None => caller wants a diverse per-section map
    method = method or "001"
    # resolve key mode (append "m" for minor styles) so _emit_phase1 sees the
    # same mode compose() will; compose() re-applies this idempotently.
    from rules.harmony import KEY_OFFSET, style_mode  # noqa: E402
    if (isinstance(key, str) and key and not key.endswith("m")
            and key in KEY_OFFSET and style_mode(style) == "minor"):
        key = key + "m"
    # resolve the section layout exactly as compose() will
    _form = form or STYLE_REGISTRY.get(
        style, {}).get("form", "intro-verse-chorus-bridge-outro")
    resolved = form_to_sections(_form)
    if resolved is not None:
        section_names, bars_per = resolved
    else:
        section_names = sections or ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
        bars_per = ([4, 8, 8, 4, 4] if len(section_names) == 5
                    else [4] * len(section_names))
    section_names = _uniquify_sections(section_names)

    concrete = True
    try:
        registry_method(method)
    except (KeyError, NotImplementedError):
        concrete = False
    if not concrete and raw_fn is None:
        raise ValueError(
            f"spec-only method {method!r} has no registry adapter — pass "
            f"raw_fn(ctx, section_name, section_idx, role) -> [RawNote]")

    if explicit_method is None:
        # P0 (MULTI_METHOD_VARIATION_PLAN.md): one method per piece is the
        # diversity bottleneck. Pick a family-diverse method per section instead.
        from workflows.method_picker import pick_section_methods
        section_methods = pick_section_methods(section_names, style=style,
                                               seed=seed)
    else:
        section_methods = {sname: method for sname in section_names}

    # P1 layered routing (MULTI_METHOD_VARIATION_PLAN.md): when ``layers``
    # includes "abstract", pick an abstract-layer method via select_chain and
    # let it drive the HARMONY (progression) — decoupled from the per-section
    # concrete methods that realize the melody. ABS-* -> the "abstract"
    # harmoniser (subset walk); a concrete-derived abstract -> "method:<id>".
    abstract_method = None
    if layers and "abstract" in layers and harmonizer is None:
        from workflows.selector import TaskProfile, select_chain
        chain = select_chain(
            TaskProfile(headless=True, determinism=True, style=style,
                        layers_needed=tuple(layers)), per_layer=1)
        abs_sel = chain.get("abstract") or []
        if abs_sel:
            abstract_method = abs_sel[0].method_id
            harmonizer = ("abstract" if str(abstract_method).startswith("ABS")
                          else f"method:{abstract_method}")

    r = compose(
        style=style, method=method, form=_form, key=key, bpm=bpm,
        voices=voices, seed=seed, out_dir=out_dir, sections=section_names,
        section_methods=section_methods, harmonizer=harmonizer,
        variation=variation, intensity=intensity, swing=swing,
        humanize=humanize, raw_fn=raw_fn,
    )

    if abstract_method is not None:
        _enrich_provenance(r.provenance_path,
                           abstract_method=abstract_method,
                           layers=list(layers or ()))

    if emit_phase1:
        try:
            r.phase1_midi_path = _emit_phase1(
                r, style, method, section_names, bars_per, key, bpm, seed,
                voices, raw_fn) or ""
        except Exception:
            # phase-1 is a comparison artifact; never fail the whole piece
            r.phase1_midi_path = ""

    return r


def _midi_to_notes(midi_path, sr=44100):
    """Parse a MIDI file into note dicts {pitch, start, end, velocity, role}.

    Program 33 (or drums ch9) → "bass"; melodic → "lead". Uses mido for
    READING only (analysis) — never for authoring (AGENTS.md rule).
    """
    import mido
    mid = mido.MidiFile(str(midi_path))

    def tick_to_sec(m, tick):
        # tempo map from track 0
        abs_tempos = []
        at = 0
        for msg in m.tracks[0]:
            at += msg.time
            if msg.type == "set_tempo":
                abs_tempos.append((at, msg.tempo))
        if not abs_tempos:
            abs_tempos = [(0, 500000)]
        sec = 0.0
        prev = 0
        cur = abs_tempos[0][1]
        for at, tmp in abs_tempos:
            if tick <= at:
                break
            sec += (at - prev) * cur / m.ticks_per_beat / 1_000_000
            prev = at
            cur = tmp
        sec += (tick - prev) * cur / m.ticks_per_beat / 1_000_000
        return sec

    notes = []
    for ti, track in enumerate(mid.tracks):
        program, channel = 0, 0
        for msg in track:
            if msg.type == "program_change":
                program, channel = msg.program, msg.channel
        abstick = 0
        active = {}
        for msg in track:
            abstick += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                active[msg.note] = (abstick, msg.velocity)
            elif msg.type in ("note_off",) or (msg.type == "note_on" and msg.velocity == 0):
                if msg.note in active:
                    s, vel = active.pop(msg.note)
                    if channel == 9:
                        role = "bass"  # drums → bass role (low)
                    else:
                        role = "bass" if program == 33 else "lead"
                    notes.append({
                        "pitch": msg.note, "velocity": vel,
                        "start": tick_to_sec(mid, s),
                        "end": tick_to_sec(mid, abstick),
                        "role": role, "program": program, "track": ti,
                    })
    notes.sort(key=lambda e: e["start"])
    return notes


def produce(midi_path, method="SP-001", params=None, out_dir=None,
            sr=44100):
    """Produce audio from a MIDI file using a sound production method.

    SP-001 (default): FluidSynth SoundFont render → WAV → OGG.
    Other methods use the shared sound/ modules (see SP_METHODS).
    """
    params = params or {}
    midi_path = str(midi_path)
    out_dir = Path(out_dir or Path(midi_path).parent.parent / "Audio")
    out_dir.mkdir(parents=True, exist_ok=True)
    base = Path(midi_path).stem

    if method == "SP-001":
        return _produce_fluidsynth(midi_path, out_dir, base, sr)

    if method == "SP-011":
        from sound.synthesis.karplus_strong import render_melody_wav
        notes = _midi_to_notes(midi_path)
        wav_path = out_dir / f"{base}-SP011.wav"
        audio, info = render_melody_wav(notes, wav_path, sr=sr, roles=params.get("roles"))
        ogg_path = out_dir / f"{base}-SP011.ogg"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
             "-codec:a", "libopus", "-application", "voip", "-b:a", "48k", str(ogg_path)],
            capture_output=True, text=True)
        info.update({"wav_bytes": wav_path.stat().st_size,
                     "ogg_bytes": ogg_path.stat().st_size if ogg_path.exists() else 0})
        return ProduceResult(wav_path=str(wav_path), ogg_path=str(ogg_path),
                             method=method, info=info)

    if method == "SP-075":
        # Voice-like hybrid: synthesize the "singing" tracks with
        # VoiceLikeInstrument, render the rest with the soundfont.
        # params["voice_instruments"] is a list aligned to the MIDI's
        # note-bearing tracks (voice order); None = use the soundfont.
        from sound.render.hybrid import render_hybrid
        vi = params.get("voice_instruments")
        if vi is None:
            raise ValueError(
                "SP-075 needs params['voice_instruments'] — a list aligned to "
                "the MIDI's note-bearing tracks, e.g. ['talkbox', None, None]. "
                "Voice order is the composer's add_voice() order.")
        wav_path = out_dir / f"{base}-SP075.wav"
        info = render_hybrid(
            midi_path, vi, str(wav_path), sr=sr,
            bpm=params.get("bpm"), vowels=params.get("vowels"),
            voice_gain=params.get("voice_gain", 1.0),
            backing_gain=params.get("backing_gain", 1.0),
            seed=params.get("seed", 0))
        ogg_path = out_dir / f"{base}-SP075.ogg"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
             "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
             str(ogg_path)],
            capture_output=True, text=True)
        info.update({"wav_bytes": wav_path.stat().st_size,
                     "ogg_bytes": ogg_path.stat().st_size if ogg_path.exists() else 0})
        return ProduceResult(wav_path=str(wav_path), ogg_path=str(ogg_path),
                             method=method, info=info)

    if method in SP_METHODS:
        mod_path, desc = SP_METHODS[method]
        mod = _import(mod_path)
        # generic path: if module has a demo/render that accepts notes
        # (see individual modules for their exact API)
        info = {"method": method, "module": mod_path, "description": desc,
                "params": params}
        raise NotImplementedError(
            f"{method} ({desc}) is implemented in {mod_path} but the workflow "
            f"adapter for it is not yet wired. Call the module directly: "
            f"from {mod_path} import ...")

    raise ValueError(f"Unknown production method {method!r}. Available: {sorted(SP_METHODS)}")


def _import(mod_path):
    parts = mod_path.split(".")
    mod = __import__(".".join(parts[:-1]), fromlist=[parts[-1]])
    return getattr(mod, parts[-1]) if len(parts) > 1 else mod


def _produce_fluidsynth(midi_path, out_dir, base, sr):
    """FluidSynth SoundFont render → WAV → OGG (SP-001)."""
    wav_path = out_dir / f"{base}.wav"
    ogg_path = out_dir / f"{base}.ogg"
    from utilities.env import fluidsynth_bin
    sf = discover_soundfont()
    if not sf:
        raise FileNotFoundError("No SoundFont found — install FluidR3_GM.sf2 or TimGM6mb.sf2")
    r = subprocess.run(
        [fluidsynth_bin(), "-ni", "-g", "1.2", "-F", str(wav_path), sf, midi_path],
        capture_output=True, text=True)
    if r.returncode != 0 or not wav_path.exists() or wav_path.stat().st_size < 1000:
        raise RuntimeError(f"fluidsynth failed: {r.stderr[-500:]}")
    r2 = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
         "-codec:a", "libopus", "-application", "voip", "-b:a", "48k", str(ogg_path)],
        capture_output=True, text=True)
    if r2.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
    return ProduceResult(wav_path=str(wav_path), ogg_path=str(ogg_path),
                         method="SP-001",
                         info={"sr": sr, "bytes_wav": wav_path.stat().st_size})


def method_table():
    """Markdown table of composition methods (for docs/)."""
    rows = ["| ID | Method |", "|---|---|"]
    rows += [f"| {k} | {v} |" for k, v in sorted(COMPOSITION_METHODS.items())]
    return "\n".join(rows)


def sp_method_table():
    """Markdown table of sound production methods (for docs/)."""
    rows = ["| ID | Module | Description |", "|---|---|---|"]
    for k, (m, d) in sorted(SP_METHODS.items()):
        rows.append(f"| {k} | `{m}` | {d} |")
    return "\n".join(rows)


def style_table():
    """Markdown table of style templates (for docs/)."""
    rows = ["| Style | BPM | Form | Motion |", "|---|---|---|---|"]
    for k, v in sorted(STYLE_REGISTRY.items()):
        rows.append(f"| {k} | {v['bpm']} | {v['form']} | {v['motion']} |")
    return "\n".join(rows)


if __name__ == "__main__":
    print("=== COMPOSITION METHODS ===")
    print(method_table())
    print()
    print("=== SOUND PRODUCTION METHODS ===")
    print(sp_method_table())
    print()
    print("=== STYLES ===")
    print(style_table())
