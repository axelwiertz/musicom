# -*- coding: utf-8 -*-
"""327-trap-s4-state-space — Trap via Structured State-Space Sequence (S4SC).

Nightly composition job (2026-12-04). Selection (seeded 2026120423):
style=Trap, method=060 Structured State-Space Sequence Composition (S4SC,
CONCRETE layer, AI-Driven paradigm), form=intro-verse-chorus-bridge-outro
(4+8+8+4+4 = 28 bars), harmoniser=abstract (template source, ABS-002 subset
walk), compose_order=harmony-first, key=D minor (aeolian), 155 BPM.

MUSICAL DNA
  - Key D natural minor (aeolian) = pc {C,D,E,F,G,A,Bb} = {0,2,4,5,7,9,10};
    tonic D=2. The abstract harmoniser's subset walk stays inside the
    white-key hexatonic {0,2,4,5,7,9} union (a strict subset of D minor), so
    every voiced note is in-scale AND in-chord by construction.
  - 155 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 060 S4SC: a selective state-space model (Mamba/HiPPO lineage). A
    4-dim latent state h evolves under h <- exp(delta*A) h + delta*B*x with
    input-selective gates (delta=softplus, B=input-projection) and a fixed
    readout C. Output y=C.h is a smooth long-range-memory contour -> mapped to
    a scale-degree walker + state-energy register. Selective GATES decide what
    persists vs decays (chord function/motif memory), giving structured (not
    white-noise) sequences.
  - 5-voice Trap texture: LEAD_1_SQUARE lead (S4SC contour, 8th pulse);
    SYNTH_BASS_1 808 bass (deep root, half-time); POLYSYNTH_PAD harmony (the
    abstract harmoniser's register-spread subset block — voiced by
    voice_harmonizer(), NOT a hand-rolled pad); LEAD_2_SAWTOOTH arp (fast
    chord-tone riff); DRUM_KIT (kick/snare/hats, channel 9).

TWO-PHASE
  Phase 1 (raw): single square lead, float off-grid onsets + chromatic
    micro-jitter + state-energy register drift, one voice, no harmony.
  Phase 2 (rules): lead/arp/bass snap to each bar's subset chord tone
    (in-scale AND in-chord), 8th-grid snap, 5-voice texture; harmony/pad voice
    filled from the abstract harmoniser's voice() (register-spread subset
    block).
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER (2026-11-23 + 2026-12-04 contract): select_harmonizer("060", rng)
(after pick_form) -> "abstract" (060 has no harmonic phase-1 reading -> method
source dropped, template harmoniser drawn). abstract plan = ABS-002 subset walk
(PatternNetwork over anchor maj0/min9/maj5/min2/dom70/maj70); voice() =
register-spread subset block (root in bass octave, upper tones spread 60-84).
Source = template. compose_order = harmony-first.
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
from workflows.musicom_workflow import pick_form, form_to_sections
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, compose_order_for, voice_harmonizer)
from visualization.grid import write_grid_visualization

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    LEAD_1_SQUARE, LEAD_2_SAWTOOTH, SYNTH_BASS_1, POLYSYNTH_PAD, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Trap"
STYLE = "trap"
PROJECT = "327-trap-s4-state-space"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 155
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid; snapped to 240 so 0 off)

KEY_NAME = "D minor (aeolian)"
TONIC_PC = 2                        # D
INTERVALS = [0, 2, 3, 5, 7, 8, 10]  # aeolian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {0,2,4,5,7,9,10}

PC_NAME = {0: "C", 1: "Db", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "Gb",
           7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B"}

# deterministic seed
raw_seed = 2026120423
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> intro-verse-chorus-bridge-outro
_sections_built = form_to_sections(FORM)           # (names, bars_per)
SECTIONS = list(zip(_sections_built[0], _sections_built[1]))
TOTAL_BARS = sum(b for _, b in SECTIONS)           # 28
TOTAL_TICKS = TOTAL_BARS * BAR                     # 53760

_HARM = select_harmonizer("060", RNG)              # -> abstract
_ORDER = compose_order_for(_HARM)                  # -> harmony-first
HVOICE = voice_harmonizer(_HARM)                   # AbstractHarmonizer instance

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

_full_plan = harmonizer_plan(_HARM, "D",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style=STYLE, seed=raw_seed)
PLAN_CHORDS = list(_full_plan.chords)              # 28 Chord objects (subset tones)


def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])


def chord_tones_abs(bar):
    """Absolute chord tones for a bar (explicit subset tones from the walk)."""
    return sorted(PLAN_CHORDS[bar].chord_tones())


def chord_pcs(bar):
    return sorted({t % 12 for t in PLAN_CHORDS[bar].chord_tones()})


def chord_tones(bar, lo, hi):
    out = set()
    for octv in range(-3, 11):
        for t in chord_tones_abs(bar):
            n = t + 12 * octv
            if lo <= n <= hi:
                out.add(n)
    if not out:
        root = PLAN_CHORDS[bar].root_midi
        while root < lo:
            root += 12
        while root > hi:
            root -= 12
        out.add(root)
    return sorted(out)


def to_register(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


def section_for_bar(bar):
    acc = 0
    for name, bars in SECTIONS:
        if bar < acc + bars:
            return name
        acc += bars
    return SECTIONS[-1][0]


# ---------------------------------------------------------------------------
# Voices + instruments (registry)
# ---------------------------------------------------------------------------
LEAD_TONIC = 67                    # G4 start for the square lead
LEAD_LO, LEAD_HI = 60, 86          # square lead register
BASS_LO, BASS_HI = 28, 50          # deep 808
ARP_LO, ARP_HI = 60, 88            # sawtooth arp
VOICES = ["Lead", "Pad", "Bass", "Arp", "Drums"]
VOICE_PROGRAMS = [LEAD_1_SQUARE.midi_program, POLYSYNTH_PAD.midi_program,
                  SYNTH_BASS_1.midi_program, LEAD_2_SAWTOOTH.midi_program,
                  DRUM_KIT.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3, 9]   # drums on channel 9


# ---------------------------------------------------------------------------
# Phase 1 RAW CONTENT: S4SC selective state-space contour, off-grid
# ---------------------------------------------------------------------------
def s4sc_trajectory(seed, n_steps, d=4):
    """Structured State-Space Sequence: selective-gated latent recurrence.

    h <- exp(delta*A)*h + delta*B*x ; y = C.h.  delta (softplus) is the
    selective discretization gate, B the input projection — both input-driven,
    so the model chooses what to forget/persist (long-range structure), unlike
    a white random walk.  Returns the scalar readout sequence y.
    """
    rng = np.random.default_rng(seed)
    A = np.array([-0.30, -0.70, -1.10, -1.60])   # HiPPO-like decay spectrum
    h = rng.normal(0.0, 0.25, d)                 # initial latent state
    C = rng.normal(0.0, 1.0, d)                  # fixed readout
    wB = rng.normal(0.0, 0.8, d)                 # input projection weight
    ys = []
    for _ in range(n_steps):
        x = rng.normal(0.0, 1.0)
        delta = float(np.log1p(np.exp(-0.4 + x)))   # softplus (selective step)
        B = wB * x
        Abar = np.exp(delta * A)                    # discretized decay
        h = Abar * h + delta * B                    # state recursion
        ys.append(float(np.dot(C, h)))
    return ys


def raw_events_for_section(si):
    sname, sbars = SECTIONS[si]
    s_start = section_start_bars(si) * BAR
    s_len = sbars * BAR
    n_steps = 20 + si * 4                        # denser as the piece builds
    ys = s4sc_trajectory(raw_seed + 13 * si + 7, n_steps)
    out = []
    degrees = [0, 2, 4, 5, 7, 9, 10]             # D minor pc set
    walker = 2
    for k, y in enumerate(ys):
        idx = int(round((np.tanh(y) + 1.0) / 2.0 * 6))
        idx = max(0, min(6, idx))
        walker = (walker + (idx - 3) // 2) % 7
        deg = degrees[(walker + idx) % 7]
        reg = max(-1, min(2, int(abs(y) * 2)))
        pitch = float(LEAD_TONIC + (deg - LEAD_TONIC % 12) + reg * 12)
        pitch += float(RNG.choice([-1, 0, 0, 0, 1]))
        pitch = max(40.0, min(100.0, pitch))
        frac = (k + 0.5) / float(n_steps)          # float onset (off-grid)
        onset = s_start + frac * s_len
        vel = int(min(127, 48 + 6 * min(3, int(abs(y) * 3))))
        out.append({"pitch": pitch, "start": onset, "vel": vel,
                    "bar": s_start // BAR + int(frac * sbars), "section": sname})
    out.sort(key=lambda e: (e["start"], e["pitch"]))
    return out


def build_raw_content():
    raw = []
    for si in range(len(SECTIONS)):
        raw.extend(raw_events_for_section(si))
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
            en = min(s_len, s + EIGHTH)
        out.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=s, end_tick=en))
    out.sort(key=lambda e: e.start_tick)
    out.append(MusicEvent(pitch=0, volume=0,
                          start_tick=max(0, s_len - 10), end_tick=s_len))
    return out


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawS4SC", program=LEAD_1_SQUARE.midi_program, channel=0)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            p = int(round(e["pitch"]))
            p = max(40, min(100, p))
            s = int(round(e["start"]))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=s, end_tick=s + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        comp.fill_voice_section("RawS4SC", name,
                                MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 TRAP RULES (strict subset-chord discipline + 8th-grid pulse)
# ---------------------------------------------------------------------------
def snap_grid(t, grid=EIGHTH):
    return int(round(t / float(grid)) * grid)


def build_lead(raw_events):
    """Square lead: S4SC contour -> subset chord-tone snap, 8th-grid pulse."""
    events = []
    seen = set()
    for e in raw_events:
        bar = min(TOTAL_BARS - 1, e["bar"])
        ct = chord_tones(bar, LEAD_LO, LEAD_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e["pitch"]))
        onset = snap_grid(int(e["start"]))
        onset = min(onset, (bar + 1) * BAR - EIGHTH)
        if onset in seen:
            continue
        seen.add(onset)
        end = min((bar + 1) * BAR, onset + EIGHTH)
        events.append(MusicEvent(pitch=p, volume=e["vel"], start_tick=onset,
                                 end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_pad():
    """Harmony/pad voice — voiced by the ABSTRACT harmoniser (register-spread
    subset block), NOT a hand-rolled pad. This is the 2026-12-04 voice() wiring."""
    harm_events = HVOICE.voice(_full_plan, key="D", seed=raw_seed)
    return sorted(harm_events, key=lambda e: (e.start_tick, e.pitch))


def build_bass():
    """808 bass: deep root on the half-time trap pattern (beats 1 & 3), with an
    octave pop on the 'and' of 2. Root is always a subset chord tone -> in-chord."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)      # deep sub
        octv = to_register(c.root_midi, BASS_LO, BASS_HI)           # octave up
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=72, start_tick=t0,
                                 end_tick=t0 + QUARTER))
        events.append(MusicEvent(pitch=octv, volume=60, start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + EIGHTH))
        events.append(MusicEvent(pitch=root, volume=68,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + QUARTER))
        events.append(MusicEvent(pitch=octv, volume=52,
                                 start_tick=t0 + 3 * QUARTER + EIGHTH,
                                 end_tick=t0 + 4 * QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_arp():
    """Sawtooth arp: fast descending 8th-note riff over the subset chord tones."""
    events = []
    for bar in range(TOTAL_BARS):
        ct = chord_tones(bar, ARP_LO, ARP_HI)
        if len(ct) < 3:
            continue
        t0 = bar * BAR
        seq = [ct[-1], ct[len(ct) // 2], ct[0]]
        for i in range(4):
            p = seq[i % 3]
            events.append(MusicEvent(pitch=p, volume=46,
                                     start_tick=t0 + i * EIGHTH,
                                     end_tick=t0 + i * EIGHTH + EIGHTH))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_drums():
    """Trap kit (channel 9): kick on 1 & the 'and' of 2, half-time snare on 3,
    rolling 8th-note hats. All onsets on the 8th grid."""
    KICK, SNARE, CHAT, OHAT = 36, 38, 42, 46
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        events.append(MusicEvent(pitch=KICK, volume=100, start_tick=t0,
                                 end_tick=t0 + SIXTEENTH))
        events.append(MusicEvent(pitch=KICK, volume=88, start_tick=t0 + QUARTER + EIGHTH,
                                 end_tick=t0 + QUARTER + EIGHTH + SIXTEENTH))
        events.append(MusicEvent(pitch=SNARE, volume=92, start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + SIXTEENTH))
        for i in range(8):
            events.append(MusicEvent(pitch=CHAT, volume=64 if i % 2 else 58,
                                     start_tick=t0 + i * EIGHTH,
                                     end_tick=t0 + i * EIGHTH + SIXTEENTH))
        events.append(MusicEvent(pitch=OHAT, volume=60, start_tick=t0 + 3 * QUARTER + EIGHTH,
                                 end_tick=t0 + 3 * QUARTER + EIGHTH + SIXTEENTH))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        comp.add_voice(name, program=prog, channel=ch)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        for vname, all_ev in vmap.items():
            seg = [e for e in all_ev if s_start <= e.start_tick < s_start + s_ticks]
            comp.fill_voice_section(vname, name,
                                    MusicUnit(events=rel_events(seg, s_start, s_ticks)))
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


CHORD_PCS_BY_BAR = {b: chord_pcs(b) for b in range(TOTAL_BARS)}


def tiered_audit(events):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                       strong_grid=(0,), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    raw_events = build_raw_content()
    print("Phase-1 raw S4SC events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 327 (phase=1 raw content, method 060 S4SC)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM + " " + str([b for _, b in SECTIONS]),
                    "style": STYLE, "method": "060 S4SC (state-space)"},
        notes="Raw selective state-space contour (latent recurrence -> readout) "
              "-> single square lead, float off-grid onsets + chromatic jitter.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawS4SC"], bpm=BPM)

    # ---- Phase 2 trap rules (5 voices, harmony voiced by harmoniser) -------
    vmap = {"Lead": build_lead(raw_events), "Pad": build_pad(),
            "Bass": build_bass(), "Arp": build_arp(), "Drums": build_drums()}
    phase2 = build_phase2(vmap)

    pitched = (vmap["Lead"] + vmap["Pad"] + vmap["Bass"] + vmap["Arp"])
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"

    tiered = {}
    for vname in ["Lead", "Pad", "Bass", "Arp"]:
        r = tiered_audit(vmap[vname])
        tiered[vname] = {
            "audible": r.audible, "strong_ok": r.strong_ok,
            "weak_in_scale": r.weak_in_scale,
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations, "passes": r.passes,
        }
        assert r.passes, f"tiered audit failed for {vname}: {r.summary()}"
        print(f"  {vname}: {r.summary()}")

    write_grid_visualization(
        phase2.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
        voice_names=VOICES, bpm=BPM)

    # ---- dual-version export (perfect + humanized) -------------------------
    hz_instruments = {
        "Lead": LEAD_1_SQUARE.humanize_dna,
        "Pad": POLYSYNTH_PAD.humanize_dna,
        "Bass": SYNTH_BASS_1.humanize_dna,
        "Arp": LEAD_2_SAWTOOTH.humanize_dna,
        "Drums": DRUM_KIT.humanize_dna,
    }
    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")
    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    def _hz_stats():
        out = {}
        for k, v in hz.items():
            out[k] = {kk: (float(vv) if isinstance(vv, (int, float)) else vv)
                      for kk, vv in v.items() if kk != "profile"}
        return out

    chord_names = []
    for b in range(TOTAL_BARS):
        c = PLAN_CHORDS[b]
        chord_names.append("{" + ",".join(PC_NAME[t % 12] for t in c.chord_tones()) + "}")

    prov_params = {
        "bpm": BPM, "key": "D", "mode": "aeolian", "style": STYLE,
        "form": FORM, "bars": TOTAL_BARS,
        "method": "060 S4SC", "layer": "concrete", "paradigm": "AI-Driven",
        "harmonizer": f"{_HARM} (template; ABS-002 subset walk)",
        "compose_order": _ORDER,
        "chords": chord_names,
        "voices": [[v, n, o.midi_program] for v, n, o in [
            ("Lead", "Lead 1 Square", LEAD_1_SQUARE),
            ("Pad", "Polysynth Pad", POLYSYNTH_PAD),
            ("Bass", "Synth Bass 1", SYNTH_BASS_1),
            ("Arp", "Lead 2 Sawtooth", LEAD_2_SAWTOOTH),
            ("Drums", "Drum Kit", DRUM_KIT)]],
        "humanize_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
    }
    write_provenance(
        perfect_path, AI_ASSISTED,
        "musicom composition 327 (phase=2 trap rules) (method 060 S4SC)",
        sources=[phase1_mid],
        parameters=dict(prov_params, phase=2, version="perfect", off_grid=0),
        notes="Grid-locked perfect layer (28-bar trap, 5 voices, abstract harmony).")
    write_provenance(
        humanized_path, AI_ASSISTED,
        "musicom composition 327 (phase=2 + humanization) (method 060 S4SC)",
        sources=[perfect_path],
        parameters=dict(prov_params, phase=2, version="humanized",
                        humanize_seed=hz_seed, humanize_stats=_hz_stats()),
        notes="Humanized layer (style trap + per-instrument DNA).")

    for p in (phase1_mid, perfect_path, humanized_path):
        assert os.path.getsize(p) > 40, f"empty/corrupt: {p}"

    root_prov = dict(prov_params)
    root_prov.update({
        "project": PROJECT, "genre": GENRE, "key_name": KEY_NAME,
        "tonic_pc": TONIC_PC, "key_pcs": KEY_PCS,
        "chords": chord_names, "bars": TOTAL_BARS, "ticks": TOTAL_TICKS,
        "tiered_audit": tiered, "hz_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
        "generator": "musicom composition agent (nightly) 2026-12-04",
        "classification": "ai-assisted",
    })
    with open(os.path.join(BASE, "provenance.json"), "w") as f:
        json.dump(root_prov, f, indent=2, default=str)

    summary = {
        "style": STYLE, "genre": GENRE, "project": PROJECT,
        "method": "060 S4SC", "layer": "concrete", "form": FORM,
        "harmonizer": _HARM, "compose_order": _ORDER,
        "key": KEY_NAME, "bpm": BPM, "bars": TOTAL_BARS,
        "chords": chord_names, "raw_events": len(raw_events),
        "phase1_path": phase1_mid, "perfect_path": perfect_path,
        "humanized_path": humanized_path,
        "off_grid": off, "off16_grid": off16,
        "tiered_audit": tiered, "hz_seed": hz_seed, "hz": _hz_stats(),
    }
    print("COMPOSE_OK")
    print(json.dumps(summary, indent=2, default=str))
    with open(os.path.join(ANALYSIS_DIR, "compose_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, default=str)

    for v in VOICES:
        print(v, len(vmap[v]), end="  ")
    print()


if __name__ == "__main__":
    main()
