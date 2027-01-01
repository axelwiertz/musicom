# -*- coding: utf-8 -*-
"""379-african-contour-extension -- African style / ABSTRACT layer extension.

Rework + extension of 105-african-contour (Method 095 Contour Theory
Composition). Identity preserved: C major pentatonic {0,2,4,7,9}, kalimba/flute/
marimba/bass/djembe African call-and-response, BPM 112, 4/4, 480 TPB.

Extension deltas vs 105:
  * form 24 bars -> 32 bars (8 sections x 4 bars: adds Interlude + Cascade)
  * contour vocabulary 6 -> 8 (adds plateau [++0], zag [-+-])
  * register arc wider C4..C6 + low C3 outro; density arc up to 3 motifs/bar
  * harmony now engine-generated: select_harmonizer + harmonizer_plan
    (seeded tonal-gravity walk) -> per-bar pentatonic palette realization
  * 6th voice "Pad" voiced from voice_harmonizer (NOT hand-rolled)
  * two-tier pitch discipline: strong->scale+chord, weak->scale (ScaleQuantizer)
  * dual-version render (perfect + humanized) via workflows.humanize.export_dual
"""

import os
import sys
import json

import numpy as np

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.provenance import write_provenance, AI_ASSISTED
from visualization.grid import write_grid_visualization
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, compose_order_for, voice_harmonizer,
)
from workflows.selector import generative_signature
from workflows.humanize import export_dual
from sound.synthesis.scale_quantizer import ScaleQuantizer, classify_weight, STRONG_GRID

INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import KALIMBA, FLUTE, MARIMBA, DOUBLE_BASS, DRUM_KIT  # noqa: E402
from Percussion.drum_kit.drum_kit import KIT  # noqa: E402

SEED = 379
METHOD_ID = "095"
STYLE = "African"

PROJ = "/opt/data/repos/musicom/projects/Styles/African/379-african-contour-extension"
MIDI_DIR = os.path.join(PROJ, "MIDI")
AUDIO_DIR = os.path.join(PROJ, "Audio")
ANALYSIS_DIR = os.path.join(PROJ, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 112
TPB = 480
BPB = 4
GRID16 = 120
BAR_TICKS = TPB * BPB                       # 1920
STRONG = STRONG_GRID["4/4"]                 # (0, 960)

SECTIONS = ["Intro", "Theme", "Variation", "Development",
            "Interlude", "Climax", "Cascade", "Outro"]
BARS_PER_SECTION = 4
N_SECTIONS = len(SECTIONS)                  # 8
N_BARS = N_SECTIONS * BARS_PER_SECTION      # 32
SECTION_TICKS = BAR_TICKS * BARS_PER_SECTION  # 7680
TOTAL_TICKS = SECTION_TICKS * N_SECTIONS    # 61440

SCALE_PCS = (0, 2, 4, 7, 9)                 # C major pentatonic
PENT = [0, 2, 4, 7, 9]

# ---------------------------------------------------------------- contour
class CSeg:
    def __init__(self, ranks):
        self.ranks = list(ranks)
        self.n = len(self.ranks)
        assert sorted(self.ranks) == list(range(self.n)), self.ranks

    def cas(self):
        out = []
        for a, b in zip(self.ranks, self.ranks[1:]):
            out.append("+" if b > a else ("-" if b < a else "0"))
        return out

    def invert(self):
        return CSeg([self.n - 1 - r for r in self.ranks])

    def retrograde(self):
        return CSeg(list(reversed(self.ranks)))

    def transform(self, t):
        if t == "I":
            return self.invert()
        if t == "R":
            return self.retrograde()
        if t == "RI":
            return self.retrograde().invert()
        return self

VOCAB4 = {
    "oscillate": CSeg([0, 3, 1, 2]),   # + - +
    "arch":      CSeg([0, 2, 3, 1]),   # + + -
    "valley":    CSeg([2, 1, 0, 3]),   # - - +
    "chaos":     CSeg([1, 3, 0, 2]),   # + - +
    "slide":     CSeg([0, 3, 2, 1]),   # + - -   (new)
    "rising":    CSeg([0, 1, 2, 3]),   # + + +
    "zag":       CSeg([3, 0, 2, 1]),   # - + -   (new)
    "falling":   CSeg([3, 2, 1, 0]),   # - - -
}
SECTION_TEMPLATES = ["oscillate", "arch", "valley", "chaos",
                     "slide", "rising", "zag", "falling"]
DENSITY = {0: 1, 1: 2, 2: 2, 3: 2, 4: 2, 5: 3, 6: 2, 7: 1}
REGISTER_BASE = {0: 60, 1: 60, 2: 60, 3: 72, 4: 72, 5: 84, 6: 72, 7: 48}
TRANSFORMS = ["id", "I", "R", "RI"]

FULL_GRID = [0, 4, 10, 14]
HALF_GRIDS = ([0, 3, 5, 7], [8, 11, 13, 15])
THREE_GRIDS = ([0, 2, 4, 6], [5, 7, 9, 11], [10, 12, 14, 15])


def lead_motifs(s_idx, bar_in_sec):
    ptype = SECTION_TEMPLATES[s_idx]
    seed = VOCAB4[ptype]
    n = DENSITY[s_idx]
    out = []
    for m in range(n):
        tf_idx = (s_idx * 3 + bar_in_sec * 2 + m) % 4
        tf = TRANSFORMS[tf_idx]
        out.append((seed.transform(tf), tf))
    return out


def motif_onsets(bar_in_sec, motif_idx, n_motifs):
    if n_motifs == 1:
        return FULL_GRID
    if n_motifs == 2:
        return HALF_GRIDS[motif_idx]
    return THREE_GRIDS[motif_idx]


# ---------------------------------------------------------------- harmonizer
import random as _pyrandom                                  # noqa: E402

_harm_rng = _pyrandom.Random(SEED)
HARMONIZER = select_harmonizer(METHOD_ID, _harm_rng)
COMPOSE_ORDER = compose_order_for(HARMONIZER)
_hv = voice_harmonizer(HARMONIZER)
PLAN = harmonizer_plan(HARMONIZER, key="C", section_names=SECTIONS,
                       bars_per=[BARS_PER_SECTION] * N_SECTIONS,
                       style=STYLE, seed=SEED)

PALETTES = {"C": (0, 4, 7, 9), "D": (2, 4, 7, 9), "Am": (9, 0, 2, 4), "G": (7, 9, 0, 2)}
PALETTE_ROOT_PC = {"C": 0, "D": 2, "Am": 9, "G": 7}


def palette_name_for_root_pc(pc):
    def d(n):
        return min(abs(pc - PALETTE_ROOT_PC[n]), 12 - abs(pc - PALETTE_ROOT_PC[n]))
    return min(PALETTE_ROOT_PC, key=d)


def bar_palette(bar):
    chord = PLAN.chord_at(bar)
    root_pc = chord.root_midi % 12
    name = palette_name_for_root_pc(root_pc)
    return name, PALETTES[name], chord


def bar_chord_tones(bar, lo=48, hi=96):
    name, pcs, _ = bar_palette(bar)
    out = []
    for pc in pcs:
        for octv in range(2, 10):
            p = octv * 12 + pc
            if lo <= p <= hi:
                out.append(p)
    return sorted(set(out))


# ---------------------------------------------------------------- quantizer
SQ = ScaleQuantizer(root=60, scale="pentatonic")


def tiered_lead(raw_pitch, onset_tick, bar):
    weight = classify_weight(onset_tick, STRONG, BAR_TICKS)
    tones = bar_chord_tones(bar) if weight == "strong" else None
    p = SQ.tiered_quantize(float(raw_pitch), weight=weight, chord_tones=tones)
    return int(p), weight


# ---------------------------------------------------------------- phase 1
def generate_phase1():
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    comp.add_voice("RawKalimba", program=KALIMBA.midi_program, channel=0)
    rng1 = np.random.default_rng(SEED + 1)
    pairs = []

    for s_idx, s_name in enumerate(SECTIONS):
        comp.add_section(s_name, bars=BARS_PER_SECTION)
        events = []
        base = REGISTER_BASE[s_idx]
        for bar_in_sec in range(BARS_PER_SECTION):
            bar_start = bar_in_sec * BAR_TICKS
            motifs = lead_motifs(s_idx, bar_in_sec)
            for m_idx, (cseg, tf) in enumerate(motifs):
                onsets = motif_onsets(bar_in_sec, m_idx, len(motifs))
                for i, r in enumerate(cseg.ranks):
                    raw_pitch = base + 2 * r                    # whole-tone raw
                    jitter = int(rng1.integers(-30, 31))
                    t_onset = bar_start + onsets[i] * GRID16 + jitter
                    t_onset = max(1, min(t_onset, SECTION_TICKS - 2))
                    dur = int(rng1.integers(150, 260))
                    end_t = min(t_onset + dur, SECTION_TICKS - 1)
                    events.append(MusicEvent(pitch=raw_pitch, volume=70 + 6 * r,
                                             start_tick=t_onset, end_tick=end_t))
                    pairs.append((s_idx, bar_in_sec))
        events.sort(key=lambda e: (e.start_tick, e.end_tick))
        events.append(MusicEvent(pitch=0, volume=0,
                                 start_tick=SECTION_TICKS - 1, end_tick=SECTION_TICKS))
        comp.fill_voice_section("RawKalimba", s_name, MusicUnit(events=events))

    ok, msg = comp.validate()
    assert ok, f"phase1 validate failed: {msg}"
    p = os.path.join(MIDI_DIR, "379-african-contour-extension-phase1.mid")
    comp.to_midi(p)
    assert os.path.getsize(p) > 40
    write_provenance(p, classification=AI_ASSISTED,
                     generator="musicom.workflows.unitmatrix_composer",
                     parameters={"project": "379-african-contour-extension",
                                 "phase": 1, "style": STYLE, "method": METHOD_ID,
                                 "layer": "abstract", "key": "C major pentatonic",
                                 "bpm": BPM, "bars": N_BARS, "seed": SEED})
    print("phase1:", p, os.path.getsize(p))
    return p


# ---------------------------------------------------------------- phase 2
def seal(ev_list):
    clamped = []
    for e in ev_list:
        st = min(e.start_tick, SECTION_TICKS - 1)
        en = min(max(e.end_tick, st + 1), SECTION_TICKS)
        clamped.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                                  start_tick=st, end_tick=en))
    clamped.sort(key=lambda e: (e.start_tick, e.end_tick))
    clamped.append(MusicEvent(pitch=0, volume=0,
                              start_tick=SECTION_TICKS - 1, end_tick=SECTION_TICKS))
    return MusicUnit(events=clamped)


def generate_phase2():
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=6, num_sections=N_SECTIONS)
    comp.add_voice("Kalimba", program=KALIMBA.midi_program, channel=0)
    comp.add_voice("Flute", program=FLUTE.midi_program, channel=1)
    comp.add_voice("Marimba", program=MARIMBA.midi_program, channel=2)
    comp.add_voice("Pad", program=90, channel=3)
    comp.add_voice("Bass", program=DOUBLE_BASS.midi_program, channel=4)
    comp.add_voice("Drums", program=0, channel=9)

    for s_idx, s_name in enumerate(SECTIONS):
        comp.add_section(s_name, bars=BARS_PER_SECTION)
        kalimba_events, flute_events, marimba_events = [], [], []
        pad_events, bass_events, drum_events = [], [], []
        base = REGISTER_BASE[s_idx]

        # ---- Pad voice: from the harmonizer (voice_harmonizer.voice) --------
        sub = PLAN.slice(s_idx * BARS_PER_SECTION, BARS_PER_SECTION)
        for e in _hv.voice(sub, key="C", seed=SEED + s_idx):
            bar = s_idx * BARS_PER_SECTION + (e.start_tick // BAR_TICKS)
            tones = bar_chord_tones(bar)
            p = SQ.tiered_quantize(float(e.pitch), weight="strong", chord_tones=tones)
            pad_events.append(MusicEvent(pitch=int(p), volume=46,
                                         start_tick=e.start_tick, end_tick=e.end_tick))

        for bar_in_sec in range(BARS_PER_SECTION):
            bar_start = bar_in_sec * BAR_TICKS
            bar = s_idx * BARS_PER_SECTION + bar_in_sec
            pname, pal_pcs, chord = bar_palette(bar)
            motifs = lead_motifs(s_idx, bar_in_sec)

            # ---- 1. Kalimba lead (two-tier snap) ----
            for m_idx, (cseg, tf) in enumerate(motifs):
                onsets = motif_onsets(bar_in_sec, m_idx, len(motifs))
                for i, r in enumerate(cseg.ranks):
                    t_onset = bar_start + onsets[i] * GRID16
                    raw = base + PENT[r]
                    p, _w = tiered_lead(raw, t_onset, bar)
                    p = max(48, min(96, p))
                    kalimba_events.append(MusicEvent(
                        pitch=p, volume=70 + 6 * r,
                        start_tick=t_onset, end_tick=t_onset + 200))

            # ---- 2. Flute call/response (inverted contour, upper register) ----
            cseg = motifs[0][0]
            inv = cseg.invert()
            sr = sorted(inv.ranks)
            order = [sr[-1], sr[len(sr) // 2], sr[0]]
            base_hi = max(72, min(84, base + 24))
            tones = bar_chord_tones(bar)
            for i, r in enumerate(order):
                t_onset = bar_start + [8, 11, 14][i] * GRID16
                raw = base_hi + PENT[r]
                p = SQ.tiered_quantize(float(raw), weight="strong", chord_tones=tones)
                p = max(72, min(96, int(p)))
                flute_events.append(MusicEvent(
                    pitch=p, volume=82 - i * 6,
                    start_tick=t_onset, end_tick=t_onset + 360))

            # ---- 3. Marimba 3-3-2 bell (chord tones) ----
            bell = [0, 3, 6, 8, 11, 14]
            tones_sorted = sorted(bar_chord_tones(bar))
            low = min((t for t in tones_sorted if t >= 55), default=tones_sorted[len(tones_sorted) // 2])
            high = min((t for t in tones_sorted if t >= base), default=tones_sorted[-1])
            for i, pos in enumerate(bell):
                t_onset = bar_start + pos * GRID16
                p = low if i % 2 == 0 else high
                marimba_events.append(MusicEvent(
                    pitch=p, volume=90 if i % 2 == 0 else 74,
                    start_tick=t_onset, end_tick=t_onset + 140))

            # ---- 4. Bass root + fifth (chord-tone snapped) ----
            root_pc = chord.root_midi % 12
            tones_low = sorted(t for t in bar_chord_tones(bar, lo=28, hi=52))
            if not tones_low:
                tones_low = [36, 43]
            bass_root = min(tones_low, key=lambda t: abs(t - (36 + root_pc)))
            bass_fifth = min(tones_low, key=lambda t: abs(t - (bass_root + 7)))
            if bass_fifth == bass_root:
                bass_fifth = tones_low[1] if len(tones_low) > 1 else bass_root + 7
            bass_events.append(MusicEvent(pitch=bass_root, volume=96,
                                          start_tick=bar_start,
                                          end_tick=bar_start + 900))
            bass_events.append(MusicEvent(pitch=bass_fifth, volume=84,
                                          start_tick=bar_start + 960,
                                          end_tick=bar_start + 960 + 900))

            # ---- 5. Djembe kit ----
            for pos in bell:
                drum_events.append(MusicEvent(pitch=KIT["cowbell"], volume=88,
                                              start_tick=bar_start + pos * GRID16,
                                              end_tick=bar_start + pos * GRID16 + 60))
            for pos in (0, 8):
                drum_events.append(MusicEvent(pitch=KIT["kick"], volume=100,
                                              start_tick=bar_start + pos * GRID16,
                                              end_tick=bar_start + pos * GRID16 + 120))
            for pos in (4, 12):
                drum_events.append(MusicEvent(pitch=KIT["snare"], volume=78,
                                              start_tick=bar_start + pos * GRID16,
                                              end_tick=bar_start + pos * GRID16 + 120))
            for pos in range(0, 16, 2):
                drum_events.append(MusicEvent(pitch=KIT["maracas"], volume=56,
                                              start_tick=bar_start + pos * GRID16,
                                              end_tick=bar_start + pos * GRID16 + 40))

        comp.fill_voice_section("Kalimba", s_name, seal(kalimba_events))
        comp.fill_voice_section("Flute", s_name, seal(flute_events))
        comp.fill_voice_section("Marimba", s_name, seal(marimba_events))
        comp.fill_voice_section("Pad", s_name, seal(pad_events))
        comp.fill_voice_section("Bass", s_name, seal(bass_events))
        comp.fill_voice_section("Drums", s_name, seal(drum_events))

    ok, msg = comp.validate()
    assert ok, f"phase2 validate failed: {msg}"

    grid_path = os.path.join(ANALYSIS_DIR, "grid_visualization.txt")
    write_grid_visualization(comp.matrix, grid_path, ticks_per_character=240,
                             voice_names=["Kalimba", "Flute", "Marimba", "Pad", "Bass", "Drums"],
                             bpm=BPM)

    perfect_path = os.path.join(MIDI_DIR, "379-african-contour-extension-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, "379-african-contour-extension-humanized.mid")

    instruments = {
        "Kalimba": KALIMBA.humanize_dna,
        "Flute": FLUTE.humanize_dna,
        "Marimba": MARIMBA.humanize_dna,
        "Pad": (None, 6.0, None, 0.02),
        "Bass": DOUBLE_BASS.humanize_dna,
        "Drums": DRUM_KIT.humanize_dna,
    }
    hz = export_dual(comp, perfect_path, humanized_path, style=STYLE,
                     seed=SEED, bpm=BPM, instruments=instruments)

    assert os.path.getsize(perfect_path) > 40
    assert os.path.getsize(humanized_path) > 40

    for pp, ph in ((perfect_path, 2), (humanized_path, 2)):
        write_provenance(pp, classification=AI_ASSISTED,
                         generator="musicom.workflows.unitmatrix_composer",
                         parameters={"project": "379-african-contour-extension",
                                     "phase": ph,
                                     "humanized": "humanized" in pp,
                                     "style": STYLE, "method": METHOD_ID,
                                     "layer": "abstract",
                                     "harmonizer": HARMONIZER,
                                     "compose_order": COMPOSE_ORDER,
                                     "key": "C major pentatonic",
                                     "bpm": BPM, "bars": N_BARS, "seed": SEED,
                                     "humanize_seed": SEED,
                                     "humanize_profiles": {k: v["profile"] for k, v in hz.items()}})

    print("phase2 perfect:", perfect_path, os.path.getsize(perfect_path))
    print("phase2 humanized:", humanized_path, os.path.getsize(humanized_path))
    print("humanize summary:", json.dumps({k: v["mean_abs_shift_ticks"] for k, v in hz.items()}))
    return perfect_path, humanized_path, hz


def main():
    p1 = generate_phase1()
    perfect, humanized, hz = generate_phase2()
    meta = {
        "project": "379-african-contour-extension",
        "style": STYLE, "method": METHOD_ID, "layer": "abstract",
        "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "generative_signature": generative_signature(METHOD_ID),
        "key": "C major pentatonic", "scale_pcs": list(SCALE_PCS),
        "bpm": BPM, "bars": N_BARS, "sections": SECTIONS,
        "seed": SEED, "next_mid": [x for x in PLAN.roots],
    }
    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print("done")


if __name__ == "__main__":
    main()
