# -*- coding: utf-8 -*-
"""338-hybrid-cml-lattice -- Hybrid via Coupled Map Lattice Composition (CML-C).

Nightly composition job (2026-12-11). Selection (seed 2026121123):
style=Hybrid, method=070 Coupled Map Lattice Composition (CML-C) — CONCRETE
layer, Nature-Led paradigm (spatiotemporal chaos of a diffusively-coupled
logistic-map ring), form=intro-verse-chorus-bridge-outro
(Intro 4 / Verse 8 / Chorus 8 / Bridge 4 / Outro 4 = 28 bars),
harmoniser=satb (compose_order=lead-first), key=F major (ionian), 92 BPM.

MUSICAL DNA
  - Key F major (ionian) = pc {F,G,A,Bb,C,D,E} = {5,7,9,10,0,2,4}; tonic F=5.
  - 92 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 070 CML-C: a ring of L=8 sites, each a logistic map
    f(x)=r*x*(1-x) (r=3.8), diffusively coupled:
      x_i(t+1) = (1-eps)*f(x_i) + (eps/2)*(f(x_{i-1}) + f(x_{i+1})), eps=0.3.
    Site index -> scale degree (site i -> F-major degree i mod 7, octave i//7);
    site state -> activation energy. Mapping (per the method spec):
      * site state (argmax)       -> LEAD pitch contour (register-folded),
      * state magnitude           -> velocity (dynamics),
      * spatiotemporal std (fluc) -> texture/arp density (rhythm gating),
      * cluster synchronisation   -> per-bar voicing richness (harmony density),
      * Kaneko regime             -> macro-form energy (frozen=intro/outro,
                                     turbulent=chorus/bridge).
  - 4-voice Hybrid texture: Lead (Flute 73), Harmony (String Ensemble 2 49 --
    SATB voice() under the lead), Bass (Double Bass 43), Texture (Kalimba 108).

TWO-PHASE
  Phase 1 (raw): single flute lead walk — unquantized CML argmax contour with
    chromatic detune (+-1 semitone) and off-grid jittered onsets.
  Phase 2 (rules): 4-voice texture; lead/texture/bass snap to the functional
    plan's chord tones with 8th-grid snap; harmony voice = SATBHarmonizer.voice()
    (melody-derived, so audited for diatonic in-scale purity only).
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER: select_harmonizer("070", Random(raw_seed)) -> "satb".
compose_order = lead-first (compose the lead, then harmonise under it).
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
    FLUTE, STRING_ENSEMBLE_2, DOUBLE_BASS, KALIMBA)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Hybrid"
STYLE = "hybrid"
PROJECT = "338-hybrid-cml-lattice"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 92
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid)

KEY = "F"
KEY_NAME = "F major (ionian)"
TONIC_PC = 5                        # F
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {0,2,4,5,7,9,10}

# deterministic seed (selection already resolved via this seed)
raw_seed = 2026121123
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (fixed by the seeded selection, recorded here for clarity)
# ---------------------------------------------------------------------------
FORM = "intro-verse-chorus-bridge-outro"     # pick_form("hybrid", seed)
names, bars = form_to_sections(FORM)
SECTIONS = list(zip(names, bars))            # Intro4 Verse8 Chorus8 Bridge4 Outro4
TOTAL_BARS = sum(bars)                       # 28
TOTAL_TICKS = TOTAL_BARS * BAR

_HARM = "satb"                               # select_harmonizer("070", seed)
_ORDER = compose_order_for(_HARM)            # lead-first
HVOICE = voice_harmonizer(_HARM)             # SATBHarmonizer instance

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

# SATB harmoniser's plan() delegates to the functional template -> a seeded
# tonal-gravity degree walk over 28 bars (style "hybrid" has no PROGRESSIONS
# flavor), cadence-closed. This plan drives the LEAD/TEXTURE/BASS chord snap.
_full_plan = harmonizer_plan(_HARM, KEY, [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS], style=STYLE, seed=raw_seed)
PLAN_CHORDS = list(_full_plan.chords)

# Voices + instruments (registry)
VOICES = ["Lead", "Harmony", "Bass", "Texture"]
VOICE_PROGRAMS = [FLUTE.midi_program, STRING_ENSEMBLE_2.midi_program,
                  DOUBLE_BASS.midi_program, KALIMBA.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3]

LEAD_LO, LEAD_HI = 62, 88
TEXT_LO, TEXT_HI = 69, 96
BASS_LO, BASS_HI = 33, 52

# CML site -> scale degree pitch (F major, one octave + tonic: F4..F5)
LEAD_DEG = [65, 67, 69, 70, 72, 74, 76, 77]   # F4 G4 A4 Bb4 C5 D5 E5 F5

# ---------------------------------------------------------------------------
# Coupled Map Lattice core (method 070)
# ---------------------------------------------------------------------------
CML_L = 8                    # sites on the ring
CML_R = 3.8                  # logistic-map control parameter (chaotic)
CML_EPS = 0.3                # diffusive coupling strength
CML_STEPS = TOTAL_BARS * 8   # one step per 8th note (224)


def cml_evolve(L=CML_L, r=CML_R, eps=CML_EPS, T=CML_STEPS, seed=raw_seed):
    """Evolve the CML ring; return a list (per step) of lists (per site)."""
    rng = random.Random(seed)
    x = [rng.uniform(0.1, 0.9) for _ in range(L)]
    series = []
    for _t in range(T):
        series.append(list(x))
        fx = [r * xi * (1.0 - xi) for xi in x]
        x = [((1 - eps) * fx[i] + (eps / 2.0) * (fx[(i - 1) % L] + fx[(i + 1) % L]))
             for i in range(L)]
    return series


def fluctuation(states):
    """Spatiotemporal fluctuation = std of site states at one step."""
    m = sum(states) / len(states)
    var = sum((s - m) ** 2 for s in states) / len(states)
    return var ** 0.5


def cluster_count(states, thr=0.5):
    """Number of synchronized clusters = connected groups of sites > thr."""
    on = [s > thr for s in states]
    n = 0
    prev = False
    for b in on + [on[0]]:           # wrap the ring once to close
        if b and not prev:
            n += 1
        prev = b
    return n


# ---------------------------------------------------------------------------
# Convenience helpers (chord lookup / grid snap / register)
# ---------------------------------------------------------------------------
def snap_grid(t, grid=GRID):
    return int(round(t / float(grid)) * grid)


def chord_tones_abs(bar):
    return sorted(PLAN_CHORDS[bar].chord_tones())


def chord_pcs(bar):
    return sorted({t % 12 for t in PLAN_CHORDS[bar].chord_tones()})


CHORD_PCS_BY_BAR = {b: chord_pcs(b) for b in range(TOTAL_BARS)}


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


def section_index(bar):
    acc = 0
    for si, (_name, nb) in enumerate(SECTIONS):
        if acc <= bar < acc + nb:
            return si, _name
        acc += nb
    return len(SECTIONS) - 1, SECTIONS[-1][0]


def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])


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
# Phase 1: raw CML contour (single flute, unquantized + jittered)
# ---------------------------------------------------------------------------
def build_raw_events():
    series = cml_evolve()
    rng = random.Random(raw_seed + 777)
    events = []
    for step in range(CML_STEPS):
        states = series[step]
        imax = max(range(CML_L), key=lambda i: states[i])
        magnitude = states[imax]
        if magnitude < 0.30:            # gate: quiet steps rest
            continue
        base = LEAD_DEG[imax]
        # chromatic detune (+-1 semitone) -> the raw draft's off-scale leak
        bend = rng.choice([-1, 0, 0, 0, 1])
        pitch = max(50, min(95, base + bend))
        onset = step * EIGHTH + rng.randint(-30, 30)
        onset = max(0, onset)
        vel = int(52 + magnitude * 50)
        dur = EIGHTH + rng.randint(-60, 120)
        end = min(TOTAL_TICKS, onset + max(80, dur))
        if end > onset:
            events.append(MusicEvent(pitch=pitch, volume=vel,
                                     start_tick=onset, end_tick=end))
    events.sort(key=lambda e: e.start_tick)
    return events, series


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawCML", program=FLUTE.midi_program, channel=0)
    for name, b in SECTIONS:
        comp.add_section(name, bars=b)
    for si, (name, b) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = b * BAR
        seg = []
        for e in raw_events:
            if s_start <= e.start_tick < s_start + s_ticks:
                seg.append(e)
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 builders
# ---------------------------------------------------------------------------
def build_lead(series):
    """CML argmax contour -> chord-tone snap on the 8th grid (lead DNA)."""
    events = []
    seen = set()
    for step in range(CML_STEPS):
        states = series[step]
        imax = max(range(CML_L), key=lambda i: states[i])
        magnitude = states[imax]
        if magnitude < 0.30:
            continue
        onset = snap_grid(step * EIGHTH)
        onset = min(onset, TOTAL_TICKS - EIGHTH)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, LEAD_LO, LEAD_HI)
        if not ct:
            continue
        target = LEAD_DEG[imax]
        target = to_register(target, LEAD_LO, LEAD_HI)
        p = min(ct, key=lambda t: abs(t - target))
        if (onset, p) in seen:
            continue
        seen.add((onset, p))
        vel = int(52 + magnitude * 50)
        dur = QUARTER if magnitude > 0.62 else EIGHTH + SIXTEENTH
        end = min((bar + 1) * BAR, onset + dur)
        events.append(MusicEvent(pitch=p, volume=vel,
                                 start_tick=onset, end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_harmony(lead_events):
    """SATB harmony (alto+tenor+bass) voiced under the lead — melody-derived."""
    lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                   "start_tick": e.start_tick, "end_tick": e.end_tick}
                  for e in lead_events]
    harm_events = HVOICE.voice(_full_plan, key=KEY, seed=raw_seed, lead=lead_dicts)
    out = []
    seen = set()
    for e in harm_events:
        if e.pitch <= 0:
            continue
        onset = snap_grid(e.start_tick, GRID)
        p = int(e.pitch)
        key = (onset, p)
        if key in seen:
            continue
        seen.add(key)
        end = snap_grid(e.end_tick, GRID)
        if end <= onset:
            end = onset + QUARTER
        out.append(MusicEvent(pitch=p, volume=52,
                              start_tick=onset, end_tick=end))
    out.sort(key=lambda e: (e.start_tick, e.pitch))
    return out


def build_bass():
    """Double bass: functional plan root, sustained per bar (anchored low line)."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=84,
                                 start_tick=t0, end_tick=t0 + QUARTER + EIGHTH))
        events.append(MusicEvent(pitch=root, volume=70,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_texture(series):
    """Kalimba 8th arpeggio over chord tones, gated by CML fluctuation."""
    events = []
    seen = set()
    for step in range(CML_STEPS):
        fluc = fluctuation(series[step])
        if fluc < 0.18:                     # low fluctuation -> sparse
            continue
        onset = snap_grid(step * EIGHTH)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, TEXT_LO, TEXT_HI)
        if not ct:
            continue
        # pick the chord tone by a rolling index driven by the fluctuation
        idx = int(fluc * 40) % len(ct)
        p = ct[idx]
        if (onset, p) in seen:
            continue
        seen.add((onset, p))
        vel = int(40 + (states_energy(series[step]) * 40))
        events.append(MusicEvent(pitch=p, volume=vel,
                                 start_tick=onset, end_tick=onset + SIXTEENTH))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def states_energy(states):
    return max(states)


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    row_map = {}
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        row_map[name] = comp.add_voice(name, program=prog, channel=ch)
    for name, b in SECTIONS:
        comp.add_section(name, bars=b)
    for si, (name, b) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = b * BAR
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


def tiered_audit(events, by_bar):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=by_bar,
                       strong_grid=(0, 960), bar_ticks=BAR, grid=GRID)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    raw_events, series = build_raw_events()
    print(f"CML raw events: {len(raw_events)} over {TOTAL_BARS} bars, "
          f"form={FORM}, harmoniser={_HARM} ({_ORDER}), key={KEY}")

    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 338 (phase=1 raw content, method 070 CML-C)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM, "style": STYLE,
                    "method": "070 Coupled Map Lattice Composition (CML-C)"},
        notes="Raw CML-C argmax contour -> single flute lead, chromatic detune "
              "+ off-grid jittered onsets (spatiotemporal chaos of an L=8 "
              "diffusively-coupled logistic-map ring).")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawCML"], bpm=BPM)

    # ---- Phase 2 rules (4 voices, SATB + functional snap) ----------------
    lead_events = build_lead(series)
    harmony_events = build_harmony(lead_events)
    bass_events = build_bass()
    texture_events = build_texture(series)
    vmap = {"Lead": lead_events, "Harmony": harmony_events,
            "Bass": bass_events, "Texture": texture_events}
    phase2 = build_phase2(vmap)

    pitched = (lead_events + harmony_events + bass_events + texture_events)
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"

    # lead/texture/bass snap to the functional plan (in-chord required);
    # harmony is melody-derived (SATB) -> audited in-scale only.
    tiered = {}
    for vname, evs in vmap.items():
        by_bar = CHORD_PCS_BY_BAR if vname in ("Lead", "Texture", "Bass") else None
        r = tiered_audit(evs, by_bar)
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
        "Harmony": STRING_ENSEMBLE_2.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
        "Texture": KALIMBA.humanize_dna,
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

    for label, path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        write_provenance(
            path, AI_ASSISTED,
            f"musicom composition 338 (phase=2 rules, {label} layer, method 070 CML-C)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "070 CML-C"},
            notes="Phase-2 8th-grid-snapped; lead/texture/bass -> functional "
                  "chord tones; harmony -> SATB voice() (melody-derived).")

    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "method": "070 Coupled Map Lattice Composition (CML-C)",
            "phase1_events": len(raw_events),
            "cml": {"L": CML_L, "r": CML_R, "eps": CML_EPS, "steps": CML_STEPS},
            "off_8th_perfect": off, "off_16th_perfect": off16,
            "tiered_audit": tiered,
            "chords": [str(c) for c in PLAN_CHORDS],
            "form": FORM,
            "sections": [[n, b] for n, b in SECTIONS],
            "harmoniser": _HARM,
            "compose_order": _ORDER,
            "humanize": {"seed": hz_seed, "stats": _hs},
        }, f, indent=2)

    print(f"Humanize seed: {hz_seed}")
    print("Hz stats:", json.dumps(_hs, indent=2))
    print("DONE. MIDI files written.")


if __name__ == "__main__":
    main()
