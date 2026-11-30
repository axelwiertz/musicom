# -*- coding: utf-8 -*-
"""322-rock-langford-skolem — Rock via Langford-Skolem Distance-Pairing.

Nightly composition job (2026-11-30, run 2). Selection (seeded 2026113023):
style=Rock, method=144 Langford-Skolem Distance-Pairing Composition (LSPC,
CONCRETE layer, Rules-Based paradigm), form=verse-chorus (Intro 4 + Verse 8 +
Chorus 8 + Verse2 8 + Chorus2 8 + Outro 4 = 40 bars), harmoniser=functional.

MUSICAL DNA
  - Key E major (ionian) = pc {E,F#,G#,A,B,C#,D#} = {4,6,8,9,11,1,3}; tonic E.
  - 120 BPM, 4/4, 480 TPB, BAR=1920, 8th=240, 16th=120.
  - Method 144 LSPC (Langford-Skolem): a distance-pairing partitions 2n slots
    into n pairs where symbol k's two occurrences sit k+1 slots apart (Langford)
    or k slots apart (Skolem). Density 1.0 (every slot struck) and the lag
    spectrum {2..n+1} is COMPLETE -> a "canon at every delay": each pitch
    echoes itself at its own unique lag. We use Langford(8) = 16 slots = one
    bar of 16th notes; symbol k -> chord-tone register ladder -> a driving
    16th-note rock riff whose every tone self-echoes k+1 sixteenths later.
  - 5-voice Rock texture: Distortion Guitar lead (the Langford ladder riff),
    Overdriven Guitar power-chord rhythm, Electric Bass root/fifth line,
    Rock Organ sustained triad pad, Drum Kit backbeat (kick 1&3, snare 2&4,
    8th hats).

TWO-PHASE
  Phase 1 (raw): single Distortion voice, the raw Langford slot->register
    walk -- onset jitter + chromatic pitch jitter, off-grid, single voice, no
    harmony; own composer + validate().
  Phase 2 (rules): STRICT chord discipline (lead snaps to its own bar's chord
    tone -> in-scale AND in-chord), 16th grid snap, 5-voice texture.
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER (2026-11-23 contract): select_harmonizer("144") drew "functional"
(144 has no HARMONY_PROFILES entry, so the method-source option dropped and only
the four templates remained). Source = template (I-V-vi-IV, rock-everywhere).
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
    DISTORTION_GUITAR, OVERDRIVEN_GUITAR, ELECTRIC_BASS, ROCK_ORGAN, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Rock"
STYLE = "rock"
PROJECT = "322-rock-langford-skolem"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 120
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
GRID = 120                          # 16th
EIGHTH = 240
QUARTER = 480

# verse-chorus -> 6 sections. Names MUST be unique.
LOGICAL_SECTIONS = [("Intro", 4), ("Verse", 8), ("Chorus", 8),
                    ("Verse2", 8), ("Chorus2", 8), ("Outro", 4)]
TOTAL_BARS = sum(b for _, b in LOGICAL_SECTIONS)   # 40
TOTAL_TICKS = TOTAL_BARS * BAR                     # 76800

KEY_NAME = "E major (ionian)"
TONIC_PC = 4                        # E
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})

# Diatonic 7th-chord qualities (canonical, matches DIATONIC_QUALITY7).
QUALITY = {1: (0, 4, 7, 11), 2: (0, 3, 7, 10), 3: (0, 3, 7, 10),
           4: (0, 4, 7, 11), 5: (0, 4, 7, 10), 6: (0, 3, 7, 10),
           7: (0, 3, 6, 10)}
DEGREE_NAMES = {1: "Emaj7", 2: "F#m7", 3: "G#m7", 4: "Amaj7", 5: "B7",
                6: "C#m7", 7: "D#m7b5"}
_ROMAN_TO_DEG = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}

# deterministic seeds
hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000
raw_seed = 2026113023
RNG = random.Random(raw_seed)
NPRNG = np.random.default_rng(raw_seed)

# ---------------------------------------------------------------------------
# Langford(8) distance-pairing (the method's generative core)
# ---------------------------------------------------------------------------


def langford(n):
    """Langford pairing of order n (symbols 1..n twice, k's copies k+1 apart)."""
    L = 2 * n
    pos = [0] * L

    def bt(k):
        if k == 0:
            return True
        idx = list(range(L - k - 1))
        RNG.shuffle(idx)             # seeded variety in the search order
        for p in idx:
            if pos[p] == 0 and pos[p + k + 1] == 0:
                pos[p] = pos[p + k + 1] = k
                if bt(k - 1):
                    return True
                pos[p] = pos[p + k + 1] = 0
        return False

    assert bt(n), f"no Langford({n})"
    return pos


# Base pairing (16 slots, symbols 1..8 each twice, symbol k at lag k+1).
N_SYMBOLS = 8
LANGFORD_BASE = langford(N_SYMBOLS)
REVERSED = list(reversed(LANGFORD_BASE))
assert max(LANGFORD_BASE) == N_SYMBOLS


def chord_pcs(d):
    root_pc = (TONIC_PC + INTERVALS[d - 1]) % 12
    return sorted({(root_pc + iv) % 12 for iv in QUALITY[d]})


def chord_tones(d, lo=36, hi=96):
    root_pc = (TONIC_PC + INTERVALS[d - 1]) % 12
    out = set()
    for octv in range(-3, 11):
        for iv in QUALITY[d]:
            n = root_pc + 12 * octv + iv
            if lo <= n <= hi:
                out.add(n)
    return sorted(out)


def chord_tone_ladder(d, root_midi):
    """8 ascending chord tones: [r, r+3rd, r+5th, r+7th, r+12, ...].

    The register ladder the Langford symbol k maps onto (k -> ladder[k-1]).
    Both occurrences of symbol k share this SAME pitch, so the echo survives.
    """
    ivs = QUALITY[d]
    tones = []
    for octv in (0, 12):
        for iv in ivs:
            tones.append(root_midi + octv + iv)
    tones = sorted(set(tones))
    tones = tones[:N_SYMBOLS]
    while len(tones) < N_SYMBOLS:
        tones.append(tones[-1] + 12)
    return tones[:N_SYMBOLS]


def diatonic(deg_index, base):
    return Scale7ChordDegree.get_diatonic_note(base, INTERVALS, deg_index)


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
# Harmony: functional I-V-vi-IV, one chord per bar (the harmoniser plan)
# ---------------------------------------------------------------------------
#   FunctionalHarmonizer -> PROGRESSIONS["pop"] = I V vi IV (no "rock" flavor
#   substring-matches "rock"; the design is the ubiquitous rock I-V-vi-IV).
def _deg_roman(roman):
    return _ROMAN_TO_DEG[roman.upper()]


_FUNC_PROG = ["I", "V", "vi", "IV"]
DEGREES = [_deg_roman(_FUNC_PROG[b % 4]) for b in range(TOTAL_BARS)]

# ---------------------------------------------------------------------------
# Lead: Langford slot -> register ladder -> 16th-note riff
# ---------------------------------------------------------------------------
LEAD_BASE = 52                      # E3 (ladder spans ~48-75, distortion range)
LEAD_BASE_CHORUS = 60               # register rise for the chorus (+ register arc)
LEAD_LO, LEAD_HI = 45, 76
RHY_LO, RHY_HI = 40, 64             # power chords
BASS_BASE = 40                      # E2
BASS_LO, BASS_HI = 28, 55
PAD_LO, PAD_HI = 48, 76             # rock organ
VOICES = ["Lead", "Rhythm", "Bass", "Pad", "Drums"]
VOICE_PROGRAMS = [DISTORTION_GUITAR.midi_program, OVERDRIVEN_GUITAR.midi_program,
                  ELECTRIC_BASS.midi_program, ROCK_ORGAN.midi_program, 0]
VOICE_CHANNELS = [0, 1, 2, 3, 9]


def lead_ladder_for_bar(bar):
    d = DEGREES[bar]
    root = LEAD_BASE_CHORUS if _is_chorus(bar) else LEAD_BASE
    return chord_tone_ladder(d, root)


def _is_chorus(bar):
    # bars 12..19 and 28..35 are the two Choruses (0-indexed)
    return (12 <= bar < 20) or (28 <= bar < 36)


def _is_intro_outro(bar):
    return bar < 4 or bar >= 36


def build_raw_lead():
    """Phase 1 raw: Langford slot -> register, onset + chromatic jitter."""
    raw = []
    for bar in range(TOTAL_BARS):
        seq = REVERSED if (bar % 2 == 1) else LANGFORD_BASE
        ladder = lead_ladder_for_bar(bar)
        for slot, sym in enumerate(seq):
            onset = bar * BAR + slot * GRID + RNG.randint(-40, 40)
            p = float(ladder[sym - 1]) + float(RNG.choice([-1, 0, 0, 1]))
            raw.append({"pitch": p, "start": max(0, onset), "dur": GRID,
                        "vel": int(RNG.randint(72, 108)), "slot": slot,
                        "bar": bar, "symbol": sym})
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
    comp.add_voice("RawLead", program=DISTORTION_GUITAR.midi_program, channel=0)
    for name, bars in LOGICAL_SECTIONS:
        comp.add_section(name, bars=bars)

    acc = 0
    for name, bars in LOGICAL_SECTIONS:
        s_start = acc * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            p = int(round(e["pitch"]))
            p = max(30, min(96, p))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=int(round(e["start"])),
                                  end_tick=int(round(e["start"] + e["dur"]))))
        seg.sort(key=lambda e: e.start_tick)
        comp.fill_voice_section("RawLead", name,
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
    """Distortion guitar: Langford 16th riff, chord-tone snapped + grid locked."""
    events = []
    for bar in range(TOTAL_BARS):
        seq = REVERSED if (bar % 2 == 1) else LANGFORD_BASE
        ladder = lead_ladder_for_bar(bar)
        ct = chord_tones(DEGREES[bar], LEAD_LO, LEAD_HI)
        for slot, sym in enumerate(seq):
            raw_note = ladder[sym - 1]
            # STRICT: snap to the bar's chord tones (in-scale AND in-chord)
            p = min(ct, key=lambda t: abs(t - raw_note))
            p = to_register(p, LEAD_LO, LEAD_HI)
            onset = snap_grid(bar * BAR + slot * GRID)
            vel = 92 if slot % 4 == 0 else (78 + (slot % 2) * 8)
            events.append(MusicEvent(pitch=p, volume=vel, start_tick=onset,
                                     end_tick=min(TOTAL_TICKS, onset + 100)))
    return events


def build_rhythm():
    """Overdriven guitar: power chords (root+5th+octave) strummed 8ths."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        ct = chord_tones(d, 36, 72)
        root = to_register(diatonic(d - 1, 40), RHY_LO, RHY_HI)
        fifth_iv = chord_interval(d, 2)   # 7 = P5, 6 = dim5 (canonical)
        fifth = to_register(root + fifth_iv, RHY_LO, RHY_HI)
        octv = to_register(root + 12, RHY_LO, RHY_HI)
        chord = sorted({root, fifth, octv})
        t0 = bar * BAR
        for b8 in range(8):
            t = t0 + b8 * EIGHTH
            vel = 74 if b8 % 2 == 0 else 60
            for n in chord:
                events.append(MusicEvent(pitch=n, volume=vel, start_tick=t,
                                         end_tick=t + 200))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_bass():
    """Electric bass: driving root 8ths + fifth on beats 2&4 + approach."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        ct = chord_tones(d, BASS_LO, BASS_HI)
        root = to_register(diatonic(d - 1, BASS_BASE), BASS_LO, BASS_HI)
        fifth_iv = chord_interval(d, 2)
        fifth = to_register(root + fifth_iv, BASS_LO, BASS_HI)
        next_d = DEGREES[(bar + 1) % TOTAL_BARS]
        next_root = to_register(diatonic(next_d - 1, BASS_BASE), BASS_LO, BASS_HI)
        approach = min(ct, key=lambda t: abs(t - (next_root - 2)))
        t0 = bar * BAR
        for b8 in range(8):
            t = t0 + b8 * EIGHTH
            note = fifth if b8 in (2, 6) else root
            vel = 90 if b8 == 0 else 76
            events.append(MusicEvent(pitch=note, volume=vel, start_tick=t,
                                     end_tick=t + 200))
        events.append(MusicEvent(pitch=approach, volume=62,
                                 start_tick=t0 + 1680, end_tick=t0 + 1860))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_pad():
    """Rock organ: sustained whole-bar triad."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        v = voicing(d, PAD_LO, PAD_HI, 3)
        t0 = bar * BAR
        for n in v:
            events.append(MusicEvent(pitch=n, volume=56, start_tick=t0,
                                     end_tick=t0 + 1700))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_drums():
    """Rock backbeat: kick 1&3, snare 2&4, 8th hats."""
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        for beat in (0, 2):
            events.append(MusicEvent(pitch=36, volume=92, start_tick=t0 + beat * QUARTER,
                                     end_tick=t0 + beat * QUARTER + 60))
        for beat in (1, 3):
            events.append(MusicEvent(pitch=38, volume=88, start_tick=t0 + beat * QUARTER,
                                     end_tick=t0 + beat * QUARTER + 60))
        for off in range(8):
            events.append(MusicEvent(pitch=42, volume=48, start_tick=t0 + off * EIGHTH,
                                     end_tick=t0 + off * EIGHTH + 40))
        # crash at section start (bars 0,4,12,20,28,36)
        if bar in (0, 4, 12, 20, 28, 36):
            events.append(MusicEvent(pitch=49, volume=84, start_tick=t0,
                                     end_tick=t0 + 300))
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
        "musicom composition 322 (phase=1 raw, method 144 Langford-Skolem)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": "verse-chorus (4+8+8+8+8+4 = 40 bars)", "style": STYLE,
                    "method": "144 LSPC (Langford-Skolem distance-pairing)",
                    "langford_base": LANGFORD_BASE,
                    "n_symbols": N_SYMBOLS, "density": 1.0},
        notes="Raw Langford slot->register walk, off-grid, float pitch + "
              "chromatic jitter, single voice, pre-rules.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawLead"], bpm=BPM)

    # ---- Phase 2 rules post-process (5 voices) -----------------------------
    vmap = {"Lead": build_lead(), "Rhythm": build_rhythm(), "Bass": build_bass(),
            "Pad": build_pad(), "Drums": build_drums()}

    phase2 = build_phase2(vmap, [(f"Bar{b + 1}", 1) for b in range(TOTAL_BARS)])

    # ---- STRICT discipline audit on pitched voices -------------------------
    pitched = vmap["Lead"] + vmap["Rhythm"] + vmap["Bass"] + vmap["Pad"]
    off, tot = count_offgrid(pitched)
    scale_v, chord_v = count_violations(pitched)
    print(f"Perfect-layer off-grid (pitched): {off}/{tot}")
    print(f"STRICT scale violations: {scale_v}  chord violations: {chord_v}")
    assert off == 0, f"perfect layer has {off} off-grid onsets"
    assert scale_v == 0, f"scale violations: {scale_v}"
    assert chord_v == 0, f"chord violations: {chord_v}"

    # ---- tiered audit_voice per pitched voice -------------------------------
    tiered = {}
    for vname in ("Lead", "Rhythm", "Bass", "Pad"):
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
        "Lead": DISTORTION_GUITAR.humanize_dna,
        "Rhythm": OVERDRIVEN_GUITAR.humanize_dna,
        "Bass": ELECTRIC_BASS.humanize_dna,
        "Pad": ROCK_ORGAN.humanize_dna,
        "Drums": DRUM_KIT.humanize_dna,
    }
    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")
    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    # ---- provenance sidecars ------------------------------------------------
    def _hz_stats():
        out = {}
        for k, v in hz.items():
            out[k] = {kk: (float(vv) if isinstance(vv, (int, float)) else vv)
                      for kk, vv in v.items() if kk != "profile"}
        return out

    prov_params = {
        "bpm": BPM, "key": "E", "mode": "ionian", "style": STYLE,
        "form": "verse-chorus (4+8+8+8+8+4 = 40 bars)", "bars": TOTAL_BARS,
        "method": "144 LSPC", "layer": "concrete", "paradigm": "Rules-Based",
        "harmonizer": "functional (template; I-V-vi-IV)",
        "progression": [DEGREE_NAMES[d] for d in DEGREES],
        "langford_base": LANGFORD_BASE,
        "langford_reversed": REVERSED,
        "lag_spectrum": list(range(2, N_SYMBOLS + 2)),
        "voices": [[v, n, o.midi_program] for v, n, o in [
            ("Lead", "Distortion Guitar", DISTORTION_GUITAR),
            ("Rhythm", "Overdriven Guitar", OVERDRIVEN_GUITAR),
            ("Bass", "Electric Bass", ELECTRIC_BASS),
            ("Pad", "Rock Organ", ROCK_ORGAN),
            ("Drums", "Drum Kit", DRUM_KIT)]],
        "humanize_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
    }
    write_provenance(
        perfect_path, AI_ASSISTED,
        "musicom composition 322 (phase=2 strict chord discipline) (method 144 LSPC)",
        sources=[phase1_mid],
        parameters=dict(prov_params, phase=2, version="perfect",
                        off_grid=0, scale_violations=0, chord_violations=0),
        notes="Grid-locked perfect layer (40-bar rock, 5 voices).")
    write_provenance(
        humanized_path, AI_ASSISTED,
        "musicom composition 322 (phase=2 + humanization) (method 144 LSPC)",
        sources=[perfect_path],
        parameters=dict(prov_params, phase=2, version="humanized",
                        humanize_seed=hz_seed, humanize_stats=_hz_stats()),
        notes="Humanized layer (style rock + per-instrument DNA).")

    for p in (phase1_mid, perfect_path, humanized_path):
        assert os.path.getsize(p) > 40, f"empty/corrupt: {p}"

    # ---- root provenance.json ----------------------------------------------
    root_prov = dict(prov_params)
    root_prov.update({
        "project": PROJECT, "genre": GENRE, "key_name": KEY_NAME,
        "tonic_pc": TONIC_PC, "key_pcs": KEY_PCS,
        "bar_degrees": DEGREES,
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
        "method": "144 LSPC", "layer": "concrete", "form": "verse-chorus",
        "key": KEY_NAME, "bpm": BPM, "bars": TOTAL_BARS,
        "progression": [DEGREE_NAMES[d] for d in DEGREES],
        "langford_base": LANGFORD_BASE,
        "raw_events": len(raw_events),
        "phase1_path": phase1_mid, "perfect_path": perfect_path,
        "humanized_path": humanized_path,
        "off_grid": off, "scale_violations": scale_v, "chord_violations": chord_v,
        "tiered_audit": tiered,
        "hz_seed": hz_seed,
        "hz": _hz_stats(),
    }
    print("COMPOSE_OK")
    print(json.dumps(summary, indent=2, default=str))
    with open(os.path.join(ANALYSIS_DIR, "compose_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, default=str)

    print("LEAD:", len(vmap["Lead"]), "RHYTHM:", len(vmap["Rhythm"]),
          "BASS:", len(vmap["Bass"]), "PAD:", len(vmap["Pad"]),
          "DRUMS:", len(vmap["Drums"]))


if __name__ == "__main__":
    main()
