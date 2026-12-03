# -*- coding: utf-8 -*-
"""325-collatz-hailstone-minimalism — Minimalism via Collatz Hailstone (CHC).

Nightly composition job (2026-12-03). Selection (seeded 2026120323):
style=Minimalism, method=136 Collatz Hailstone Composition (CHC, CONCRETE
layer, Rules-Based paradigm), form=rondo A-B-A-C-A (8 bars per section = 40
bars), harmoniser=chordarp (template source, resolves I-V-vi-IV in G).

MUSICAL DNA
  - Key G major (ionian) = pc {G,A,B,C,D,E,F#} = {7,9,11,0,2,4,6}; tonic G.
  - 100 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 136 CHC: iterate the Collatz 3n+1 map. Each value's PARITY is the
    gesture (even=halving=descent, odd=3n+1=ascent) stepping a scale-degree
    contour walker by +-1; each value's BIT-LENGTH drives register + velocity
    (the hailstone "climbs high" for record-holder seeds); the total stopping
    time sigma(n) drives event count; the universal 4->2->1 tail is the HOME
    cadence in every A section (the rondo ritornello). Record-holder seeds
    (A:7, B:27, C:97) ladder the macro-form.
  - 5-voice Minimalism texture: Marimba lead (the hailstone contour, steady
    8th pulse); Vibraphone echo (phase-shifted second seed = Reich-style
    canon); String Ensemble sustained pad; Double Bass steady pulse; Celesta
    "4-2-1" ritornello sparkle (A sections only).

TWO-PHASE
  Phase 1 (raw): single Marimba voice, float (off-grid) onsets + chromatic
    micro-jitter + bit-length register drift, one voice, no harmony.
  Phase 2 (rules): STRICT chord discipline (every pitched note in-scale AND
    in-chord per bar), 8th-grid snap (steady minimalist pulse), 5-voice
    texture, 4-2-1 cadence motif.
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER (2026-11-23 contract): select_harmonizer("136", rng) -> "chordarp"
(136 has no harmonic phase-1 reading -> method source dropped, template
harmoniser). chordarp.plan -> I-V-vi-IV in G (G-D-Em-C). Source = template.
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
from workflows.harmony_method import select_harmonizer, harmonizer_plan
from visualization.grid import write_grid_visualization
from rules.progression import Scale7ChordDegree

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    MARIMBA, VIBRAPHONE, CELESTA, STRING_ENSEMBLE, DOUBLE_BASS)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Minimalism"
STYLE = "minimalism"
PROJECT = "325-collatz-hailstone-minimalism"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 100
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid; snapped to 240 so 0 off)

# rondo A-B-A-C-A, 8 bars per section = 40 bars
RONDO_SECTIONS = [("A", 8), ("B", 8), ("A", 8), ("C", 8), ("A", 8)]
TOTAL_BARS = sum(b for _, b in RONDO_SECTIONS)   # 40
TOTAL_TICKS = TOTAL_BARS * BAR                   # 76800


def section_uniq(name, si):
    """Unique composer section name (avoids add_section/fill_voice_section
    name-collision on the repeated 'A' rondo ritornello)."""
    return f"{name}_{si}"

KEY_NAME = "G major (ionian)"
TONIC_PC = 7                        # G
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})

QUALITY_IV = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6),
              "aug": (0, 4, 8), "maj7": (0, 4, 7, 11), "min7": (0, 3, 7, 10),
              "dom7": (0, 4, 7, 10), "hdim7": (0, 3, 6, 10)}

PC_NAME = {0: "C", 1: "Db", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "Gb",
           7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B"}

# deterministic seeds
hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000
raw_seed = 2026120323
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Harmony plan (threaded per bar — harmonic grammar comes from the harmoniser)
# ---------------------------------------------------------------------------
_HARM = select_harmonizer("136", RNG)            # -> "chordarp"
_full_plan = harmonizer_plan(_HARM, "G",
                             [n for n, _ in RONDO_SECTIONS],
                             [b for _, b in RONDO_SECTIONS],
                             style=STYLE, seed=raw_seed)
PLAN_CHORDS = list(_full_plan.chords)     # 40 Chord namedtuples, one per bar


def chord_pcs(bar):
    c = PLAN_CHORDS[bar]
    return sorted({(c.root_midi + iv) % 12 for iv in QUALITY_IV[c.quality]})


def chord_tones(bar, lo, hi):
    c = PLAN_CHORDS[bar]
    out = set()
    for octv in range(-3, 11):
        for iv in QUALITY_IV[c.quality]:
            n = c.root_midi + 12 * octv + iv
            if lo <= n <= hi:
                out.add(n)
    return sorted(out)


def chord_name(bar):
    c = PLAN_CHORDS[bar]
    q = "" if c.quality == "maj" else ("m" if c.quality == "min" else c.quality)
    return f"{c.degree}({PC_NAME[c.root_midi % 12]}{q})"


def diatonic(deg_index, base):
    return Scale7ChordDegree.get_diatonic_note(base, INTERVALS, deg_index)


def to_register(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


# ---------------------------------------------------------------------------
# Collatz Hailstone core (self-contained)
# ---------------------------------------------------------------------------
def collatz_trajectory(seed):
    """Standard 3n+1 trajectory until 1 (final terms are always ...,4,2,1)."""
    trail = [seed]
    n = seed
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        trail.append(n)
    return trail


def section_for_bar(bar):
    acc = 0
    for name, bars in RONDO_SECTIONS:
        if bar < acc + bars:
            return name
        acc += bars
    return "A"


def section_start_bars(si):
    return sum(b for _, b in RONDO_SECTIONS[:si])


# seed per section (record-holder ladder); echo = a smaller companion seed
SEC_SEED = {"A": 7, "B": 27, "C": 97}
SEC_ECHO = {"A": 9, "B": 15, "C": 25}

LEAD_TONIC = 67                    # G4
LEAD_LO, LEAD_HI = 55, 91          # marimba register
ECHO_LO, ECHO_HI = 60, 88          # vibraphone
PAD_LO, PAD_HI = 48, 76            # string ensemble
BASS_LO, BASS_HI = 28, 55          # double bass
BELL_LO, BELL_HI = 76, 96          # celesta sparkle
VOICES = ["Lead", "Echo", "Pad", "Bass", "Bell"]
VOICE_PROGRAMS = [MARIMBA.midi_program, VIBRAPHONE.midi_program,
                  STRING_ENSEMBLE.midi_program, DOUBLE_BASS.midi_program,
                  CELESTA.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3, 4]


# ---------------------------------------------------------------------------
# Phase 1 raw CONTENT: hailstone contour walk, off-grid, chromatic jitter
# ---------------------------------------------------------------------------
def raw_events_for_section(si):
    sname, sbars = RONDO_SECTIONS[si]
    seed = SEC_SEED[sname]
    echo_seed = SEC_ECHO[sname]
    s_start = section_start_bars(si) * BAR
    s_len = sbars * BAR
    out = []
    for tag, sd, walk0 in (("lead", seed, 2), ("echo", echo_seed, 1)):
        trail = collatz_trajectory(sd)
        walker = walk0
        nsteps = len(trail)
        for k, n in enumerate(trail):
            # parity -> contour step (even=halving=down, odd=3n+1=up)
            step = -1 if n % 2 == 0 else 1
            walker = (walker + step) % 7
            bl = n.bit_length()
            reg = max(-1, min(2, bl - 4))          # bit-length -> register
            pitch = float(diatonic(walker, LEAD_TONIC) + reg * 12)
            # chromatic micro-jitter = the "raw un-refined" content (phase 2 removes)
            pitch += float(RNG.choice([-1, 0, 0, 0, 1]))
            pitch = max(40.0, min(100.0, pitch))
            # float onset across the section (off-grid by construction)
            frac = (k + 0.5) / float(nsteps)
            onset = s_start + frac * s_len
            vel = int(min(127, 42 + 4 * bl))
            out.append({"pitch": pitch, "start": onset, "vel": vel,
                        "bar": s_start // BAR + int(frac * sbars),
                        "deg": walker, "section": sname, "tag": tag,
                        "n": n, "bl": bl})
    out.sort(key=lambda e: (e["start"], e["pitch"]))
    return out


def build_raw_content():
    raw = []
    for si in range(len(RONDO_SECTIONS)):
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
    comp.create_matrix(num_voices=1, num_sections=len(RONDO_SECTIONS))
    comp.add_voice("RawHailstone", program=MARIMBA.midi_program, channel=0)
    for si, (name, bars) in enumerate(RONDO_SECTIONS):
        comp.add_section(section_uniq(name, si), bars=bars)

    for si, (name, bars) in enumerate(RONDO_SECTIONS):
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
        comp.fill_voice_section("RawHailstone", section_uniq(name, si),
                                MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 MINIMALISM RULES (strict chord discipline + steady 8th-grid pulse)
# ---------------------------------------------------------------------------
def snap_grid(t, grid=EIGHTH):
    return int(round(t / float(grid)) * grid)


def build_lead(content):
    """Marimba: hailstone contour -> chord-tone snap, 8th-grid, steady pulse."""
    events = []
    seen = set()
    for e in content:
        if e["tag"] != "lead":
            continue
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


def build_echo(content):
    """Vibraphone: companion seed, chord-tone snap, 8th-grid, quarter-delayed."""
    events = []
    seen = set()
    for e in content:
        if e["tag"] != "echo":
            continue
        bar = min(TOTAL_BARS - 1, e["bar"])
        ct = chord_tones(bar, ECHO_LO, ECHO_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e["pitch"]))
        onset = snap_grid(int(e["start"])) + QUARTER   # phase-shift (quarter)
        onset = min(onset, (bar + 1) * BAR - EIGHTH)
        if onset in seen:
            continue
        seen.add(onset)
        end = min((bar + 1) * BAR, onset + EIGHTH)
        events.append(MusicEvent(pitch=p, volume=max(36, e["vel"] - 8),
                                 start_tick=onset, end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_pad():
    """String ensemble: sustained wide triad per bar."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        ivs = QUALITY_IV[c.quality][:3]
        notes = [c.root_midi + 12 + iv for iv in ivs]
        while max(notes) > PAD_HI:
            notes = [x - 12 for x in notes]
        while min(notes) < PAD_LO:
            notes = [x + 12 for x in notes]
        low = to_register(c.root_midi - 12, PAD_LO, PAD_HI)
        if low not in notes:
            notes.append(low)
        notes = sorted(set(notes))
        t0 = bar * BAR
        for n in notes:
            events.append(MusicEvent(pitch=n, volume=42, start_tick=t0,
                                     end_tick=t0 + 1860))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_bass():
    """Double bass: steady pulse root on beats 1+3, fifth on beats 2+4."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        # fifth from chord quality (dim -> +6, else +7) to stay in-key
        fifth_iv = 6 if c.quality == "dim" else 7
        fifth = to_register(root + fifth_iv, BASS_LO, BASS_HI)
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=56, start_tick=t0,
                                 end_tick=t0 + QUARTER))
        events.append(MusicEvent(pitch=fifth, volume=48, start_tick=t0 + QUARTER,
                                 end_tick=t0 + 2 * QUARTER))
        events.append(MusicEvent(pitch=root, volume=56, start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER))
        events.append(MusicEvent(pitch=fifth, volume=48, start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 4 * QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_bell():
    """Celesta: the universal 4->2->1 cadence motif (descending chord sparks),
    A sections only."""
    events = []
    for bar in range(TOTAL_BARS):
        if section_for_bar(bar) != "A":
            continue
        ct = chord_tones(bar, BELL_LO, BELL_HI)
        if len(ct) < 3:
            continue
        t0 = bar * BAR
        # 4 -> 2 -> 1 : top-third -> middle -> root (convergence to HOME)
        top = ct[-1]
        mid = ct[len(ct) // 2]
        root = ct[0]
        events.append(MusicEvent(pitch=top, volume=46,
                                 start_tick=t0 + QUARTER, end_tick=t0 + QUARTER + 200))
        events.append(MusicEvent(pitch=mid, volume=44,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + 200))
        events.append(MusicEvent(pitch=root, volume=42,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + 200))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(RONDO_SECTIONS))
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        comp.add_voice(name, program=prog, channel=ch)
    for si, (name, bars) in enumerate(RONDO_SECTIONS):
        comp.add_section(section_uniq(name, si), bars=bars)

    for si, (name, bars) in enumerate(RONDO_SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        for vname, all_ev in vmap.items():
            seg = [e for e in all_ev if s_start <= e.start_tick < s_start + s_ticks]
            comp.fill_voice_section(vname, section_uniq(name, si),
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


def count_violations(events):
    scale = chord = 0
    for e in events:
        if e.pitch <= 0:
            continue
        pc = e.pitch % 12
        bar = min(TOTAL_BARS - 1, e.start_tick // BAR)
        if pc not in KEY_PCS:
            scale += 1
        if pc not in set(chord_pcs(bar)):
            chord += 1
    return scale, chord


CHORD_PCS_BY_BAR = {b: chord_pcs(b) for b in range(TOTAL_BARS)}


def tiered_audit(events):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                       strong_grid=(0,), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    raw_events = build_raw_content()
    print("Phase-1 raw hailstone events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 325 (phase=1 raw content, method 136 CHC)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": "rondo A-B-A-C-A (8+8+8+8+8 = 40 bars)",
                    "style": STYLE,
                    "method": "136 CHC (collatz hailstone)",
                    "seeds": SEC_SEED, "echo_seeds": SEC_ECHO},
        notes="Raw hailstone contour (parity -> step, bit-length -> register) "
              "-> single marimba voice, float off-grid onsets + chromatic "
              "micro-jitter, pre-rules.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawHailstone"], bpm=BPM)

    # ---- Phase 2 minimalism rules (5 voices) ------------------------------
    vmap = {"Lead": build_lead(raw_events), "Echo": build_echo(raw_events),
            "Pad": build_pad(), "Bass": build_bass(), "Bell": build_bell()}
    phase2 = build_phase2(vmap)

    pitched = (vmap["Lead"] + vmap["Echo"] + vmap["Pad"] +
               vmap["Bass"] + vmap["Bell"])
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    scale_v, chord_v = count_violations(pitched)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    print(f"STRICT scale violations: {scale_v}  chord violations: {chord_v}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"
    assert scale_v == 0, f"scale violations: {scale_v}"
    assert chord_v == 0, f"chord violations: {chord_v}"

    tiered = {}
    for vname in VOICES:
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

    # ---- dual-version export (perfect + humanized) ------------------------
    hz_instruments = {
        "Lead": MARIMBA.humanize_dna,
        "Echo": VIBRAPHONE.humanize_dna,
        "Pad": STRING_ENSEMBLE.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
        "Bell": CELESTA.humanize_dna,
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

    progression_names = [chord_name(b) for b in range(TOTAL_BARS)]
    prov_params = {
        "bpm": BPM, "key": "G", "mode": "ionian", "style": STYLE,
        "form": "rondo A-B-A-C-A (8+8+8+8+8 = 40 bars)", "bars": TOTAL_BARS,
        "method": "136 CHC", "layer": "concrete", "paradigm": "Rules-Based",
        "harmonizer": f"{_HARM} (template; I-V-vi-IV in G)",
        "progression": progression_names,
        "seeds": SEC_SEED, "echo_seeds": SEC_ECHO,
        "voices": [[v, n, o.midi_program] for v, n, o in [
            ("Lead", "Marimba", MARIMBA),
            ("Echo", "Vibraphone", VIBRAPHONE),
            ("Pad", "String Ensemble", STRING_ENSEMBLE),
            ("Bass", "Double Bass", DOUBLE_BASS),
            ("Bell", "Celesta", CELESTA)]],
        "humanize_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
    }
    write_provenance(
        perfect_path, AI_ASSISTED,
        "musicom composition 325 (phase=2 minimalism rules) (method 136 CHC)",
        sources=[phase1_mid],
        parameters=dict(prov_params, phase=2, version="perfect",
                        off_grid=0, scale_violations=0, chord_violations=0),
        notes="Grid-locked perfect layer (40-bar minimalism, 5 voices).")
    write_provenance(
        humanized_path, AI_ASSISTED,
        "musicom composition 325 (phase=2 + humanization) (method 136 CHC)",
        sources=[perfect_path],
        parameters=dict(prov_params, phase=2, version="humanized",
                        humanize_seed=hz_seed, humanize_stats=_hz_stats()),
        notes="Humanized layer (style minimalism + per-instrument DNA).")

    for p in (phase1_mid, perfect_path, humanized_path):
        assert os.path.getsize(p) > 40, f"empty/corrupt: {p}"

    root_prov = dict(prov_params)
    root_prov.update({
        "project": PROJECT, "genre": GENRE, "key_name": KEY_NAME,
        "tonic_pc": TONIC_PC, "key_pcs": KEY_PCS,
        "progression_names": progression_names,
        "bars": TOTAL_BARS, "ticks": TOTAL_TICKS,
        "tiered_audit": tiered,
        "hz_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
        "generator": "musicom composition agent (nightly) 2026-12-03",
        "classification": "ai-assisted",
    })
    with open(os.path.join(BASE, "provenance.json"), "w") as f:
        json.dump(root_prov, f, indent=2, default=str)

    summary = {
        "style": STYLE, "genre": GENRE, "project": PROJECT,
        "method": "136 CHC", "layer": "concrete", "form": "rondo",
        "key": KEY_NAME, "bpm": BPM, "bars": TOTAL_BARS,
        "progression": progression_names,
        "raw_events": len(raw_events),
        "phase1_path": phase1_mid, "perfect_path": perfect_path,
        "humanized_path": humanized_path,
        "off_grid": off, "off16_grid": off16,
        "scale_violations": scale_v, "chord_violations": chord_v,
        "tiered_audit": tiered,
        "hz_seed": hz_seed,
        "hz": _hz_stats(),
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
