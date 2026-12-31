# -*- coding: utf-8 -*-
"""376-samba-euclidean-batucada -- Method 012 Euclidean Groove Locking.

Two-phase architecture (musicom cron contract):
  Phase 1 -- raw Euclidean onset grid + chord-cycle pitch (RawNote stream,
             unquantized character, single voice) -> <project>-phase1.mid
  Phase 2 -- realize() spine (tiered snap: strong=scale+chord, weak=scale;
             grid-lock; style/method variation) -> full 5-voice texture,
             exported DUAL: <project>-perfect.mid + <project>-humanized.mid.

Method 012 = Euclidean Groove Locking (Bjorklund E(k,n) onset distribution),
Paradigm Rules-Based, Layer concrete. Signature (mismo selector):
    "Euclidean onset grid + chord-cycle pitch".

Style: samba (batucada). Key D major, 104 BPM, 4/4. Form: through-composed
vamp (6 sections x 4 bars = 24 bars). Voices: trumpet lead (E(7,16) chord-
cycle), acoustic-guitar offbeat comp, double-bass surdo root/5th pulse,
marimba harmoniser-voiced pad, batucada drum kit.
"""
import json
import os
import random

import mido  # read/verify ONLY (never author MIDI)

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.method_contract import RawNote
from workflows.cell_engine import CellContext, default_resolve_role
from workflows.realize_spine import realize
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, voice_harmonizer, compose_order_for,
)
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.pitch_audit import audit_voice
from workflows.selector import generative_signature
from visualization.grid import write_grid_visualization

import sys
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")
from instrument_registry import by_name  # noqa: E402

# ------------------------------------------------------------------ CONFIG --
PROJECT_ID = "376"
PROJECT_NAME = "376-samba-euclidean-batucada"
GENRE = "Samba"
PROJECT_DIR = "/opt/data/projects/Styles/Samba/376-samba-euclidean-batucada"

KEY = "D"
TONIC_PC = 2                        # D
SCALE_PCS = [2, 4, 6, 7, 9, 11, 1]  # D major pitch classes
MAJOR_STEPS = [0, 2, 4, 5, 7, 9, 11]
BPM = 104
BAR = 1920
SEED = 376
METHOD_ID = "012"                   # Euclidean Groove Locking

# through-composed samba batucada vamp (6 x 4 bars = 24 bars)
SECTION_NAMES = ["Intro", "GrooveA", "GrooveB", "Feature", "GrooveA2", "Outro"]
SECTION_BARS = 4
TOTAL_BARS = len(SECTION_NAMES) * SECTION_BARS

# voice: (name, instrument, GM program, channel, register lo, register hi)
VOICES = [
    ("Lead",  "Trumpet",         56, 0, 64, 90),
    ("Comp",  "Acoustic Guitar", 25, 1, 55, 74),
    ("Bass",  "Double Bass",     43, 2, 33, 52),
    ("Pad",   "Marimba",         12, 3, 62, 88),
    ("Drums", "Drum Kit",         0, 9, 0, 127),
]
VOICE_NAMES = [v[0] for v in VOICES]

# per-section explicit variation (op, params) -- all pitch-class-preserving or
# time-preserving so the tiered in-key audit stays at 0. The Feature section
# carries a raw-level melodic RETROGRADE (rules-paradigm crab) instead. All ops
# drawn from the "rules" paradigm family (retrograde/augment/permute/transpose/
# density_scale).
SECTION_VARIATION = {
    "Intro":    None,
    "GrooveA":  [("density_scale", {"factor": 0.80})],
    "GrooveB":  [("transpose", {"semitones": 12})],
    "Feature":  None,                                      # retrograde via raw level
    "GrooveA2": [("density_scale", {"factor": 0.85})],
    "Outro":    [("transpose", {"semitones": -12})],
}

GRID_BY_ROLE = {"lead": 240, "arp": 120, "bass": 480}


# ------------------------------------------------------------ EUCLIDEAN ----
def bjorklund(steps, pulses):
    """Binary Euclidean rhythm: `pulses` ones evenly distributed over `steps`.

    (i * pulses) % steps < pulses  -- the Bresenham/Bjorklund even-distribution
    (identical hit-set to the classic Bjorklund algorithm, first hit at slot 0).
    """
    pulses = max(0, min(pulses, steps))
    if pulses == 0:
        return [0] * steps
    return [1 if (i * pulses) % steps < pulses else 0 for i in range(steps)]


def fold(p, lo, hi):
    """Octave-fold a MIDI pitch into [lo, hi] (pitch class preserved)."""
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


# ----------------------------------------------------------- RAW GENERATORS --
def lead_raw_notes(section_idx, rng, lo, hi, vel, plan_slice, reverse=False):
    """E(7,16) Euclidean onsets -> chord-cycle pitch (RawNote stream).

    Each bar: 7 hits distributed over 16 sixteenth-slots; each hit maps to the
    next chord tone (ascend then descend the chord = a mirror arpeggio). This
    is the "Euclidean onset grid + chord-cycle pitch" signature of method 012.
    ``reverse`` applies melodic RETROGRADE at the raw level (rules-paradigm
    crab), mirroring onset time so the material stays diatonic and re-locks.
    """
    notes = []  # (pitch, onset, velocity)
    for b in range(SECTION_BARS):
        chord = plan_slice.chord_at(b)
        tones = sorted(set(fold(t, lo, hi) for t in chord.chord_tones()))
        if not tones:
            tones = [fold(chord.root_midi, lo, hi)]
        arp = tones + list(reversed(tones))          # ascend + descend
        pat = bjorklund(16, 7)                        # 7 onsets in 16 slots
        hits = [i for i, v in enumerate(pat) if v]
        for k, slot in enumerate(hits):
            pitch = arp[k % len(arp)]
            onset = b * BAR + slot * 120
            notes.append((pitch, onset, vel))
    if reverse:
        section_len = SECTION_BARS * BAR
        rev = [(p, section_len - s - 240, v) for (p, s, v) in notes]
        rev.sort(key=lambda t: t[1])
        notes = rev
    return [RawNote(pitch_index=(p - lo) / (hi - lo), onset=float(s),
                    velocity=v, pitch_class=p % 12) for (p, s, v) in notes]


def bass_events(plan_slice):
    """Surdo marcacao: root / fifth / root / fifth quarter-pulse (chord tones)."""
    evs = []
    for b in range(SECTION_BARS):
        chord = plan_slice.chord_at(b)
        tones = chord.chord_tones()
        root = fold(tones[0] if tones else chord.root_midi, 33, 50)
        fifth = fold(tones[2] if len(tones) >= 3 else root + 7, 33, 50)
        base = b * BAR
        evs.append(MusicEvent(root, 104, base, base + 480))
        evs.append(MusicEvent(fifth, 88, base + 480, base + 960))
        evs.append(MusicEvent(root, 98, base + 960, base + 1440))
        evs.append(MusicEvent(fifth, 84, base + 1440, base + 1920))
    return evs


def comp_events(plan_slice):
    """Offbeat 8th chord stabs (cavaquinho-like batida), chord tones only."""
    evs = []
    for b in range(SECTION_BARS):
        chord = plan_slice.chord_at(b)
        tones = sorted(set(fold(t, 55, 74) for t in chord.chord_tones()))
        if not tones:
            tones = [fold(chord.root_midi, 55, 74)]
        base = b * BAR
        for i, off in enumerate([240, 720, 1200, 1680]):  # the "+" of each beat
            t = tones[i % len(tones)]
            evs.append(MusicEvent(t, 90, base + off, base + off + 240))
    return evs


def drum_events():
    """Batucada kit: surdo kick 2&4, caixa accents, tamborim, shaker 16ths."""
    evs = []
    for b in range(SECTION_BARS):
        base = b * BAR
        evs.append(MusicEvent(36, 110, base + 480, base + 600))    # surdo 2
        evs.append(MusicEvent(36, 116, base + 1440, base + 1560))  # surdo 4
        evs.append(MusicEvent(38, 82, base + 120, base + 180))     # caixa pick-up
        evs.append(MusicEvent(38, 96, base + 960, base + 1040))    # caixa 3
        evs.append(MusicEvent(76, 70, base + 1440, base + 1500))   # tamborim
        for i in range(16):                                        # shaker 16ths
            vel = 58 if i % 2 == 0 else 42
            evs.append(MusicEvent(42, vel, base + i * 120, base + i * 120 + 60))
    return evs


def wrap_unit(events, section_len):
    unit = MusicUnit()
    for e in events:
        unit.add_event(e)
    unit.add_event(MusicEvent(0, 0, section_len, section_len))
    return unit


# ------------------------------------------------------------------- MAIN --
def main():
    for sub in ("MIDI", "Audio", "Analysis"):
        os.makedirs(os.path.join(PROJECT_DIR, sub), exist_ok=True)

    rng = random.Random(SEED)
    harm = select_harmonizer(METHOD_ID, rng)          # 4 templates (012 = template source)
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)
    plan = harmonizer_plan(harm, KEY, SECTION_NAMES,
                           [SECTION_BARS] * len(SECTION_NAMES),
                           style="samba", seed=SEED)
    sig = generative_signature(METHOD_ID)

    print("harmonizer:", harm, "| order:", order, "| signature:", sig)

    section_len = SECTION_BARS * BAR

    # ---- full matrix (5 voices x 6 sections) ----
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_NAMES))
    for vname, inst, prog, ch, lo, hi in VOICES:
        composer.add_voice(vname, program=prog, channel=ch)
    for sname in SECTION_NAMES:
        composer.add_section(sname, bars=SECTION_BARS)

    for si, sname in enumerate(SECTION_NAMES):
        sub_plan = plan.slice(si * SECTION_BARS, SECTION_BARS)
        for vi, (vname, inst, prog, ch, lo, hi) in enumerate(VOICES):
            role = default_resolve_role(vi, inst, None) or "lead"
            ctx = CellContext(
                key=KEY, pattern="major",
                chord_tones=sub_plan.chord_at(0).chord_tones(),
                register=(lo, hi), density=1.0,
                root_midi=sub_plan.chord_at(0).root_midi,
                section_bars=SECTION_BARS, section_len=section_len,
                bar_ticks=BAR, voice_idx=vi, instrument_name=inst,
                style="samba", harmony_plan=sub_plan, seed=SEED,
            )
            if vname == "Pad":
                evs = hvoice.voice(sub_plan, key=KEY, seed=SEED)
                unit = wrap_unit([e for e in evs if e.pitch > 0], section_len)
            elif vname == "Drums":
                unit = wrap_unit(drum_events(), section_len)
            elif vname == "Bass":
                unit = wrap_unit(bass_events(sub_plan), section_len)
            elif vname == "Comp":
                unit = wrap_unit(comp_events(sub_plan), section_len)
            else:  # Lead
                raw = lead_raw_notes(si, rng, lo, hi, 95,
                                     sub_plan, reverse=(sname == "Feature"))
                unit = realize(raw, ctx, role="lead", grid=GRID_BY_ROLE["lead"],
                               scale_pcs=SCALE_PCS,
                               variation=SECTION_VARIATION[sname],
                               method_id=METHOD_ID, variation_seed=SEED)
            composer.fill_voice_section(vname, sname, unit)

    ok, msg = composer.validate()
    if not ok:
        raise SystemExit("validate FAILED: " + msg)

    # ---- phase1 raw (single voice, pre-rules) ----
    p1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    p1.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    p1.add_voice("Lead", program=56, channel=0)
    for sname in SECTION_NAMES:
        p1.add_section(sname, bars=SECTION_BARS)
    for si, sname in enumerate(SECTION_NAMES):
        sub_plan = plan.slice(si * SECTION_BARS, SECTION_BARS)
        rawnotes = lead_raw_notes(si, random.Random(SEED + 7), 64, 90, 95, sub_plan)
        evs = []
        for rn in rawnotes:
            pitch = int(round(64 + rn.pitch_index * (90 - 64)))
            evs.append(MusicEvent(pitch, rn.velocity, int(rn.onset),
                                  int(rn.onset) + 120))
        p1.fill_voice_section("Lead", sname, wrap_unit(evs, section_len))
    ok1, msg1 = p1.validate()
    if not ok1:
        raise SystemExit("phase1 validate FAILED: " + msg1)

    # ---- export: perfect + humanized (dual) + phase1 ----
    base = f"{PROJECT_DIR}/MIDI/{PROJECT_NAME}"
    perf = f"{base}-perfect.mid"
    hum = f"{base}-humanized.mid"
    phase1 = f"{base}-phase1.mid"
    hz_instruments = {vname: by_name(inst).humanize_dna
                      for vname, inst, *_ in VOICES}
    hz = export_dual(composer, perf, hum, style="samba", seed=SEED,
                     bpm=BPM, instruments=hz_instruments)
    p1.to_midi(phase1)

    # ---- grid visualization ----
    write_grid_visualization(composer.matrix,
                             f"{PROJECT_DIR}/Analysis/grid_visualization.txt",
                             ticks_per_character=240,
                             voice_names=VOICE_NAMES, bpm=BPM, mode="major")

    # ---- pitch audit (tiered) per pitched voice ----
    # Lead is variation-carried (octave/time transforms move notes across
    # beats), so it is audited IN-SCALE-ONLY (the "counterline" contract).
    # Comp/Bass/Pad are static chord-tone textures -> audited IN-CHORD.
    chord_pcs_by_bar = {}
    for bar in range(TOTAL_BARS):
        chord_pcs_by_bar[bar] = [p % 12 for p in plan.chord_at(bar).chord_tones()]
    audit_results = {}
    for vi, (vname, inst, prog, ch, lo, hi) in enumerate(VOICES):
        if ch == 9:
            continue  # drums are rhythm, not harmony
        events = composer.matrix.get_row_events(vi)
        if vi == 0:  # Lead -> in-scale-only
            r = audit_voice(events, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-scale-only"
        else:
            r = audit_voice(events, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-chord"
        audit_results[vname] = {
            "passes": r.passes, "mode": mode, "audible": r.audible,
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }

    # ---- provenance ----
    params = {
        "bpm": BPM, "key": KEY, "method": METHOD_ID,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "sections": TOTAL_BARS,
        "voices": VOICE_NAMES, "form": "through-composed (samba batucada vamp, 6x4)",
        "style": "samba", "method_layer": "concrete",
        "generative_signature": sig,
    }
    write_provenance(phase1, AI_ASSISTED, f"{PROJECT_NAME}/compose.py",
                     parameters=dict(params, phase=1),
                     notes="Method 012 Euclidean raw draft (pre-rules, single voice).")
    write_provenance(perf, AI_ASSISTED, f"{PROJECT_NAME}/compose.py",
                     parameters=dict(params, phase=2, humanized=False),
                     notes="Rules-processed concrete layer (grid-locked).")
    write_provenance(hum, AI_ASSISTED, f"{PROJECT_NAME}/compose.py",
                     parameters=dict(params, phase=2, humanized=True,
                                     humanize_profiles=hz),
                     notes="Humanized render (style + instrument DNA jitter).")
    with open(f"{PROJECT_DIR}/provenance.json", "w") as f:
        json.dump({"project": PROJECT_NAME, "params": params,
                   "humanize": {"seed": SEED, "profiles": hz},
                   "pitch_audit": audit_results}, f, indent=2)

    print("harmonizer:", harm, "compose_order:", order)
    print("pitch audit:", json.dumps(audit_results))
    print("written:", phase1, perf, hum)
    print("grid viz + provenance OK")


if __name__ == "__main__":
    main()
