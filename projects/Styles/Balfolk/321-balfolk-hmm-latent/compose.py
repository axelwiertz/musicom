# -*- coding: utf-8 -*-
"""321-balfolk-hmm-latent Balfolk via Hidden Markov Model Latent-State Composition.

Nightly composition job (2026-11-30). Selection: style=Balfolk, method=086
Hidden Markov Model Latent-State Composition (HMM-C, CONCRETE layer, Stochastic
paradigm), form=strophic (pick_form("balfolk") -> strophic) = 4x Verse 8 bars =
32 bars.

MUSICAL DNA
  - Key D major (ionian) = pc {D,E,F#,G,A,B,C#} = {2,4,6,7,9,11,1}; tonic D.
  - 118 BPM, 4/4, 480 TPB, BAR=1920, 8th=240, 16th=120.
  - Method 086 HMM-C: the piece is the emission of a hidden Markov chain.
    LATENT STATES = the 7 tonal functions (I..vii) -- a functional harmonic
    grammar encoded in a transition matrix A (state->state = chord progression).
    EMISSIONS = pitch classes (scale degrees) drawn from a per-state emission
    matrix B (chord tones weighted above passing scale degrees). Sample the
    hidden path -> (a) the per-bar progression (the harmony), (b) the emitted
    degree stream (the melody). Baum-Welch/Viterbi are the learned/decode
    generalizations; here we forward-sample the hidden path (the method's
    "composition = sample the hidden chain, then emit" contract).
  - 5-voice Balfolk texture: Fiddle lead (HMM degree stream), String Ensemble
    sustained triadic pad, Double Bass root/fifth walking line, Dulcimer
    arpeggiated chord, Drum Kit dance groove (kick 1&3, rim 2&4, hats).

TWO-PHASE
  Phase 1 (raw): single Fiddle voice, the raw HMM degree walk -- jittered onset
    + chromatic pitch jitter, off-grid, single voice, no harmony; own composer
    + validate().
  Phase 2 (rules): STRICT chord discipline (lead snaps to its own bar's chord
    tone -> in-scale AND in-chord), 16th grid snap, 5-voice texture.
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER (2026-11-23 contract): method-source -- HMM latent states ARE the
tonal-function chain, so the hidden-path progression IS the harmony (the
method:086 reading, the faithful analog of 002 Markov's method-source profile).
select_harmonizer("086") drew "abstract" from the template pool (086 has no
HARMONY_PROFILES entry yet); overridden to method-source for faithfulness.
"""
import json
import os
import sys
import hashlib
import random

import numpy as np

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.pitch_audit import audit_voice
from visualization.grid import write_grid_visualization
from rules.progression import Scale7ChordDegree
from rules.harmony import chord_interval

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    FIDDLE, STRING_ENSEMBLE, DOUBLE_BASS, DULCIMER, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Balfolk"
STYLE = "balfolk"
PROJECT = "321-balfolk-hmm-latent"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 118
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
GRID = 120                          # 16th
EIGHTH = 240
QUARTER = 480

# strophic -> 4 x Verse (8 bars) = 32 bars. Names MUST be unique.
LOGICAL_SECTIONS = [("Verse1", 8), ("Verse2", 8), ("Verse3", 8), ("Verse4", 8)]
TOTAL_BARS = sum(b for _, b in LOGICAL_SECTIONS)   # 32
TOTAL_TICKS = TOTAL_BARS * BAR                     # 61440

KEY_NAME = "D major (ionian)"
TONIC_PC = 2                        # D
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {1,2,4,6,7,9,11}

QUALITY = {1: (0, 4, 7, 11), 2: (0, 3, 7, 10), 3: (0, 3, 7, 10),
           4: (0, 4, 7, 11), 5: (0, 4, 7, 10), 6: (0, 3, 7, 10),
           7: (0, 3, 6, 10)}
DEGREE_NAMES = {1: "Dmaj7", 2: "Em7", 3: "F#m7", 4: "Gmaj7", 5: "A7",
                6: "Bm7", 7: "C#m7b5"}

# deterministic seeds
hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000
raw_seed = 20261130
RNG = random.Random(raw_seed)
NPRNG = np.random.default_rng(raw_seed)

# ---------------------------------------------------------------------------
# Voices + registers
# ---------------------------------------------------------------------------
VOICES = ["Lead", "Pad", "Bass", "Arp", "Drums"]
VOICE_PROGRAMS = [FIDDLE.midi_program, STRING_ENSEMBLE.midi_program,
                  DOUBLE_BASS.midi_program, DULCIMER.midi_program, 0]
VOICE_CHANNELS = [0, 1, 2, 3, 9]

LEAD_BASE = 74                      # D5
LEAD_LO, LEAD_HI = 62, 86           # fiddle sweet upper-mid
PAD_LO, PAD_HI = 48, 76             # string ensemble
BASS_BASE = 38                      # D2
BASS_LO, BASS_HI = 36, 57           # double bass sweet
ARP_LO, ARP_HI = 55, 79             # dulcimer

# ---------------------------------------------------------------------------
# Diatonic helpers (canonical Scale7ChordDegree -- no %7 wrapper)
# ---------------------------------------------------------------------------
def diatonic(deg_index, base=LEAD_BASE):
    return Scale7ChordDegree.get_diatonic_note(base, INTERVALS, deg_index)


def chord_pcs(d):
    root_pc = (TONIC_PC + INTERVALS[d - 1]) % 12
    return sorted({(root_pc + iv) % 12 for iv in QUALITY[d]})


def chord_tones(d, lo=24, hi=96):
    root_pc = (TONIC_PC + INTERVALS[d - 1]) % 12
    out = set()
    for octv in range(-3, 11):
        for iv in QUALITY[d]:
            n = root_pc + 12 * octv + iv
            if lo <= n <= hi:
                out.add(n)
    return sorted(out)


def to_register(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


def voicing(d, lo, hi, n=3):
    """Root-position triad voicing (root, 3rd, 5th) registered to range."""
    root_pc = (TONIC_PC + INTERVALS[d - 1]) % 12
    ivs = QUALITY[d][:n]
    octv = 4
    notes = [root_pc + 12 * octv + iv for iv in ivs]
    while max(notes) > hi:
        notes = [x - 12 for x in notes]
    while min(notes) < lo:
        notes = [x + 12 for x in notes]
    return notes


# ---------------------------------------------------------------------------
# HMM-C: latent states = tonal functions, emissions = scale degrees
# ---------------------------------------------------------------------------
# Transition matrix A (harmonic grammar): row = current degree, entries = (next, weight)
TRANSITION = {
    1: [(5, 3), (6, 2), (4, 2), (2, 1), (3, 1)],   # I  -> V / vi / IV
    2: [(5, 4), (4, 2), (7, 1), (1, 1)],           # ii -> V
    3: [(6, 3), (4, 2), (2, 2), (1, 1)],           # iii -> vi / IV
    4: [(5, 3), (1, 2), (2, 2), (7, 1)],           # IV -> V / I
    5: [(1, 4), (6, 2), (3, 1)],                   # V  -> I
    6: [(4, 3), (2, 2), (5, 2), (1, 1)],           # vi -> IV / ii
    7: [(1, 4), (3, 2), (6, 1)],                   # vii-> I
}


def sample_hidden_path(n_bars, rng):
    """Sample the latent (tonal-function) chain = the per-bar progression."""
    states = [1]
    for _ in range(n_bars - 1):
        nxt, weights = zip(*TRANSITION[states[-1]])
        states.append(rng.choices(nxt, weights=weights)[0])
    # cadence -- close each verse V -> I (bars 7,15,23 -> V; 8,16,24 -> I; end)
    for b in range(n_bars):
        pos = b % 8
        if pos == 6:
            states[b] = 5            # V (dominant) at the penultimate bar
        elif pos == 7:
            states[b] = 1            # I (tonic) at the verse-final bar
    return states


def emission_degree(state_degree, rng):
    """Emit one scale-degree index (0..6) for a latent state, chord-tone weighted."""
    # chord tones of the state's 7th chord (degree indices), plus passing scale degs
    ct = sorted({(state_degree - 1) % 7, (state_degree + 1) % 7,
                 (state_degree + 3) % 7, (state_degree + 5) % 7})
    weights = [4 if idx in ct else 1 for idx in range(7)]
    return rng.choices(range(7), weights=weights)[0]


# rhythm gate: balfolk dance 8th flow (6 hits / bar)
GATE = [1, 1, 0, 1, 1, 1, 0, 1]
N_SLOTS = TOTAL_BARS * 8            # 256 eighth slots
HIT_SLOTS = [s for s in range(N_SLOTS) if GATE[s % 8] == 1]
N_HITS = len(HIT_SLOTS)             # 192

# The hidden path (per-bar progression) + emitted degree stream
HIDDEN_PATH = sample_hidden_path(TOTAL_BARS, RNG)
DEGREES = HIDDEN_PATH               # the per-bar chord degrees
EMITTED = [emission_degree(DEGREES[s // 8], RNG) for s in HIT_SLOTS]
assert len(EMITTED) == N_HITS


# ---------------------------------------------------------------------------
# Phase 1: raw HMM walk (single voice, jittered, off-grid)
# ---------------------------------------------------------------------------
def build_raw_lead():
    raw = []
    for idx, slot in enumerate(HIT_SLOTS):
        degree = EMITTED[idx]
        onset = slot * EIGHTH + RNG.randint(-60, 60)
        p = float(diatonic(degree, LEAD_BASE)) + float(RNG.choice([-1, 0, 0, 1]))
        vel = int(RNG.randint(70, 100))
        raw.append({"pitch": p, "start": max(0, onset), "dur": EIGHTH,
                    "vel": vel, "slot": slot, "degree": degree})
    raw.sort(key=lambda e: (e["start"], e["pitch"]))
    return raw


def rel_events(abs_events, s_start, s_len):
    out = []
    for e in abs_events:
        s = e.start_tick - s_start
        en = e.end_tick - s_start
        if en <= 0 or s >= s_len:
            continue
        s = max(0, s)
        en = min(s_len, en)
        if en <= s:
            en = min(s_len, s + GRID)
        out.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=s, end_tick=en))
    out.sort(key=lambda e: e.start_tick)
    out.append(MusicEvent(pitch=0, volume=0,
                          start_tick=max(0, s_len - 10), end_tick=s_len))
    return out


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(LOGICAL_SECTIONS))
    comp.add_voice("RawFiddle", program=FIDDLE.midi_program, channel=0)
    for name, bars in LOGICAL_SECTIONS:
        comp.add_section(name, bars=bars)

    acc = 0
    for name, bars in LOGICAL_SECTIONS:
        s_start = acc * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            p = int(round(e["pitch"]))
            p = max(36, min(96, p))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=int(round(e["start"])),
                                  end_tick=int(round(e["start"] + e["dur"]))))
        seg.sort(key=lambda e: e.start_tick)
        comp.fill_voice_section("RawFiddle", name,
                                MusicUnit(events=rel_events(seg, s_start, s_ticks)))
        acc += bars
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 builders (STRICT chord discipline)
# ---------------------------------------------------------------------------
def snap_grid(t, grid=GRID):
    return int(round(t / float(grid)) * grid)


def build_lead():
    """Fiddle: HMM degree stream, each onset snapped to nearest chord tone of
    its own bar (STRICT), 16th-grid locked."""
    events = []
    for idx, slot in enumerate(HIT_SLOTS):
        degree = EMITTED[idx]
        bar = slot // 8
        d = DEGREES[bar]
        ct = chord_tones(d, LEAD_LO, LEAD_HI)
        raw_note = to_register(diatonic(degree, LEAD_BASE), LEAD_LO, LEAD_HI)
        p = min(ct, key=lambda t: abs(t - raw_note))
        onset = snap_grid(slot * EIGHTH)
        onset = max(0, min(TOTAL_TICKS - GRID, onset))
        vel = 80 + (idx % 3) * 7
        events.append(MusicEvent(pitch=p, volume=vel, start_tick=onset,
                                 end_tick=min(TOTAL_TICKS, onset + 200)))
    return events


def build_pad():
    """String ensemble: sustained whole-bar triad pad (root position)."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        v = voicing(d, PAD_LO, PAD_HI, 3)
        t0 = bar * BAR
        for n in v:
            events.append(MusicEvent(pitch=n, volume=52, start_tick=t0,
                                     end_tick=t0 + 1700))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_bass():
    """Double bass folk line: root (1) -> fifth (3) -> approach to next root."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        ct = chord_tones(d, BASS_LO, BASS_HI)
        root = to_register(diatonic(d - 1, BASS_BASE), BASS_LO, BASS_HI)
        fifth_iv = chord_interval(d, 2)   # 7 = perfect 5th, 6 = dim 5th (vii)
        fifth = to_register(root + fifth_iv, BASS_LO, BASS_HI)
        next_d = DEGREES[(bar + 1) % TOTAL_BARS]
        next_root = to_register(diatonic(next_d - 1, BASS_BASE), BASS_LO, BASS_HI)
        approach = min(ct, key=lambda t: abs(t - (next_root - 2)))
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=84, start_tick=t0,
                                 end_tick=t0 + 800))
        events.append(MusicEvent(pitch=fifth, volume=72, start_tick=t0 + 960,
                                 end_tick=t0 + 1700))
        events.append(MusicEvent(pitch=approach, volume=60,
                                 start_tick=t0 + 1680, end_tick=t0 + 1860))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_arp():
    """Dulcimer: rolled 8th arpeggio over the bar's chord (root-3rd-5th-octave)."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        v = voicing(d, ARP_LO, ARP_HI, 3)
        v = sorted(v)
        t0 = bar * BAR
        seq = [v[0], v[1], v[2], v[0] + 12, v[2], v[1]]
        for i, n in enumerate(seq):
            t = t0 + i * 240
            events.append(MusicEvent(pitch=n, volume=64, start_tick=t,
                                     end_tick=t + 200))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_drums():
    """Balfolk dance groove: kick 1&3, rim/cross-stick 2&4, off-beat hats."""
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        events.append(MusicEvent(pitch=36, volume=80, start_tick=t0,
                                 end_tick=t0 + 60))
        events.append(MusicEvent(pitch=37, volume=58, start_tick=t0 + 480,
                                 end_tick=t0 + 540))
        events.append(MusicEvent(pitch=36, volume=72, start_tick=t0 + 960,
                                 end_tick=t0 + 1020))
        events.append(MusicEvent(pitch=37, volume=58, start_tick=t0 + 1440,
                                 end_tick=t0 + 1500))
        for off in (240, 720, 1200, 1680):
            events.append(MusicEvent(pitch=42, volume=48, start_tick=t0 + off,
                                     end_tick=t0 + off + 40))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_phase2(vmap, sections_spec):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(sections_spec))
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        comp.add_voice(name, program=prog, channel=ch)
    for name, bars in sections_spec:
        comp.add_section(name, bars=bars)

    acc = 0
    for name, bars in sections_spec:
        s_start = acc * BAR
        s_ticks = bars * BAR
        for vname, all_ev in vmap.items():
            seg = [e for e in all_ev if s_start <= e.start_tick < s_start + s_ticks]
            comp.fill_voice_section(vname, name,
                                    MusicUnit(events=rel_events(seg, s_start, s_ticks)))
        acc += bars
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Audits
# ---------------------------------------------------------------------------
def count_offgrid(events, grid=GRID):
    off = sum(1 for e in events if e.pitch > 0 and e.start_tick % grid != 0)
    return off, sum(1 for e in events if e.pitch > 0)


def count_violations(events):
    scale = chord = 0
    for e in events:
        if e.pitch <= 0:
            continue
        pc = e.pitch % 12
        bar = min(TOTAL_BARS - 1, e.start_tick // BAR)
        if pc not in KEY_PCS:
            scale += 1
        if pc not in chord_pcs(DEGREES[bar]):
            chord += 1
    return scale, chord


CHORD_PCS_BY_BAR = {b: chord_pcs(DEGREES[b]) for b in range(TOTAL_BARS)}


def tiered_audit(events):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                       strong_grid=(0, 960), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    # ---- Phase 1 raw draft -------------------------------------------------
    raw_events = build_raw_lead()
    print("Phase-1 raw lead events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 321 (phase=1 raw, method 086 HMM-C)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": "strophic (4x8 = 32 bars)", "style": STYLE,
                    "method": "086 HMM-C (hidden Markov chain over tonal functions)",
                    "hidden_states": len(set(DEGREES)),
                    "emitted_degrees": len(EMITTED)},
        notes="Raw HMM latent-state degree walk, off-grid, float pitch + "
              "chromatic jitter, single voice, pre-rules.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawFiddle"], bpm=BPM)

    # ---- Phase 2 rules post-process (5 voices) -----------------------------
    vmap = {"Lead": build_lead(), "Pad": build_pad(), "Bass": build_bass(),
            "Arp": build_arp(), "Drums": build_drums()}

    phase2 = build_phase2(vmap, [(f"Bar{b + 1}", 1) for b in range(TOTAL_BARS)])

    # ---- STRICT discipline audit on pitched voices -------------------------
    pitched = vmap["Lead"] + vmap["Pad"] + vmap["Bass"] + vmap["Arp"]
    off, tot = count_offgrid(pitched)
    scale_v, chord_v = count_violations(pitched)
    print(f"Perfect-layer off-grid (pitched): {off}/{tot}")
    print(f"STRICT scale violations: {scale_v}  chord violations: {chord_v}")
    assert off == 0, f"perfect layer has {off} off-grid onsets"
    assert scale_v == 0, f"scale violations: {scale_v}"
    assert chord_v == 0, f"chord violations: {chord_v}"

    # ---- tiered audit_voice per pitched voice -------------------------------
    tiered = {}
    for vname in ("Lead", "Pad", "Bass", "Arp"):
        r = tiered_audit(vmap[vname])
        tiered[vname] = {
            "audible": r.audible,
            "strong_ok": r.strong_ok,
            "weak_in_scale": r.weak_in_scale,
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
            "passes": r.passes,
        }
        assert r.passes, f"tiered audit failed for {vname}: {r.summary()}"
        print(f"  {vname}: {r.summary()}")

    write_grid_visualization(
        phase2.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
        voice_names=VOICES, bpm=BPM)

    # ---- dual-version export (perfect + humanized) -------------------------
    hz_instruments = {
        "Lead": FIDDLE.humanize_dna,
        "Pad": STRING_ENSEMBLE.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
        "Arp": DULCIMER.humanize_dna,
        "Drums": DRUM_KIT.humanize_dna,
    }
    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")
    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    # ---- provenance sidecars ------------------------------------------------
    prov_params = {
        "bpm": BPM, "key": "D", "mode": "ionian", "style": STYLE,
        "form": "strophic (4x8 = 32 bars)", "bars": TOTAL_BARS,
        "method": "086 HMM-C", "layer": "concrete", "paradigm": "Stochastic",
        "harmonizer": "method:086 (HMM latent-state tonal-function chain)",
        "progression": [DEGREE_NAMES[d] for d in DEGREES],
        "transition_weights": {str(k): v for k, v in TRANSITION.items()},
        "hidden_path": DEGREES,
        "emitted_degrees": EMITTED,
        "gate": GATE,
        "voices": [[v, n, o.midi_program] for v, n, o in [
            ("Lead", "Fiddle", FIDDLE), ("Pad", "String Ensemble", STRING_ENSEMBLE),
            ("Bass", "Double Bass", DOUBLE_BASS), ("Arp", "Dulcimer", DULCIMER),
            ("Drums", "Drum Kit", DRUM_KIT)]],
        "humanize_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
    }
    write_provenance(
        perfect_path, AI_ASSISTED,
        "musicom composition 321 (phase=2 strict chord discipline) (method 086 HMM-C)",
        sources=[phase1_mid],
        parameters=dict(prov_params, phase=2, version="perfect",
                        off_grid=0, scale_violations=0, chord_violations=0),
        notes="Grid-locked perfect layer (32-bar balfolk, 5 voices).")
    write_provenance(
        humanized_path, AI_ASSISTED,
        "musicom composition 321 (phase=2 + humanization) (method 086 HMM-C)",
        sources=[perfect_path],
        parameters=dict(prov_params, phase=2, version="humanized",
                        humanize_seed=hz_seed,
                        humanize_stats={k: {kk: (float(vv) if isinstance(vv, float) else vv)
                                            for kk, vv in v.items() if kk != "profile"}
                                        for k, v in hz.items()}),
        notes="Humanized layer (style balfolk + per-instrument DNA).")

    for p in (phase1_mid, perfect_path, humanized_path):
        assert os.path.getsize(p) > 40, f"empty/corrupt: {p}"

    # ---- root provenance.json ----------------------------------------------
    root_prov = dict(prov_params)
    root_prov.update({
        "project": PROJECT, "genre": GENRE, "key_name": KEY_NAME,
        "tonic_pc": TONIC_PC, "key_pcs": KEY_PCS,
        "bars": TOTAL_BARS, "ticks": TOTAL_TICKS,
        "progression_names": [DEGREE_NAMES[d] for d in DEGREES],
        "tiered_audit": tiered,
        "hz_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
        "generator": "musicom composition agent (nightly) 2026-11-30",
        "classification": "ai-assisted",
    })
    with open(os.path.join(BASE, "provenance.json"), "w") as f:
        json.dump(root_prov, f, indent=2, default=str)

    # ---- summary -------------------------------------------------------------
    summary = {
        "style": STYLE, "genre": GENRE, "project": PROJECT,
        "method": "086 HMM-C", "layer": "concrete", "form": "strophic",
        "key": KEY_NAME, "bpm": BPM, "bars": TOTAL_BARS,
        "progression": [DEGREE_NAMES[d] for d in DEGREES],
        "raw_events": len(raw_events),
        "phase1_path": phase1_mid, "perfect_path": perfect_path,
        "humanized_path": humanized_path,
        "off_grid": off, "scale_violations": scale_v, "chord_violations": chord_v,
        "tiered_audit": tiered,
        "hz_seed": hz_seed,
        "hz": {k: {kk: vv for kk, vv in v.items() if kk != "profile"}
               for k, v in hz.items()},
    }
    print("COMPOSE_OK")
    print(json.dumps(summary, indent=2, default=str))
    with open(os.path.join(ANALYSIS_DIR, "compose_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, default=str)

    print("LEAD:", len(vmap["Lead"]), "PAD:", len(vmap["Pad"]),
          "BASS:", len(vmap["Bass"]), "ARP:", len(vmap["Arp"]),
          "DRUMS:", len(vmap["Drums"]))


if __name__ == "__main__":
    main()
