# -*- coding: utf-8 -*-
"""340-reggae-vuza-canon — Reggae via Vuza Tiling Canon Composition (method 111).

Nightly composition job (2026-12-12). Selection (seed 2026121223):
  style=Reggae, method=111 Vuza Tiling Canon Composition (VTCC) — CONCRETE
  layer, Rules-Based paradigm (group-theoretic rhythmic canon, exact tiling
  A ⊕ B = Z_n), form=strophic (Verse 8 x4 = 32 bars),
  harmoniser=functional (compose_order=harmony-first), key=Bb minor (aeolian),
  120 BPM (ska-flavoured reggae).

MUSICAL DNA
  - Key Bb natural minor = pc {10,0,1,3,5,6,8}; tonic Bb=10.
  - 120 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Vuza canon n=72: inner rhythm A={0,1,5,6,12,25,29,36,42,48,49,53} (|A|=12),
    outer rhythm B={0,8,18,26,40,58} (|B|=6); A ⊕ B = Z_72 (verified 72/72,
    no overlap, BOTH sets aperiodic -> a true RCMC "Vuza" canon, not a zoom).
  - 6 entry voices map to 3 method-driven roles:
      entry b_0  (0)          -> Bass   (electric bass, deep register)
      entry b_1,b_2,b_3       -> Skank  (acoustic guitar, chordal texture)
      entry b_4,b_5 (40,58)   -> Lead   (trumpet, melodic top line)
    Harmony (rhodes pad) voiced by the functional harmoniser (harmony-first);
    Drums = reggae one-drop (kick+snare on beat 3, 8th hats).

TWO-PHASE (shared realization spine)
  Phase 1 (raw): the composite hocket (one onset per 8th slot — the perfectly
    interlocking stream) as a single trumpet line, CHROMATIC pitch + off-grid
    jitter (the honest pre-rules Vuza signature).
  Phase 2 (rules): each method-driven role realized through
    workflows.realize_spine.realize(raw, ctx, role, grid=120,
    variation="style", method_id="111") -> tiered snap (strong=scale+chord,
    weak=scale), 16th grid-lock, style/method-dependent variation, zero-drift.
    Harmony = FunctionalHarmonizer.voice() (per-bar sustained triad).
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.
"""

import json
import os
import sys
import hashlib

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.pitch_audit import audit_voice
from workflows.musicom_workflow import form_to_sections
from workflows.harmony_method import (
    harmonizer_plan, compose_order_for, voice_harmonizer)
from workflows.cell_engine import CellContext
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from visualization.grid import write_grid_visualization

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name  # noqa: E402

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Reggae"
STYLE = "reggae"
PROJECT = "340-reggae-vuza-canon"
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
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 120                          # 16th (realize grid-lock)

KEY = "Bbm"
KEY_NAME = "Bb natural minor (aeolian)"
TONIC_PC = 10                       # Bb
INTERVALS = [0, 2, 3, 5, 7, 8, 10]  # natural minor
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {0,1,3,5,6,8,10}

seed = 2026121223

# ---------------------------------------------------------------------------
# Form + harmoniser (fixed by the seeded selection)
# ---------------------------------------------------------------------------
FORM = "strophic"
names, bars = form_to_sections(FORM)
SECTIONS = list(zip(names, bars))           # 4 x Verse(8)
TOTAL_BARS = sum(bars)                      # 32
TOTAL_TICKS = TOTAL_BARS * BAR

_HARM = "functional"
_ORDER = compose_order_for(_HARM)           # harmony-first
HVOICE = voice_harmonizer(_HARM)            # FunctionalHarmonizer instance

# functional harmoniser: style "reggae" has NO PROGRESSIONS flavor -> seeded
# tonal-gravity degree walk over 32 bars in Bb MINOR, cadence-closed (iv->i).
_full_plan = harmonizer_plan(_HARM, KEY, names, list(bars), style=STYLE,
                             seed=seed)
PLAN_CHORDS = list(_full_plan.chords)
CHORD_PCS_BY_BAR = {b: sorted({t % 12 for t in c.chord_tones()})
                    for b, c in enumerate(PLAN_CHORDS)}

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

# ---------------------------------------------------------------------------
# Voices + instruments (from the instrument registry)
# ---------------------------------------------------------------------------
VOICES = ["Lead", "Harmony", "Bass", "Skank", "Drums"]
_INST = {
    "Lead": by_name("trumpet"),
    "Harmony": by_name("rhodes"),
    "Bass": by_name("electric_bass"),
    "Skank": by_name("acoustic_guitar"),
    "Drums": by_name("drum_kit"),
}
VOICE_PROGRAMS = {v: _INST[v].midi_program for v in VOICES}
VOICE_CHANNELS = {"Lead": 0, "Harmony": 1, "Bass": 2, "Skank": 3, "Drums": 9}

ROLE_OF_VOICE = {"Lead": "lead", "Harmony": "pad", "Bass": "bass",
                 "Skank": "arp", "Drums": "rhythm"}

REGISTERS = {"lead": (60, 84), "bass": (36, 55), "arp": (52, 76)}
ROLE_SEED = {"lead": 11, "bass": 7, "arp": 13}

# ---------------------------------------------------------------------------
# Vuza tiling canon (method 111) — verified A ⊕ B = Z_72
# ---------------------------------------------------------------------------
N_CANON = 72
A_MOTIF = frozenset({0, 1, 5, 6, 12, 25, 29, 36, 42, 48, 49, 53})
B_ENTRIES = [0, 8, 18, 26, 40, 58]           # outer rhythm |B|=6
# entry index -> role: 0=bass, 1..3=skank(arp), 4..5=lead
ENTRY_ROLE = {0: "bass", 1: "arp", 2: "arp", 3: "arp", 4: "lead", 5: "lead"}

_owner = {}
for j, b in enumerate(B_ENTRIES):
    for a in A_MOTIF:
        r = (a + b) % N_CANON
        assert r not in _owner, "tiling overlap — A+B not disjoint!"
        _owner[r] = j
assert len(_owner) == N_CANON, "tiling incomplete — A+B != Z_72!"


def pitch_index_for(t, role):
    return (((t * 53) + ROLE_SEED[role]) % 89) / 89.0


def velocity_for(t, role):
    return 70 + ((t * 29 + ROLE_SEED[role]) % 30)


def canon_raw_for_role(role, section_start_bar, sec_ticks):
    """RawNote list (section-relative onsets) for a role in one section.

    The canon runs on the 8th-note grid (slot = 240 ticks). Each global slot
    t belongs to exactly one entry voice (A ⊕ B tiles Z_72); we dispatch the
    slot to its role and emit an unquantized RawNote.
    """
    n_slots = sec_ticks // EIGHTH
    start_slot = section_start_bar * 8   # 8 eighths per bar
    out = []
    for s in range(n_slots):
        t = start_slot + s               # global slot index
        r = t % N_CANON
        j = _owner[r]
        if ENTRY_ROLE[j] != role:
            continue
        out.append(RawNote(pitch_index=pitch_index_for(t, role),
                           onset=float(s * EIGHTH),
                           velocity=velocity_for(t, role)))
    return out


# ---------------------------------------------------------------------------
# Phase 1: raw composite hocket (single trumpet, chromatic + jittered)
# ---------------------------------------------------------------------------
def build_raw_events():
    abs_events = []
    for t in range(TOTAL_TICKS // EIGHTH):       # one onset per 8th slot
        r = t % N_CANON
        j = _owner[r]
        pi = pitch_index_for(t, "lead")
        lo, hi = REGISTERS["lead"]
        chrom = lo + int(round(pi * (hi - lo)))
        chrom = max(lo, min(hi, chrom))
        # chromatic detune -> the raw draft's off-scale leak
        jit = (t * 17) % 3                       # deterministic -1/0/+1
        detune = jit - 1
        pitch = max(50, min(95, chrom + detune))
        onset = t * EIGHTH + ((t * 13) % 41) - 20
        onset = max(0, onset)
        end = min(TOTAL_TICKS, onset + EIGHTH)
        abs_events.append(MusicEvent(pitch=pitch, volume=velocity_for(t, "lead"),
                                     start_tick=onset, end_tick=end))
    abs_events.sort(key=lambda e: e.start_tick)
    return abs_events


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


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawCanon", program=VOICE_PROGRAMS["Lead"], channel=0)
    for name, b in SECTIONS:
        comp.add_section(name, bars=b)
    for si, (name, b) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = b * BAR
        seg = [e for e in raw_events if s_start <= e.start_tick < s_start + s_ticks]
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 via the realization spine (realize_spine + harmoniser)
# ---------------------------------------------------------------------------
def realize_role(role, section_start_bar, nbars, section_idx):
    sec_ticks = nbars * BAR
    plan_slice = _full_plan.slice(section_start_bar, nbars)
    raw = canon_raw_for_role(role, section_start_bar, sec_ticks)
    reg = REGISTERS[role]
    first = plan_slice.chord_at(0)
    voice_idx = {"lead": 0, "pad": 1, "bass": 2, "arp": 3}.get(role, 0)
    inst = {"lead": "trumpet", "pad": "rhodes", "bass": "electric_bass",
            "arp": "acoustic_guitar"}.get(role, "")
    ctx = CellContext(
        key=KEY, pattern="natural_minor", chord_tones=first.chord_tones(),
        register=reg, density=1.0, root_midi=first.root_midi,
        section_bars=nbars, section_len=sec_ticks, bar_ticks=BAR,
        voice_idx=voice_idx, instrument_name=inst, style=STYLE, seed=seed,
        harmony_plan=plan_slice,
    )
    unit = realize(raw, ctx, role, grid=120, scale_pcs=KEY_PCS,
                   variation="style", method_id="111",
                   variation_seed=seed * 1009 + section_idx)
    base = section_start_bar * BAR
    abs_events = []
    for e in unit.events:
        if e.pitch <= 0:
            continue
        abs_events.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                                     start_tick=e.start_tick + base,
                                     end_tick=e.end_tick + base))
    return abs_events


def build_harmony_events():
    """Functional pad (rhodes) voiced per section by the harmoniser."""
    abs_events = []
    for si, (name, b) in enumerate(SECTIONS):
        s_bar = section_start_bars(si)
        plan_slice = _full_plan.slice(s_bar, b)
        evs = HVOICE.voice(plan_slice, key=KEY, seed=seed)
        base = s_bar * BAR
        for e in evs:
            if e.pitch <= 0:
                continue
            abs_events.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                                         start_tick=e.start_tick + base,
                                         end_tick=e.end_tick + base))
    abs_events.sort(key=lambda e: (e.start_tick, e.pitch))
    return abs_events


def build_drums():
    """Reggae one-drop: kick+snare on beat 3, 8th hats, crash at verse heads."""
    abs_events = []
    for si, (name, b) in enumerate(SECTIONS):
        s_bar = section_start_bars(si)
        base = s_bar * BAR
        if si == 0:
            abs_events.append(MusicEvent(pitch=49, volume=80,
                                         start_tick=base, end_tick=base + SIXTEENTH))
        for bar in range(b):
            t0 = base + bar * BAR
            # one-drop: bass drum + snare on beat 3 (dropped beats 1 & 2)
            abs_events.append(MusicEvent(pitch=36, volume=100,
                                         start_tick=t0 + 960,
                                         end_tick=t0 + 960 + SIXTEENTH))
            abs_events.append(MusicEvent(pitch=38, volume=88,
                                         start_tick=t0 + 960,
                                         end_tick=t0 + 960 + SIXTEENTH))
            # 8th-note hats
            for h in range(8):
                abs_events.append(MusicEvent(pitch=42, volume=64,
                                             start_tick=t0 + h * EIGHTH,
                                             end_tick=t0 + h * EIGHTH + SIXTEENTH))
    abs_events.sort(key=lambda e: (e.start_tick, e.pitch))
    return abs_events


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    row_map = {}
    for name in VOICES:
        row_map[name] = comp.add_voice(name, program=VOICE_PROGRAMS[name],
                                       channel=VOICE_CHANNELS[name])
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
def count_offgrid(events, grid):
    off = sum(1 for e in events if e.pitch > 0 and e.start_tick % grid != 0)
    return off, sum(1 for e in events if e.pitch > 0)


def tiered_audit(events, by_bar):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=by_bar,
                       strong_grid=(0, 960), bar_ticks=BAR, grid=GRID)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    raw_events = build_raw_events()
    print(f"Vuza canon A={sorted(A_MOTIF)} B={B_ENTRIES} | raw hocket "
          f"{len(raw_events)} onsets | form={FORM} harmoniser={_HARM} "
          f"({_ORDER}) key={KEY}")

    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 340 (phase=1 raw, method 111 Vuza Tiling Canon)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": seed, "phase": 1,
                    "quantized": False, "key": KEY_NAME, "form": FORM,
                    "style": STYLE, "method": "111 Vuza Tiling Canon (VTCC)",
                    "canon": {"n": N_CANON, "A": sorted(A_MOTIF),
                              "B": B_ENTRIES}},
        notes="Raw composite hocket (one onset per 8th slot) as a single "
              "trumpet line — chromatic pitch + off-grid jitter, no scale/"
              "chord snap (the honest pre-rules Vuza signature).")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawCanon"], bpm=BPM)

    # ---- Phase 2 (spine + harmoniser) ------------------------------------
    lead_all, skank_all, bass_all = [], [], []
    for si, (name, b) in enumerate(SECTIONS):
        lead_all += realize_role("lead", section_start_bars(si), b, si)
        bass_all += realize_role("bass", section_start_bars(si), b, si)
        skank_all += realize_role("arp", section_start_bars(si), b, si)
    harmony_all = build_harmony_events()
    drums_all = build_drums()

    vmap = {"Lead": lead_all, "Harmony": harmony_all, "Bass": bass_all,
            "Skank": skank_all, "Drums": drums_all}
    phase2 = build_phase2(vmap)

    pitched = lead_all + harmony_all + bass_all + skank_all
    off8, tot8 = count_offgrid(pitched, EIGHTH)
    off16, tot16 = count_offgrid(pitched, SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off8}/{tot8}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off8 == 0, f"perfect layer has {off8} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"

    tiered = {}
    for vname in ("Lead", "Harmony", "Bass", "Skank"):
        r = tiered_audit(vmap[vname], CHORD_PCS_BY_BAR)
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
        phase2.matrix, os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
        voice_names=VOICES, bpm=BPM)

    # ---- dual-version export --------------------------------------------
    hz_instruments = {}
    for vname in VOICES:
        try:
            hz_instruments[vname] = _INST[vname].humanize_dna
        except Exception:
            hz_instruments[vname] = None

    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")
    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    def _hz_stats():
        out = {}
        for vname, d in hz.items():
            out[vname] = {
                "seed": d.get("seed"), "n_notes": d.get("n_notes"),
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
            f"musicom composition 340 (phase=2 rules, {label} layer, method 111 VTCC)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME, "form": FORM,
                        "style": STYLE, "harmoniser": _HARM,
                        "compose_order": _ORDER, "method": "111 VTCC",
                        "variation": "style (reggae family)"},
            notes="Phase-2 via realize_spine (tiered snap + 16th grid-lock + "
                  "style variation); harmony = FunctionalHarmonizer.voice(); "
                  "drums = reggae one-drop.")

    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "method": "111 Vuza Tiling Canon Composition (VTCC)",
            "method_layer": "concrete",
            "phase1_events": len(raw_events),
            "canon": {"n": N_CANON, "A": sorted(A_MOTIF), "B": B_ENTRIES,
                      "aperiodic": True},
            "off_8th_perfect": off8, "off_16th_perfect": off16,
            "tiered_audit": tiered,
            "chords": [str(c) for c in PLAN_CHORDS],
            "form": FORM, "sections": [[n, b] for n, b in SECTIONS],
            "harmoniser": _HARM, "compose_order": _ORDER,
            "variation": "style", "key": KEY,
            "humanize": {"seed": hz_seed, "stats": _hs},
        }, f, indent=2)

    print(f"Humanize seed: {hz_seed}")
    print("Hz stats:", json.dumps(_hs, indent=2))
    print("DONE. MIDI files written.")


if __name__ == "__main__":
    main()
