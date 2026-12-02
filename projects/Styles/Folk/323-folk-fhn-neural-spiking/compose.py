# -*- coding: utf-8 -*-
"""323-folk-fhn-neural-spiking — Folk via FitzHugh-Nagumo Neural Spiking.

Nightly composition job (2026-12-01). Selection (seeded 2026120123):
style=Folk, method=037 FitzHugh-Nagumo Neural Spiking (FHNS, CONCRETE layer,
Nature-Led paradigm), form=strophic (Verse x4, 8 bars each = 32 bars),
harmoniser=chordarp (template source).

MUSICAL DNA
  - Key D major (ionian) = pc {D,E,F#,G,A,B,C#} = {2,4,6,7,9,11,1}; tonic D.
  - 108 BPM, 4/4, 480 TPB, BAR=1920, 8th=240, 16th=120.
  - Method 037 FHNS: integrate the FitzHugh-Nagumo neuron (v = membrane
    potential, w = recovery/refractory) per bar; each upward voltage crossing
    (spike) = one note onset. The firing rate is set by the recovery coupling
    eps, which we sweep across the four verses (0.05 -> 0.08 -> 0.13 -> 0.08):
    slow sparse firing in verse 1, dense fast bursts at the verse-3 peak
    (the neural analogue of the narrative-arc register rise). Spike reset
    voltage (v_min between spikes) drives a +/-1 chromatic jitter in phase 1
    (removed by phase-2 chord snap). The refractory recovery (w) leaves its
    mark as the ISI rhythm -> off-grid, quasi-periodic onsets.
  - 5-voice Folk texture: Violin (fiddle) lead = the spike train mapped to a
    diatonic run; Acoustic Guitar strummed chords; Double Bass root/fifth;
    Accordion sustained pad; Drum Kit light backbeat (kick, side-stick, hats).

TWO-PHASE
  Phase 1 (raw): single Violin voice, spike onsets (float, off-grid) + reset-
    voltage chromatic jitter, single voice, no harmony; own composer+validate().
  Phase 2 (rules): STRICT chord discipline (lead snaps to its own bar's chord
    tone -> in-scale AND in-chord), 8th grid snap, 5-voice texture.
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER (2026-11-23 contract): select_harmonizer("037") drew "chordarp"
(037 has no HARMONY_PROFILES entry -> method-source dropped, four templates
remain). chordarp.plan -> FunctionalHarmonizer -> PROGRESSIONS: "folk" matches
no flavor -> falls back to pop I-V-vi-IV (D A Bm G). Source = template.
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
    VIOLIN, ACOUSTIC_GUITAR, DOUBLE_BASS, ACCORDION, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Folk"
STYLE = "folk"
PROJECT = "323-folk-fhn-neural-spiking"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 108
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
GRID = 240                          # 8th (folk melody grid)
SIXTEENTH = 120
EIGHTH = 240
QUARTER = 480

# strophic -> 4 verses. Names unique (UnitMatrixComposer needs unique sections).
LOGICAL_SECTIONS = [("Verse1", 8), ("Verse2", 8), ("Verse3", 8), ("Verse4", 8)]
TOTAL_BARS = sum(b for _, b in LOGICAL_SECTIONS)   # 32
TOTAL_TICKS = TOTAL_BARS * BAR                     # 61440

KEY_NAME = "D major (ionian)"
TONIC_PC = 2                        # D
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})

# Diatonic 7th-chord qualities (canonical, matches DIATONIC_QUALITY7).
QUALITY = {1: (0, 4, 7, 11), 2: (0, 3, 7, 10), 3: (0, 3, 7, 10),
           4: (0, 4, 7, 11), 5: (0, 4, 7, 10), 6: (0, 3, 7, 10),
           7: (0, 3, 6, 10)}
DEGREE_NAMES = {1: "Dmaj7", 2: "Em7", 3: "F#m7", 4: "Gmaj7", 5: "A7",
                6: "Bm7", 7: "C#m7b5"}
_ROMAN_TO_DEG = {"I": 1, "ii": 2, "iii": 3, "IV": 4, "V": 5, "vi": 6, "vii": 7,
                 "II": 2, "III": 3, "VI": 6, "VII": 7}

# deterministic seeds
hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000
raw_seed = 2026120123
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Method 037 FHN neural spiking core
# ---------------------------------------------------------------------------
FHN_I = 0.7                                   # injected current
FHN_A = 0.7                                   # threshold/recovery coupling
FHN_B = 0.8                                   # w coupling
BAR_TU_STEPS = 37000                          # neuron steps per bar (dt=0.005 -> 185 tu)
FHN_DT = 0.005

# eps (recovery coupling -> firing rate) sweep across verses (narrative arc):
# verse1 sparse (eps .05, ISI ~53), verse3 dense (eps .13, ISI ~25).
_EPS_BY_VERSE = {0: 0.05, 1: 0.08, 2: 0.13, 3: 0.08}


def eps_for_bar(bar):
    verse = bar // 8
    return _EPS_BY_VERSE[verse]


def fhn_bar(eps):
    """Integrate the FHN neuron for one bar; return spike list.

    Each returned entry = (frac, v_reset) where frac in [0,1] is the spike time
    as a fraction of the bar window and v_reset is the membrane-potential
    minimum reached during the preceding refractory recovery (the reset depth,
    roughly -1.7..-1.3). The recovery coupling eps sets the firing rate.
    """
    v, w = 0.0, 0.0
    prev = v
    v_min = 0.0
    spikes = []
    for i in range(BAR_TU_STEPS):
        dv = (v - v ** 3 / 3.0 - w + FHN_I) * FHN_DT
        dw = eps * (v + FHN_A - FHN_B * w) * FHN_DT
        v += dv
        w += dw
        v_min = min(v_min, v)
        if prev < 0.0 <= v:                   # upward threshold crossing = spike
            frac = (i + 1) / float(BAR_TU_STEPS)
            spikes.append((frac, v_min))
            v_min = 0.0
        prev = v
    return spikes


def diatonic(deg_index, base):
    return Scale7ChordDegree.get_diatonic_note(base, INTERVALS, deg_index)


def to_register(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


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


def voicing(d, lo, hi, n=3):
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
# Harmony: functional I-V-vi-IV (chordarp -> folk -> pop fallback), per bar
# ---------------------------------------------------------------------------
_FUNC_PROG = ["I", "V", "vi", "IV"]
DEGREES = [_ROMAN_TO_DEG[_FUNC_PROG[b % 4]] for b in range(TOTAL_BARS)]


def _verse(bar):
    return bar // 8


# Lead register rises to verse 3 then falls (narrative arc).
LEAD_TONIC = 62                     # D4


def _lead_reg_offset(bar):
    return {0: 0, 1: 0, 2: 12, 3: 0}[_verse(bar)]   # +octave in verse 3


LEAD_LO, LEAD_HI = 55, 91          # fiddle register
RHY_LO, RHY_HI = 40, 72            # guitar strum voicing
BASS_BASE = 38                     # D2
BASS_LO, BASS_HI = 28, 55
PAD_LO, PAD_HI = 48, 76            # accordion
VOICES = ["Lead", "Rhythm", "Bass", "Pad", "Drums"]
VOICE_PROGRAMS = [VIOLIN.midi_program, ACOUSTIC_GUITAR.midi_program,
                  DOUBLE_BASS.midi_program, ACCORDION.midi_program, 0]
VOICE_CHANNELS = [0, 1, 2, 3, 9]


# ---------------------------------------------------------------------------
# Phase 1 raw: spike train -> diatonic run + reset-voltage chromatic jitter
# ---------------------------------------------------------------------------
def build_raw_lead():
    raw = []
    for bar in range(TOTAL_BARS):
        eps = eps_for_bar(bar)
        spikes = fhn_bar(eps)
        reg = _lead_reg_offset(bar)
        deg = 0
        direction = 1 if bar < 16 else -1     # rise into peak, fall into release
        for k, (frac, v_reset) in enumerate(spikes):
            # diatonic degree walk (rising/falling runs), register arc applied
            step = direction if (k % 3 != 0) else -2 * direction
            deg = (deg + step) % 7
            pitch = diatonic(deg, LEAD_TONIC) + reg
            # voltage-driven chromatic jitter: reset depth maps to +/-1 (or 0)
            jitter = 0 if v_reset > -1.45 else (1 if v_reset > -1.6 else -1)
            p = float(pitch) + float(jitter)
            p = max(40.0, min(96.0, p))
            onset = bar * BAR + frac * BAR       # float, off-grid
            raw.append({"pitch": p, "start": onset, "dur": EIGHTH,
                        "vel": int(78 + 22 * (0.5 + 0.5 * np.sin(2 * np.pi * frac))),
                        "bar": bar, "v_reset": v_reset})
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
    comp.create_matrix(num_voices=1, num_sections=len(LOGICAL_SECTIONS))
    comp.add_voice("RawLead", program=VIOLIN.midi_program, channel=0)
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
            s = int(round(e["start"]))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=s, end_tick=s + EIGHTH))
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
    """Violin fiddle: FHN spike train, chord-tone snapped + 8th-grid locked."""
    events = []
    seen = set()
    for bar in range(TOTAL_BARS):
        spikes = fhn_bar(eps_for_bar(bar))
        reg = _lead_reg_offset(bar)
        ct = chord_tones(DEGREES[bar], LEAD_LO, LEAD_HI)
        deg = 0
        direction = 1 if bar < 16 else -1
        for k, (frac, v_reset) in enumerate(spikes):
            step = direction if (k % 3 != 0) else -2 * direction
            deg = (deg + step) % 7
            raw_note = diatonic(deg, LEAD_TONIC) + reg
            # STRICT: snap to the bar's chord tones (in-scale AND in-chord)
            p = min(ct, key=lambda t: abs(t - raw_note))
            p = to_register(p, LEAD_LO, LEAD_HI)
            onset = snap_grid(bar * BAR + frac * BAR)
            onset = min(onset, (bar + 1) * BAR - EIGHTH)   # clamp within bar
            if onset in seen:                              # drop 8th collisions
                continue
            seen.add(onset)
            vel = 88 if frac < 0.55 else (78 + (k % 2) * 6)
            events.append(MusicEvent(pitch=p, volume=vel, start_tick=onset,
                                     end_tick=min(TOTAL_TICKS, onset + EIGHTH)))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_rhythm():
    """Acoustic guitar: strummed triads (8ths, root+3rd+5th)."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        root = to_register(diatonic(d - 1, 50), RHY_LO, RHY_HI)   # tonic D3
        third_iv = 4 if QUALITY[d][1] == 4 else 3
        third = to_register(root + third_iv, RHY_LO, RHY_HI)
        fifth_iv = chord_interval(d, 2)
        fifth = to_register(root + fifth_iv, RHY_LO, RHY_HI)
        chord = sorted({root, third, fifth})
        t0 = bar * BAR
        for b8 in range(8):
            t = t0 + b8 * EIGHTH
            vel = 72 if b8 % 2 == 0 else 58
            for n in chord:
                events.append(MusicEvent(pitch=n, volume=vel, start_tick=t,
                                         end_tick=t + 200))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_bass():
    """Double bass: root on 1&3, fifth on 2&4, stepwise approach on beat 4."""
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
        for beat in range(4):
            t = t0 + beat * QUARTER
            note = root if beat % 2 == 0 else fifth
            vel = 88 if beat == 0 else 72
            events.append(MusicEvent(pitch=note, volume=vel, start_tick=t,
                                     end_tick=t + 360))
        events.append(MusicEvent(pitch=approach, volume=58,
                                 start_tick=t0 + 1680, end_tick=t0 + 1860))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_pad():
    """Accordion: sustained whole-bar triad."""
    events = []
    for bar in range(TOTAL_BARS):
        d = DEGREES[bar]
        v = voicing(d, PAD_LO, PAD_HI, 3)
        t0 = bar * BAR
        for n in v:
            events.append(MusicEvent(pitch=n, volume=50, start_tick=t0,
                                     end_tick=t0 + 1700))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_drums():
    """Light folk groove: kick 1&3, side-stick 2&4, soft 8th hats."""
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        for beat in (0, 2):
            events.append(MusicEvent(pitch=36, volume=70, start_tick=t0 + beat * QUARTER,
                                     end_tick=t0 + beat * QUARTER + 40))
        for beat in (1, 3):
            events.append(MusicEvent(pitch=37, volume=54, start_tick=t0 + beat * QUARTER,
                                     end_tick=t0 + beat * QUARTER + 30))
        for off in range(8):
            events.append(MusicEvent(pitch=42, volume=38, start_tick=t0 + off * EIGHTH,
                                     end_tick=t0 + off * EIGHTH + 30))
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
    raw_events = build_raw_lead()
    print("Phase-1 raw lead events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 323 (phase=1 raw, method 037 FHN neural spiking)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": "strophic (8+8+8+8 = 32 bars)", "style": STYLE,
                    "method": "037 FHNS (FitzHugh-Nagumo neural spiking)",
                    "fhn": {"I": FHN_I, "a": FHN_A, "b": FHN_B,
                            "eps_by_verse": _EPS_BY_VERSE}},
        notes="Raw FHN spike-train -> diatonic run, off-grid float onsets + "
              "reset-voltage chromatic jitter, single voice, pre-rules.")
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
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    scale_v, chord_v = count_violations(pitched)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    print(f"STRICT scale violations: {scale_v}  chord violations: {chord_v}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert scale_v == 0, f"scale violations: {scale_v}"
    assert chord_v == 0, f"chord violations: {chord_v}"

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
        "Lead": VIOLIN.humanize_dna,
        "Rhythm": ACOUSTIC_GUITAR.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
        "Pad": ACCORDION.humanize_dna,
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

    prov_params = {
        "bpm": BPM, "key": "D", "mode": "ionian", "style": STYLE,
        "form": "strophic (8+8+8+8 = 32 bars)", "bars": TOTAL_BARS,
        "method": "037 FHNS", "layer": "concrete", "paradigm": "Nature-Led",
        "harmonizer": "chordarp (template; folk->pop I-V-vi-IV)",
        "progression": [DEGREE_NAMES[d] for d in DEGREES],
        "fhn": {"I": FHN_I, "a": FHN_A, "b": FHN_B,
                "eps_by_verse": _EPS_BY_VERSE},
        "voices": [[v, n, o.midi_program] for v, n, o in [
            ("Lead", "Violin", VIOLIN),
            ("Rhythm", "Acoustic Guitar", ACOUSTIC_GUITAR),
            ("Bass", "Double Bass", DOUBLE_BASS),
            ("Pad", "Accordion", ACCORDION),
            ("Drums", "Drum Kit", DRUM_KIT)]],
        "humanize_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
    }
    write_provenance(
        perfect_path, AI_ASSISTED,
        "musicom composition 323 (phase=2 strict chord discipline) (method 037 FHNS)",
        sources=[phase1_mid],
        parameters=dict(prov_params, phase=2, version="perfect",
                        off_grid=0, scale_violations=0, chord_violations=0),
        notes="Grid-locked perfect layer (32-bar folk, 5 voices).")
    write_provenance(
        humanized_path, AI_ASSISTED,
        "musicom composition 323 (phase=2 + humanization) (method 037 FHNS)",
        sources=[perfect_path],
        parameters=dict(prov_params, phase=2, version="humanized",
                        humanize_seed=hz_seed, humanize_stats=_hz_stats()),
        notes="Humanized layer (style folk + per-instrument DNA).")

    for p in (phase1_mid, perfect_path, humanized_path):
        assert os.path.getsize(p) > 40, f"empty/corrupt: {p}"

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
        "generator": "musicom composition agent (nightly) 2026-12-01",
        "classification": "ai-assisted",
    })
    with open(os.path.join(BASE, "provenance.json"), "w") as f:
        json.dump(root_prov, f, indent=2, default=str)

    summary = {
        "style": STYLE, "genre": GENRE, "project": PROJECT,
        "method": "037 FHNS", "layer": "concrete", "form": "strophic",
        "key": KEY_NAME, "bpm": BPM, "bars": TOTAL_BARS,
        "progression": [DEGREE_NAMES[d] for d in DEGREES],
        "fhn_eps": _EPS_BY_VERSE,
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

    print("LEAD:", len(vmap["Lead"]), "RHYTHM:", len(vmap["Rhythm"]),
          "BASS:", len(vmap["Bass"]), "PAD:", len(vmap["Pad"]),
          "DRUMS:", len(vmap["Drums"]))


if __name__ == "__main__":
    main()
