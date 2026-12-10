# -*- coding: utf-8 -*-
"""336-cinematic-perlin-noise -- Cinematic via Perlin Noise Composition.

Nightly composition job (2026-12-10). Selection (seeded 2026121023):
style=Cinematic, method=040 Perlin Noise Composition (Perlin, CONCRETE layer,
Nature-Led paradigm — gradient-noise fBm fields), form=cinematic-build
(Intro 4 / Build 8 / Rise 8 / Peak 8 / Resolve 4 = 32 bars),
harmoniser=functional (template source; 040 phase-1 is a contour -> no
harmonic reading -> method-source dropped, template drawn), compose_order=
harmony-first, key=A major (ionian), 80 BPM.

MUSICAL DNA
  - Key A major (ionian) = pc {A,B,C#,D,E,F#,G#} = {9,11,1,2,4,6,8}; tonic A=9.
  - 80 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 040 Perlin: 1D gradient noise (permutation table + smoothstep) with
    fractional Brownian motion (fBm, 4 octaves). Six independently-seeded
    Perlin fields: pitch (lead contour), onset (phase-1 micro-jitter), velocity
    (dynamics), density (gating), bass (root/5th choice), shimmer (arp texture).
  - 4-voice Cinematic texture: Lead (Flute 74), Shimmer (Celesta 8),
    Harmony (String Ensemble 49 -- functional pad), Bass (Double Bass 32).

TWO-PHASE
  Phase 1 (raw): single flute lead, unquantized Perlin pitch contour (float),
    off-grid continuous onsets.
  Phase 2 (rules): 4-voice cinematic texture; lead/shimmer/bass snap to chord
    tones, 8th-grid snap, register enforcement; harmony voice = the functional
    harmoniser's voice() (sustained pad block per bar, close triad).
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER: select_harmonizer("040", Random(raw_seed)) -> "functional".
compose_order = harmony-first (plan established, lead/arp/bass derived).
"""

import json
import os
import sys
import hashlib
import random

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
    FLUTE, CELESTA, STRING_ENSEMBLE, DOUBLE_BASS)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Cinematic"
STYLE = "cinematic"
PROJECT = "336-cinematic-perlin-noise"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 80
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid)

KEY_NAME = "A major (ionian)"
TONIC_PC = 9                        # A
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {1,2,4,6,8,9,11}

PC_NAME = {0: "C", 1: "C#", 2: "D", 3: "D#", 4: "E", 5: "F", 6: "F#",
           7: "G", 8: "G#", 9: "A", 10: "A#", 11: "B"}

# deterministic seed
raw_seed = 2026121023
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> cinematic-build
_sections_built = form_to_sections(FORM)           # Intro4 Build8 Rise8 Peak8 Resolve4
SECTIONS = list(zip(_sections_built[0], _sections_built[1]))
TOTAL_BARS = sum(b for _, b in SECTIONS)           # 32
TOTAL_TICKS = TOTAL_BARS * BAR

# Harmoniser drawn on a DEDICATED seeded stream (not the pick_form RNG).
_harm_rng = random.Random(raw_seed)
_HARM = select_harmonizer("040", _harm_rng)        # -> functional
_ORDER = compose_order_for(_HARM)                  # -> harmony-first
HVOICE = voice_harmonizer(_HARM)                   # FunctionalHarmonizer instance

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

# Functional harmoniser: I-V-vi-IV tiled over 32 bars, forced V->I cadence.
_full_plan = harmonizer_plan(_HARM, "A",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style=STYLE, seed=raw_seed)
_PLAN_CHORDS = list(_full_plan.chords)
# cadence closure: last two bars -> V then I (already V? force explicitly)
from workflows.harmony_plan import Chord, HarmonyPlan  # noqa: E402
_PLAN_CHORDS[-2] = Chord(root_midi=64, quality="maj", degree="V")  # E
_PLAN_CHORDS[-1] = Chord(root_midi=57, quality="maj", degree="I")   # A
_full_plan = HarmonyPlan(chords=tuple(_PLAN_CHORDS))
PLAN_CHORDS = _PLAN_CHORDS

# Voices + instruments (registry)
VOICES = ["Lead", "Shimmer", "Harmony", "Bass"]
VOICE_PROGRAMS = [FLUTE.midi_program, CELESTA.midi_program,
                  STRING_ENSEMBLE.midi_program, DOUBLE_BASS.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3]


# ---------------------------------------------------------------------------
# Perlin noise core (method 040)
# ---------------------------------------------------------------------------
class Perlin1D(object):
    """1D gradient noise (permutation table + smoothstep) + fBm."""

    def __init__(self, seed):
        r = random.Random(seed)
        self.perm = list(range(256))
        r.shuffle(self.perm)
        self.perm = self.perm + self.perm
        self.grad = [r.uniform(-1.0, 1.0) for _ in range(256)]
        self.grad = self.grad + self.grad

    def noise(self, x):
        x0 = int(x) & 255
        x1 = (x0 + 1) & 255
        dx = x - int(x)
        u = dx * dx * (3.0 - 2.0 * dx)          # smoothstep
        g0 = self.grad[x0] * dx
        g1 = self.grad[x1] * (dx - 1.0)
        return g0 + u * (g1 - g0)

    def fbm(self, x, octaves=4):
        total = 0.0
        amp = 1.0
        freq = 1.0
        norm = 0.0
        for _ in range(octaves):
            total += amp * self.noise(x * freq)
            norm += amp
            amp *= 0.5
            freq *= 2.0
        return total / norm


P_PITCH = Perlin1D(raw_seed + 0)      # lead pitch contour
P_ONSET = Perlin1D(raw_seed + 1)      # phase-1 onset micro-jitter
P_VEL = Perlin1D(raw_seed + 2)        # dynamics / velocity
P_DENS = Perlin1D(raw_seed + 3)       # gating / rests
P_BASS = Perlin1D(raw_seed + 4)       # bass root/5th choice
P_SHIM = Perlin1D(raw_seed + 5)       # shimmer arp velocity

LEAD_LO, LEAD_HI = 62, 84             # flute sweet spot
SHIM_LO, SHIM_HI = 72, 96             # celesta sparkle
HARM_LO, HARM_HI = 55, 79             # string ensemble
BASS_LO, BASS_HI = 33, 52             # double bass

# section -> lead density (notes per bar) : a per-section narrative arc
SECTION_DENSITY = {"Intro": 2, "Build": 3, "Rise": 4, "Peak": 4, "Resolve": 2}
# shimmer arp only in the middle sections
SHIMMER_SECTIONS = {"Build", "Rise", "Peak"}


def section_index(bar):
    acc = 0
    for si, (name, nb) in enumerate(SECTIONS):
        if acc <= bar < acc + nb:
            return si, name
        acc += nb
    return len(SECTIONS) - 1, SECTIONS[-1][0]


def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])


def density_for_bar(bar):
    si, name = section_index(bar)
    return SECTION_DENSITY[name]


# ---------------------------------------------------------------------------
# Convenience helpers
# ---------------------------------------------------------------------------
def snap_grid(t, grid=EIGHTH):
    return int(round(t / float(grid)) * grid)


def chord_tones_abs(bar):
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


CHORD_PCS_BY_BAR = {b: chord_pcs(b) for b in range(TOTAL_BARS)}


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


# ---------------------------------------------------------------------------
# Build the lead slot schedule (bar, slot-within-bar, global_index)
# ---------------------------------------------------------------------------
def lead_slots():
    slots = []
    gi = 0
    for bar in range(TOTAL_BARS):
        n = density_for_bar(bar)
        # distribute n notes on the 8th grid (8 slots/bar) evenly
        for k in range(n):
            pos = int(round(k * 8.0 / n))
            pos = min(7, pos)
            t = bar * BAR + pos * EIGHTH
            slots.append({"bar": bar, "onset": t, "pos": pos, "gi": gi})
            gi += 1
    return slots


# ---------------------------------------------------------------------------
# Phase 1: raw Perlin contour, single voice, off-grid float pitch
# ---------------------------------------------------------------------------
def build_raw_content(slots):
    # collect raw pitch / velocity / onset values, then normalize
    raws = []
    for s in slots:
        p = P_PITCH.fbm(s["gi"] * 0.35)
        v = P_VEL.fbm(s["gi"] * 0.5)
        o = P_ONSET.fbm(s["gi"] * 0.7)
        raws.append({"bar": s["bar"], "onset": s["onset"], "gi": s["gi"],
                     "pitch": p, "vel": v, "jit": o})
    pmn = min(r["pitch"] for r in raws)
    pmx = max(r["pitch"] for r in raws)
    vmn = min(r["vel"] for r in raws)
    vmx = max(r["vel"] for r in raws)
    for r in raws:
        pn = (r["pitch"] - pmn) / max(pmx - pmn, 1e-9)
        vn = (r["vel"] - vmn) / max(vmx - vmn, 1e-9)
        r["pitch_n"] = pn
        r["vel_n"] = vn
        r["pitch_abs"] = LEAD_LO + pn * (LEAD_HI - LEAD_LO)      # float
        r["vel_abs"] = int(58 + vn * 44)                          # 58..102
        r["onset_raw"] = r["onset"] + int(r["jit"] * 45.0)        # off-grid
    raws.sort(key=lambda r: (r["onset_raw"], r["pitch_abs"]))
    return raws


def build_phase1(raw):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawPerlin", program=FLUTE.midi_program, channel=0)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        seg = []
        for r in raw:
            p = max(40, min(96, int(round(r["pitch_abs"]))))
            s = int(round(r["onset_raw"]))
            seg.append(MusicEvent(pitch=p, volume=r["vel_abs"],
                                  start_tick=s, end_tick=s + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2: Cinematic texture (4 voices, functional harmony, 8th-grid quantized)
# ---------------------------------------------------------------------------
def build_lead(raw):
    events = []
    seen = set()
    for r in raw:
        onset = snap_grid(r["onset_raw"])
        onset = max(0, onset)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, LEAD_LO, LEAD_HI)
        if not ct:
            continue
        target = LEAD_LO + r["pitch_n"] * (LEAD_HI - LEAD_LO)
        p = min(ct, key=lambda t: abs(t - target))
        onset = min(onset, (bar + 1) * BAR - EIGHTH)
        if onset in seen:
            continue
        seen.add(onset)
        dur = QUARTER if r["vel_n"] > 0.55 else EIGHTH + SIXTEENTH
        end = min((bar + 1) * BAR, onset + dur)
        events.append(MusicEvent(pitch=p, volume=r["vel_abs"],
                                 start_tick=onset, end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_shimmer():
    """Celesta 8th arpeggio over chord tones, gated by Perlin."""
    events = []
    seen = set()
    for bar in range(TOTAL_BARS):
        si, name = section_index(bar)
        if name not in SHIMMER_SECTIONS:
            continue
        ct = chord_tones(bar, SHIM_LO, SHIM_HI)
        if not ct:
            continue
        t0 = bar * BAR
        cycle = 0
        for k in range(8):
            t = t0 + k * EIGHTH
            d = P_DENS.fbm(t * 0.003 + bar)
            if d < -0.15:
                continue
            tone = ct[cycle % len(ct)]
            cycle += 1
            v = int(40 + (P_SHIM.fbm(t * 0.004) + 1.0) * 0.5 * 40)
            key = (t, tone)
            if key in seen:
                continue
            seen.add(key)
            events.append(MusicEvent(pitch=tone, volume=v,
                                     start_tick=t, end_tick=t + SIXTEENTH))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_harmony():
    """String ensemble pad -- voiced by the functional harmoniser, snapped to
    register + chord tones."""
    harm_events = HVOICE.voice(_full_plan, key="A", seed=raw_seed)
    out = []
    seen = set()
    for e in harm_events:
        if e.pitch <= 0:
            continue
        bar = min(TOTAL_BARS - 1, e.start_tick // BAR)
        ct = chord_tones(bar, HARM_LO, HARM_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e.pitch))
        onset = snap_grid(e.start_tick, EIGHTH)
        key = (onset, p)
        if key in seen:
            continue
        seen.add(key)
        end = snap_grid(e.end_tick, EIGHTH)
        if end <= onset:
            end = onset + QUARTER
        out.append(MusicEvent(pitch=p, volume=58,
                              start_tick=onset, end_tick=end))
    out.sort(key=lambda e: (e.start_tick, e.pitch))
    return out


def build_bass():
    """Slow double bass: root/fifth/octave, Perlin chooses which, sustained."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        cts = chord_tones(bar, BASS_LO, BASS_HI)
        fifth = min(cts, key=lambda t: abs(t - (root + 7)))
        octv = min(cts, key=lambda t: abs(t - (root + 12)))
        bv = P_BASS.fbm(bar * 0.7)
        t0 = bar * BAR
        # first hit = root (strong beat 1)
        events.append(MusicEvent(pitch=root, volume=80,
                                 start_tick=t0, end_tick=t0 + QUARTER + EIGHTH))
        # second hit on beat 3: root | fifth | octave, chosen by Perlin
        if bv > 0.2:
            tone = octv
        elif bv < -0.2:
            tone = fifth
        else:
            tone = root
        events.append(MusicEvent(pitch=tone, volume=72,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    row_map = {}
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        row_map[name] = comp.add_voice(name, program=prog, channel=ch)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        for vname, all_ev in vmap.items():
            seg = [e for e in all_ev if s_start <= e.start_tick < s_start + s_ticks]
            comp.set_unit(row_map[vname], si,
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


def tiered_audit(events):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                       strong_grid=(0, 960), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    slots = lead_slots()
    print(f"Perlin lead slots: {len(slots)} over {TOTAL_BARS} bars, "
          f"form={FORM}, harmonicer={_HARM} ({_ORDER})")

    raw = build_raw_content(slots)
    print("Phase-1 raw Perlin events:", len(raw))
    phase1 = build_phase1(raw)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 336 (phase=1 raw content, method 040 Perlin)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM, "style": STYLE,
                    "method": "040 Perlin Noise Composition (fBm)"},
        notes="Raw fBm Perlin contour -> single flute lead, off-grid float "
              "pitch. pitch/onset/velocity from independent Perlin fields.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawPerlin"], bpm=BPM)

    # ---- Phase 2 cinematic rules (4 voices, functional harmony) ----------
    lead_events = build_lead(raw)
    vmap = {"Lead": lead_events, "Shimmer": build_shimmer(),
            "Harmony": build_harmony(), "Bass": build_bass()}
    phase2 = build_phase2(vmap)

    pitched = (vmap["Lead"] + vmap["Shimmer"] + vmap["Harmony"] + vmap["Bass"])
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"

    tiered = {}
    for vname in ["Lead", "Shimmer", "Harmony", "Bass"]:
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

    # ---- dual-version export (perfect + humanized) -----------------------
    hz_instruments = {
        "Lead": FLUTE.humanize_dna,
        "Shimmer": CELESTA.humanize_dna,
        "Harmony": STRING_ENSEMBLE.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
    }
    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")

    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    def _hz_stats():
        out = {}
        for vname, d in hz.items():
            out[vname] = {
                "seed": d.get("seed"),
                "n_notes": d.get("n_notes"),
                "mean_abs_shift_ticks": d.get("mean_abs_shift_ticks"),
                "max_abs_shift_ticks": d.get("max_abs_shift_ticks"),
                "mean_abs_vel_delta": d.get("mean_abs_vel_delta"),
                "timing_sigma_ticks": d.get("timing_sigma_ticks"),
            }
        return out

    _hs = _hz_stats()

    # ---- provenance for phase-2 exports ----------------------------------
    for label, path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        write_provenance(
            path, AI_ASSISTED,
            f"musicom composition 336 (phase=2 rules, {label} layer, method 040 Perlin)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "040 Perlin"},
            notes="Phase-2 8th-grid-snapped, functional-harmonized cinematic "
                  "texture. Perlin contour snapped to chord tones.")

    # ---- save audit results ----------------------------------------------
    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "method": "040 Perlin Noise Composition (fBm, 4 octaves)",
            "phase1_events": len(raw),
            "off_8th_perfect": off, "off_16th_perfect": off16,
            "tiered_audit": tiered,
            "chords": [str(c) for c in PLAN_CHORDS],
            "form": FORM,
            "sections": [[n, b] for n, b in SECTIONS],
            "harmoniser": _HARM,
            "compose_order": _ORDER,
            "humanize": {
                "seed": hz_seed,
                "profiles": {v: str(p) for v, p in hz.get("profiles", {}).items()},
                "stats": _hs,
            },
        }, f, indent=2)

    print(f"Humanize seed: {hz_seed}")
    print("Hz stats:", json.dumps(_hs, indent=2))
    print("DONE. MIDI files written.")


if __name__ == "__main__":
    main()
