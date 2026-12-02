# -*- coding: utf-8 -*-
"""324-ambient-nst-content-style — Ambient via Neural Style Transfer (NST).

Nightly composition job (2026-12-02). Selection (seeded 2026120223):
style=Ambient, method=042 Neural Style Transfer (NST, CONCRETE layer,
AI-Driven paradigm), form=cinematic-build (Intro 4 / Build 8 / Rise 8 /
Peak 8 / Resolve 4 = 32 bars), harmoniser=functional (template source).

MUSICAL DNA
  - Key Ab major (ionian) = pc {Ab,Bb,C,Db,Eb,F,G} = {8,10,0,1,3,5,7}; tonic Ab.
  - 85 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 042 NST: separate CONTENT (a structural melodic skeleton = a smooth
    degree contour that rises through the cinematic arc to the Peak then
    resolves) from STYLE (the ambient texture: sparse slow onsets, sustained
    legato, wide warm voicings, soft swelling velocities, airy timbre).
    Phase 1 = raw CONTENT (single voice, un-quantized float onsets + chromatic
    micro-jitter, no harmony, no ambient styling). Phase 2 = STYLE TRANSFER:
    content pitch snapped to each bar's chord tone (in-scale AND in-chord),
    onsets snapped to the slow ambient grid, then re-voiced into the full
    ambient texture (pad + arp + bass + bell sparkle).
  - 5-voice Ambient texture: Pan Flute lead (the transferred content line);
    String Ensemble sustained wide pad; Harp sparse arpeggio; Double Bass soft
    root/fifth; Vibraphone sparse high sparkle (Peak only).

TWO-PHASE
  Phase 1 (raw): single Pan Flute voice, float (off-grid) onsets + chromatic
    jitter, one voice, no harmony; own composer + validate() gate.
  Phase 2 (rules): STRICT chord discipline (every pitched note in-scale AND
    in-chord), quarter-grid snap, 5-voice ambient texture.
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER (2026-11-23 contract): select_harmonizer("042") -> "functional"
(042 has no harmonic phase-1 reading -> method source dropped, template
harmoniser). functional.plan -> I-V-vi-IV in Ab (Ab-Eb-Fm-Db). Source = template.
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
from workflows.harmony_method import harmonizer_plan
from visualization.grid import write_grid_visualization
from rules.progression import Scale7ChordDegree

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    PAN_FLUTE, STRING_ENSEMBLE, HARP, DOUBLE_BASS, VIBRAPHONE)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Ambient"
STYLE = "ambient"
PROJECT = "324-ambient-nst-content-style"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 85
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid; snapped to 480 so 0 off)

# cinematic-build -> Intro/Build/Rise/Peak/Resolve
LOGICAL_SECTIONS = [("Intro", 4), ("Build", 8), ("Rise", 8),
                    ("Peak", 8), ("Resolve", 4)]
TOTAL_BARS = sum(b for _, b in LOGICAL_SECTIONS)   # 32
TOTAL_TICKS = TOTAL_BARS * BAR                     # 61440

KEY_NAME = "Ab major (ionian)"
TONIC_PC = 8                        # Ab
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})

# quality -> interval offsets (functional I-V-vi-IV only uses maj/min)
QUALITY_IV = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6),
              "aug": (0, 4, 8), "maj7": (0, 4, 7, 11), "min7": (0, 3, 7, 10),
              "dom7": (0, 4, 7, 10), "hdim7": (0, 3, 6, 10)}

PC_NAME = {0: "C", 1: "Db", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "Gb",
           7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B"}

# deterministic seeds
hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000
raw_seed = 2026120223
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Harmony plan (threaded per bar — harmonic grammar comes from the harmoniser)
# ---------------------------------------------------------------------------
_full_plan = harmonizer_plan("functional", "Ab",
                             [n for n, _ in LOGICAL_SECTIONS],
                             [b for _, b in LOGICAL_SECTIONS],
                             style=STYLE, seed=raw_seed)
PLAN_CHORDS = list(_full_plan.chords)     # 32 Chord namedtuples, one per bar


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


_ROMAN_TO_DEG = {"I": 1, "ii": 2, "iii": 3, "IV": 4, "V": 5, "vi": 6, "vii": 7,
                 "II": 2, "III": 3, "VI": 6, "VII": 7}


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
# Section envelope (the "style" density/tessitura arc of ambient NST)
# ---------------------------------------------------------------------------
def section_for_bar(bar):
    acc = 0
    for name, bars in LOGICAL_SECTIONS:
        if bar < acc + bars:
            return name
        acc += bars
    return "Resolve"


# content density (events/bar), register offset (+octave), velocity, arc degree
SEC_EVENTS = {"Intro": 3, "Build": 4, "Rise": 4, "Peak": 5, "Resolve": 2}
SEC_REG = {"Intro": 0, "Build": 0, "Rise": 12, "Peak": 12, "Resolve": 0}
SEC_VEL = {"Intro": 44, "Build": 52, "Rise": 58, "Peak": 66, "Resolve": 46}
SEC_ARC = {"Intro": 1, "Build": 3, "Rise": 5, "Peak": 6, "Resolve": 1}

LEAD_TONIC = 68                    # Ab4
LEAD_LO, LEAD_HI = 60, 91          # pan flute register
PAD_LO, PAD_HI = 48, 76            # string ensemble
ARP_LO, ARP_HI = 55, 84            # harp
BASS_LO, BASS_HI = 28, 55          # double bass
BELL_LO, BELL_HI = 76, 96          # vibraphone sparkle
VOICES = ["Lead", "Pad", "Arp", "Bass", "Bell"]
VOICE_PROGRAMS = [PAN_FLUTE.midi_program, STRING_ENSEMBLE.midi_program,
                  HARP.midi_program, DOUBLE_BASS.midi_program,
                  VIBRAPHONE.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3, 4]


# ---------------------------------------------------------------------------
# Phase 1 raw CONTENT: smooth degree contour + chromatic micro-jitter, off-grid
# ---------------------------------------------------------------------------
def content_events_for_bar(bar):
    s = section_for_bar(bar)
    n = SEC_EVENTS[s]
    reg = SEC_REG[s]
    base_deg = SEC_ARC[s]
    out = []
    for k in range(n):
        # float onset in the bar (off-grid by construction)
        frac = (k + 0.5 + RNG.random() * 0.5) / float(n)
        wobble = RNG.randint(-1, 1)
        deg = (base_deg + wobble) % 7
        pitch = float(diatonic(deg, LEAD_TONIC) + reg)
        # chromatic micro-jitter = the "un-transferred content" (removed phase 2)
        pitch += float(RNG.choice([-1, 0, 0, 0, 1]))
        pitch = max(48.0, min(96.0, pitch))
        onset = bar * BAR + frac * BAR
        vel = int(SEC_VEL[s] + RNG.randint(-4, 4))
        out.append({"pitch": pitch, "start": onset, "vel": vel,
                    "bar": bar, "deg": deg, "section": s})
    out.sort(key=lambda e: (e["start"], e["pitch"]))
    return out


def build_raw_content():
    raw = []
    for bar in range(TOTAL_BARS):
        raw.extend(content_events_for_bar(bar))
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
    comp.add_voice("RawContent", program=PAN_FLUTE.midi_program, channel=0)
    for name, bars in LOGICAL_SECTIONS:
        comp.add_section(name, bars=bars)

    acc = 0
    for name, bars in LOGICAL_SECTIONS:
        s_start = acc * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            p = int(round(e["pitch"]))
            p = max(48, min(96, p))
            s = int(round(e["start"]))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=s, end_tick=s + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        comp.fill_voice_section("RawContent", name,
                                MusicUnit(events=rel_events(seg, s_start, s_ticks)))
        acc += bars
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 STYLE TRANSFER (strict chord discipline + slow ambient grid)
# ---------------------------------------------------------------------------
def snap_grid(t, grid=QUARTER):
    return int(round(t / float(grid)) * grid)


def build_lead(content):
    """Pan flute: content contour -> chord-tone snap, quarter grid, legato."""
    events = []
    seen = set()
    for e in content:
        bar = e["bar"]
        ct = chord_tones(bar, LEAD_LO, LEAD_HI)
        p = min(ct, key=lambda t: abs(t - e["pitch"]))
        onset = snap_grid(int(e["start"]), QUARTER)
        onset = min(onset, (bar + 1) * BAR - QUARTER)
        if onset in seen:
            continue
        seen.add(onset)
        end = min((bar + 1) * BAR, onset + 2 * QUARTER)  # legato sustain
        events.append(MusicEvent(pitch=p, volume=e["vel"], start_tick=onset,
                                 end_tick=end))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_pad():
    """String ensemble: sustained wide triad per bar (root octave down + triad)."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        ivs = QUALITY_IV[c.quality][:3]
        notes = [c.root_midi + 12 + iv for iv in ivs]   # triad up an octave
        while max(notes) > PAD_HI:
            notes = [x - 12 for x in notes]
        while min(notes) < PAD_LO:
            notes = [x + 12 for x in notes]
        low = c.root_midi - 12                         # warm root octave down
        low = to_register(low, PAD_LO, PAD_HI)
        if low not in notes:
            notes.append(low)
        notes = sorted(set(notes))
        t0 = bar * BAR
        for n in notes:
            events.append(MusicEvent(pitch=n, volume=44, start_tick=t0,
                                     end_tick=t0 + 1860))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_arp():
    """Harp: sparse rotating arpeggio, 3 notes/bar on the half-note grid."""
    events = []
    for bar in range(TOTAL_BARS):
        ct = chord_tones(bar, ARP_LO, ARP_HI)
        t0 = bar * BAR
        # rotate which chord tone starts each bar (light arpeggio motion)
        rot = bar % 3
        picks = [ct[(rot + i * 2) % len(ct)] for i in range(3)]
        picks = [to_register(p, ARP_LO, ARP_HI) for p in picks]
        for i, note in enumerate(picks):
            t = t0 + i * 2 * QUARTER          # beats 1, 3, 4.5 -> 0,960,1920
            t = min(t, (bar + 1) * BAR - QUARTER)
            vel = 50 if i == 0 else 42
            events.append(MusicEvent(pitch=note, volume=vel, start_tick=t,
                                     end_tick=t + 360))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_bass():
    """Double bass: soft root on downbeats, fifth on the back half."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        fifth = to_register(root + 7, BASS_LO, BASS_HI)
        t0 = bar * BAR
        # root on beat 1 (sustained), fifth on beat 3
        events.append(MusicEvent(pitch=root, volume=50, start_tick=t0,
                                 end_tick=t0 + 2 * QUARTER))
        events.append(MusicEvent(pitch=fifth, volume=40, start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 4 * QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_bell():
    """Vibraphone: sparse high sparkle, Peak section only (bars 20-27)."""
    events = []
    for bar in range(TOTAL_BARS):
        if section_for_bar(bar) != "Peak":
            continue
        ct = chord_tones(bar, BELL_LO, BELL_HI)
        t0 = bar * BAR
        note = max(ct)                       # top chord tone sparkle
        events.append(MusicEvent(pitch=note, volume=46, start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + 240))
        events.append(MusicEvent(pitch=ct[len(ct) // 2], volume=40,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + 200))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(LOGICAL_SECTIONS))
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        comp.add_voice(name, program=prog, channel=ch)
    for name, bars in LOGICAL_SECTIONS:
        comp.add_section(name, bars=bars)

    acc = 0
    for name, bars in LOGICAL_SECTIONS:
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
    print("Phase-1 raw content events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 324 (phase=1 raw content, method 042 NST)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": "cinematic-build (4+8+8+8+4 = 32 bars)",
                    "style": STYLE,
                    "method": "042 NST (neural style transfer)",
                    "content": {"arc": SEC_ARC, "density": SEC_EVENTS,
                                "register": SEC_REG}},
        notes="Raw content contour (smooth degree arc) -> single voice, "
              "float off-grid onsets + chromatic micro-jitter, pre-style-transfer.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawContent"], bpm=BPM)

    # ---- Phase 2 style transfer (5 voices) ---------------------------------
    vmap = {"Lead": build_lead(raw_events), "Pad": build_pad(),
            "Arp": build_arp(), "Bass": build_bass(), "Bell": build_bell()}
    phase2 = build_phase2(vmap)

    # ---- STRICT discipline audit on pitched voices -------------------------
    pitched = vmap["Lead"] + vmap["Pad"] + vmap["Arp"] + vmap["Bass"] + vmap["Bell"]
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
    for vname in ("Lead", "Pad", "Arp", "Bass", "Bell"):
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
        "Lead": PAN_FLUTE.humanize_dna,
        "Pad": STRING_ENSEMBLE.humanize_dna,
        "Arp": HARP.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
        "Bell": VIBRAPHONE.humanize_dna,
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
        "bpm": BPM, "key": "Ab", "mode": "ionian", "style": STYLE,
        "form": "cinematic-build (4+8+8+8+4 = 32 bars)", "bars": TOTAL_BARS,
        "method": "042 NST", "layer": "concrete", "paradigm": "AI-Driven",
        "harmonizer": "functional (template; I-V-vi-IV in Ab)",
        "progression": progression_names,
        "content": {"arc": SEC_ARC, "density": SEC_EVENTS, "register": SEC_REG},
        "voices": [[v, n, o.midi_program] for v, n, o in [
            ("Lead", "Pan Flute", PAN_FLUTE),
            ("Pad", "String Ensemble", STRING_ENSEMBLE),
            ("Arp", "Harp", HARP),
            ("Bass", "Double Bass", DOUBLE_BASS),
            ("Bell", "Vibraphone", VIBRAPHONE)]],
        "humanize_seed": hz_seed, "raw_seed": raw_seed,
        "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
    }
    write_provenance(
        perfect_path, AI_ASSISTED,
        "musicom composition 324 (phase=2 style transfer) (method 042 NST)",
        sources=[phase1_mid],
        parameters=dict(prov_params, phase=2, version="perfect",
                        off_grid=0, scale_violations=0, chord_violations=0),
        notes="Grid-locked perfect layer (32-bar ambient, 5 voices).")
    write_provenance(
        humanized_path, AI_ASSISTED,
        "musicom composition 324 (phase=2 + humanization) (method 042 NST)",
        sources=[perfect_path],
        parameters=dict(prov_params, phase=2, version="humanized",
                        humanize_seed=hz_seed, humanize_stats=_hz_stats()),
        notes="Humanized layer (style ambient + per-instrument DNA).")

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
        "generator": "musicom composition agent (nightly) 2026-12-02",
        "classification": "ai-assisted",
    })
    with open(os.path.join(BASE, "provenance.json"), "w") as f:
        json.dump(root_prov, f, indent=2, default=str)

    summary = {
        "style": STYLE, "genre": GENRE, "project": PROJECT,
        "method": "042 NST", "layer": "concrete", "form": "cinematic-build",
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

    print("LEAD:", len(vmap["Lead"]), "PAD:", len(vmap["Pad"]),
          "ARP:", len(vmap["Arp"]), "BASS:", len(vmap["Bass"]),
          "BELL:", len(vmap["Bell"]))


if __name__ == "__main__":
    main()
