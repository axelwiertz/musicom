# -*- coding: utf-8 -*-
"""351 — Trap Schillinger Resultants rework (method 018).

Rework of 242-trap-phase (Trap / Method 026 Deconstructive Phase-Shift
Minimalism). Preserves musical identity (Trap, D natural minor 7th-chord
vocabulary Dm7-Bbmaj7-Fmaj7-C7, 140 BPM, Rhodes-led synth band) and EXTENDS
it: 5 -> 7 sections (32 -> 40 bars), a fresh method (018 Schillinger
Resultants), two new sections (Breakdown, Rebuild), and a new counter voice
(tinkle bell) — more variation via per-section resultant generators + the
realization spine.

Two-phase: phase 1 = raw Schillinger draft (single Rhodes, resultant-grid
onsets lightly jittered -> off-grid by design) -> phase 2 = realize spine
(snap to D natural minor + grid-lock + trap style variation) + harmoniser
voice (functional/chordarp pad) + chord-tone 808-style bass + trap kit.
Dual-version export (perfect + humanized), mastered to trap loudness
(-8 LUFS).

Method 018 (concrete, Rules-Based): "Schillinger resultant of interference —
union of two periodic onset streams (periods a and b) per bar yields a
syncopated 16th-grid resultant; chord-cycle pitch (cyclic arpeggio contour)
realized against the bar's 7th chord."

Style: trap | Key: D minor | 140 BPM | 7 sections = 40 bars.
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance
from workflows.harmony_method import (harmonizer_plan, voice_harmonizer,
                                      compose_order_for, select_harmonizer)

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "trap"
METHOD_ID = "018"
METHOD_NAME = "Schillinger Resultants"
LAYER = "concrete"
PARADIGM = "Rules-Based"
SIGNATURE = ("Schillinger resultant of interference: union of two periodic "
             "onset streams (periods a x b) per bar -> syncopated 16th grid; "
             "chord-cycle pitch (cyclic arpeggio contour) snapped to D-minor "
             "7th chords")
KEY = "Dm"
PATTERN = "natural_minor"
KEY_LABEL = "D natural minor"
BPM = 140
FORM = "cinematic-build-extended"
SECTION_NAMES = ["A", "B", "C", "D", "E", "F", "G"]
SECTION_LABELS = ["Intro", "Build", "Rise", "Peak", "Breakdown",
                  "Rebuild", "Resolve"]
BARS_PER = [4, 8, 8, 8, 4, 4, 4]       # 7 sections = 40 bars (longer than 32)
SEED = 2026121841
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                              # 16th-note grid lock
SLOT = 120                              # 16 pulses / bar
NSLOTS = 16
REG_COUNTER = (72, 93)
REG_BASS = (28, 44)

# D natural minor pitch classes: D E F G A Bb C
SCALE_PCS = [2, 4, 5, 7, 9, 10, 0]
ROOT_PC = 2
ROOT_MIDI = 50                          # D3

# Trap synth band (Rhodes-led, identity preserved from 242)
VOICES = [
    ("Lead", "rhodes"),
    ("Counter", "tinkle_bell"),
    ("Pad", "synth_pad"),
    ("Bass", "electric_bass"),
    ("Drums", "drum_kit"),
]

# Per-section resultant generators (a, b) + lead register profile.
# Register arc: statement -> lift -> peak -> drop -> rebuild -> resolve.
RESULTANTS = [(4, 4), (4, 3), (3, 5), (2, 5), (4, 3), (2, 3), (4, 4)]
SECTION_PROFILE = [
    (60, 76),   # Intro (low statement)
    (62, 79),   # Build
    (64, 82),   # Rise
    (67, 86),   # Peak (lifted)
    (58, 74),   # Breakdown (drop)
    (65, 82),   # Rebuild
    (60, 76),   # Resolve
]

# Select harmoniser (seeded). Reject abstract (ignores key) and satb
# (lead-first, returns [] with lead=None). Keep the first harmony-first pick.
_sel_rng = random.Random(SEED)
HARMONIZER = select_harmonizer(METHOD_ID, _sel_rng)
while HARMONIZER in ("abstract", "satb"):
    HARMONIZER = select_harmonizer(METHOD_ID, _sel_rng)
COMPOSE_ORDER = compose_order_for(HARMONIZER)

PROJECT = "351-trap-schillinger-rework"
BASE = Path("/opt/data/projects/Styles/Trap") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)

# ============================================================================
# Method 018: Schillinger Resultants — raw phase-1 generator
# ============================================================================
# Resultant of interference: r(a, b) = sorted union of the two periodic onset
# streams of periods a and b (in 16th units) within one bar. For coprime a,b
# the union has a + b - 1 distinct attacks — the "resultant" interference grid.
# Pitch = chord-cycle contour (CHORD_CYCLE) indexed globally, so each resultant
# onset carries a fresh arpeggio height; realize() snaps it to the bar's chord
# + scale in phase 2.
CHORD_CYCLE = [0.00, 0.30, 0.55, 0.85, 0.70, 0.40, 0.22, 0.08]  # arpeggio arch


def resultant_onsets(a, b, n_slots=NSLOTS):
    """Sorted union of two periodic onset streams (Schillinger resultant)."""
    ons = set()
    for k in range(0, n_slots, a):
        ons.add(k)
    for k in range(0, n_slots, b):
        ons.add(k)
    return sorted(ons)


def schillinger_raw(section_len, register, rng, a, b, color_invert=False,
                    onset_shift=0):
    """Emit RawNotes: resultant onsets x chord-cycle heights, globally cycling."""
    lo, hi = register
    raw = []
    n_bars = section_len // BAR
    ons = resultant_onsets(a, b)
    ci = 0
    for bar in range(n_bars):
        bar_base = bar * BAR
        for k, pos in enumerate(ons):
            onset = bar_base + (pos * SLOT) + (onset_shift * SLOT)
            h = CHORD_CYCLE[ci % len(CHORD_CYCLE)]
            if color_invert:
                h = 1.0 - h
            ci += 1
            if rng.random() < 0.92:     # occasional drop = interference breathing
                jitter = rng.randint(-22, 23)
                raw.append(RawNote(
                    pitch_index=h,
                    onset=float(onset + jitter),
                    velocity=rng.randint(72, 98)))
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_LABELS))
    composer.add_voice("RawLead",
                       program=_instr_by_name("rhodes").midi_program, channel=0)
    for s, name in enumerate(SECTION_LABELS):
        composer.add_section(name, bars=BARS_PER[s])
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for rr in all_raw[s]:
            pitch = int(round(lo + rr.pitch_index * (hi - lo)))
            onset = int(round(rr.onset))
            onset = max(1, min(onset, section_len - 2))
            evs.append(MusicEvent(pitch, rr.velocity, onset,
                                  min(onset + rng.randint(140, 240),
                                      section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawLead", name, unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=120, section_len=None):
    """Re-lock onsets to the 16th grid (variation may have re-timed notes)."""
    events = [e for e in unit.events if e.pitch > 0]
    out = []
    seen = set()
    for e in events:
        st = int(round(e.start_tick / grid) * grid)
        if section_len:
            st = max(0, min(st, section_len - grid))
        if (st, e.pitch) in seen:
            continue
        seen.add((st, e.pitch))
        end = min(st + grid, section_len) if section_len else st + grid
        out.append(MusicEvent(e.pitch, e.volume, st, end))
    out.append(MusicEvent(0, 0, section_len, section_len))
    return MusicUnit(events=out)


def _in_register(note, lo, hi):
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    return note


# ============================================================================
# Phase 2: realize spine + harmoniser pad + chord-tone bass + trap kit
# ============================================================================
def build_phase2(all_raw, all_reg, all_cnt, full_plan):
    programs = []
    for vname, iname in VOICES:
        if iname == "drum_kit":
            programs.append((vname, 0, 9))
        else:
            programs.append((vname, _instr_by_name(iname).midi_program,
                             VOICES.index((vname, iname))))

    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_LABELS))
    for vname, prog, ch in programs:
        composer.add_voice(vname, program=prog, channel=ch)
    for s, name in enumerate(SECTION_LABELS):
        composer.add_section(name, bars=BARS_PER[s])

    hv = voice_harmonizer(HARMONIZER)

    bar_offset = 0
    for s, name in enumerate(SECTION_LABELS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = SECTION_PROFILE[s]
        a, b = RESULTANTS[s]
        from workflows.cell_engine import CellContext

        def make_ctx(reg, vidx, iname, harmony_plan):
            tones = tuple(harmony_plan.chord_at(0).chord_tones()) if harmony_plan else ()
            return CellContext(
                key=KEY, pattern=PATTERN,
                chord_tones=tones,
                register=reg, density=1.0,
                root_midi=ROOT_MIDI,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=harmony_plan, voice_idx=vidx,
                instrument_name=iname,
            )

        # --- Lead (Rhodes): resultant montage, snap + grid + vary -----------
        lead_ctx = make_ctx((lo, hi), 0, "rhodes", plan_slice)
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Counter (tinkle bell): inverted-color resultant, in-scale-only --
        cnt_ctx = make_ctx(REG_COUNTER, 1, "tinkle_bell", None)
        cseed = (SEED * 1013 + s)
        cnt_unit = realize(all_cnt[s], cnt_ctx, "counter", grid=GRID,
                           scale_pcs=SCALE_PCS, variation="style",
                           method_id=METHOD_ID, variation_seed=cseed)
        cnt_unit = re_lock_grid(cnt_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Counter", name, cnt_unit)

        # --- Pad (synth pad): harmoniser-voiced comping ----------------------
        pad_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        pad_unit = MusicUnit()
        for e in pad_events:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            pad_unit.add_event(e)
        pad_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Pad", name, pad_unit)

        # --- Bass (electric bass / 808-style): chord-tone half-time line -----
        bass_unit = MusicUnit()
        for e in _bass_section(s, plan_slice, section_bars, section_len):
            bass_unit.add_event(e)
        bass_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Drums (trap kit) ------------------------------------------------
        drum_unit = MusicUnit()
        for e in _drum_section(s, section_bars):
            drum_unit.add_event(e)
        drum_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"
    return composer


def _bass_section(s, plan_slice, section_bars, section_len):
    """Trap 808-style sub bass. Section density: spare -> half-time -> pulse."""
    evs = []
    for b in range(section_bars):
        ch = plan_slice.chord_at(b)
        tones = list(ch.chord_tones())
        root = _in_register(tones[0], REG_BASS[0], REG_BASS[1])
        fifth = _in_register(tones[2], REG_BASS[0], REG_BASS[1])
        base = b * BAR
        if s == 0:                       # Intro: held tonic (sparse)
            evs.append(MusicEvent(root, 86, base, min(base + BAR, section_len)))
        elif s in (1, 4):                # Build/Breakdown: half-time root 1 & 3
            evs.append(MusicEvent(root, 96, base, base + 480))
            evs.append(MusicEvent(root, 88, base + 1920 // 2, base + 1440))
        elif s in (2, 5):                # Rise/Rebuild: root + fifth
            evs.append(MusicEvent(root, 100, base, base + 480))
            evs.append(MusicEvent(fifth, 92, base + 960, base + 1440))
        elif s == 3:                     # Peak: driving 8th pulse
            for k in range(8):
                p = root if k % 2 == 0 else fifth
                evs.append(MusicEvent(p, 104 if k == 0 else 90,
                                      base + k * 240,
                                      min(base + k * 240 + 200, section_len)))
        else:                            # Resolve: held tonic
            evs.append(MusicEvent(root, 90, base, min(base + BAR, section_len)))
    for e in evs:
        e.end_tick = min(e.end_tick, section_len)
    return evs


def _drum_section(s, section_bars):
    """Trap kit (ch9): half-time kick/clap, 8th hats (sparse) / 16th rolls."""
    evs = []
    for b in range(section_bars):
        t0 = b * BAR
        # --- hi-hats --------------------------------------------------------
        if s in (0, 1, 4, 6):            # sparse sections: 8th hats
            for k in range(8):
                vel = 56 if k % 2 == 0 else 38
                evs.append(MusicEvent(42, vel, t0 + k * 240, t0 + k * 240 + 60))
        else:                            # dense sections: 16th roll
            for k in range(16):
                vel = 50 if k % 2 == 0 else 32
                if k % 4 == 2:
                    vel = 62
                evs.append(MusicEvent(42, vel, t0 + k * GRID, t0 + k * GRID + 60))
        # --- kick + clap (half-time backbeat) --------------------------------
        if s in (1, 2, 3, 5):            # kick on 1 & 3
            evs.append(MusicEvent(36, 100, t0, t0 + 120))
            evs.append(MusicEvent(36, 92, t0 + 960, t0 + 1080))
        if s in (2, 3, 5):               # trap clap on 3
            evs.append(MusicEvent(39, 88, t0 + 960, t0 + 1080))
        if s == 3:                       # Peak: snare roll into beat 4
            for k in (14, 15):
                evs.append(MusicEvent(38, 68, t0 + k * GRID, t0 + k * GRID + 60))
        if s == 6:                       # Resolve: sparse single kick
            evs.append(MusicEvent(36, 80, t0, t0 + 120))
    return evs


# ============================================================================
# Audits (read-only mido)
# ============================================================================
def grid_audit(midi_path):
    import mido
    mid = mido.MidiFile(str(midi_path))
    off_16, total = 0, 0
    for track in mid.tracks:
        t = 0
        for m in track:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                if getattr(m, "channel", None) == 9:
                    continue
                total += 1
                if t % 120 != 0:
                    off_16 += 1
    return {"off_16": off_16, "total": total}


def zero_drift_audit(midi_path):
    import mido
    mid = mido.MidiFile(str(midi_path))
    lengths = []
    for track in mid.tracks[1:]:
        t = 0
        mx = 0
        for m in track:
            t += m.time
            if m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                mx = max(mx, t)
        lengths.append(mx)
    return {"track_max_ticks": lengths, "distinct_lengths": len(set(lengths))}


def harmony_audit(midi_path, chord_pcs_by_bar):
    import mido
    mid = mido.MidiFile(str(midi_path))
    results = {}
    names = ["Lead", "Counter", "Pad", "Bass", "Drums"]
    for i, track in enumerate(mid.tracks[1:]):
        ch = None
        for m in track:
            if getattr(m, "channel", None) is not None and m.type == "note_on":
                ch = m.channel
                break
        notes = []
        t = 0
        for m in track:
            t += m.time
            chm = getattr(m, "channel", None)
            if chm == 9 or m.type == "program_change":
                continue
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": t, "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        vname = names[i] if i < len(names) else f"track{i+1}"
        if not pitched:
            results[vname] = {"audible": 0, "passes": True}
            continue
        if ch in (0, 1):                 # melodic (lead/counter): in-scale-only
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-scale-only"
        else:                            # harmony (pad/bass): in-chord
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-chord"
        results[vname] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": mode, "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


# ============================================================================
# Render + master
# ============================================================================
def render_and_master(midi_path, out_name):
    sf = discover_soundfont()
    wav = AUDIO_DIR / f"{out_name}.wav"
    ogg = AUDIO_DIR / f"{out_name}.ogg"
    r = subprocess.run(
        [fluidsynth_bin(), "-ni", "-g", "1.2", "-F", str(wav), sf, str(midi_path)],
        capture_output=True, text=True)
    if r.returncode != 0 or not wav.exists() or wav.stat().st_size < 1000:
        raise RuntimeError(f"fluidsynth failed: {r.stderr[-400:]}")
    audio, sr = read_wav(str(wav))
    target = target_for_style(STYLE)
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0,
                           sample_rate=sr)
    write_wav(str(wav), mastered, sr, normalize=False)
    r2 = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
         "-codec:a", "libopus", "-application", "voip", "-b:a", "48k", str(ogg)],
        capture_output=True, text=True)
    if r2.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
    mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    return {
        "wav_bytes": wav.stat().st_size,
        "ogg_bytes": ogg.stat().st_size,
        "lufs": rep["integrated_lufs"],
        "dbtp": rep["true_peak_db"],
        "silence_ratio": silent,
        "target_lufs": target,
        "duration": float(len(mono) / sr),
    }


# ============================================================================
# Main
# ============================================================================
def main():
    n_bars = sum(BARS_PER)

    print("=== Phase 1: raw Schillinger resultant draft ===")
    all_raw, all_reg, all_cnt = [], [], []
    lrng = random.Random(SEED + 1)
    crng = random.Random(SEED + 2)
    for s in range(len(SECTION_LABELS)):
        lo, hi = SECTION_PROFILE[s]
        section_len = BARS_PER[s] * BAR
        a, b = RESULTANTS[s]
        raw = schillinger_raw(section_len, (lo, hi), lrng, a, b)
        cnt = schillinger_raw(section_len, (72, 93), crng, a, b,
                              color_invert=True, onset_shift=1)
        all_raw.append(raw)
        all_reg.append((lo, hi))
        all_cnt.append(cnt)
        print(f"  {SECTION_LABELS[s]}: resultant({a},{b})="
              f"{resultant_onsets(a, b)} lead {len(raw)} raw, "
              f"counter {len(cnt)} raw")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"  harmonizer={HARMONIZER} order={COMPOSE_ORDER}")

    print("\n=== Phase 2: realize + harmony + trap band ===")
    composer = build_phase2(all_raw, all_reg, all_cnt, full_plan)

    hz_instruments = {}
    for vname, iname in VOICES:
        try:
            hz_instruments[vname] = _instr_by_name(iname).humanize_dna
        except Exception:
            hz_instruments[vname] = None
    perfect_path = MIDI_DIR / f"{PROJECT}-perfect.mid"
    humanized_path = MIDI_DIR / f"{PROJECT}-humanized.mid"
    hz = export_dual(composer, str(perfect_path), str(humanized_path),
                     style=STYLE, seed=HZ_SEED, bpm=BPM,
                     instruments=hz_instruments)
    print(f"  perfect.mid   -> {perfect_path.name}")
    print(f"  humanized.mid -> {humanized_path.name}")

    chord_pcs_by_bar = {}
    for b, ch in enumerate(full_plan.chords):
        chord_pcs_by_bar[b] = tuple(set(t % 12 for t in ch.chord_tones()))

    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:     distinct={drift['distinct_lengths']} lengths={drift['track_max_ticks']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {st} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance ---------------------------------------------------------
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "resultants": RESULTANTS, "chord_cycle": CHORD_CYCLE,
        "source": "242-trap-phase",
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}",
                     "project:242-trap-phase"],
            parameters=prov_meta)

    # --- summary + params ---------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY, "bpm": BPM, "form": FORM,
        "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": n_bars,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS, "resultants": RESULTANTS,
        "chord_cycle": CHORD_CYCLE, "source": "242-trap-phase",
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 351, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "resultants": RESULTANTS, "chord_cycle": CHORD_CYCLE,
        "signature": SIGNATURE, "source": "242-trap-phase",
    }, indent=2))

    # --- grid visualization -------------------------------------------------
    viz = ["# Grid visualization — 351 Trap Schillinger Resultants",
           "D natural minor, 140 BPM, 7 sections = 40 bars.",
           "Schillinger resultant of interference: union of two periodic",
           "onset streams (periods a x b) per bar.",
           "Pitch = chord-cycle arpeggio contour."]
    for s, name in enumerate(SECTION_LABELS):
        a, b = RESULTANTS[s]
        ons = set(resultant_onsets(a, b))
        row = "".join("█" if k in ons else "░" for k in range(16))
        viz.append(f"{name:4s} r({a},{b}) 16th:[{row}]")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift,
                  harm, hz, renders)
    _write_readme(n_bars, full_plan)
    _write_index(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm)

    print("\n=== DONE ===")
    return summary


def _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm,
                  hz, renders):
    lines = [
        f"# REPORT — {PROJECT}",
        "",
        f"- **Project:** {PROJECT} (351)",
        f"- **Source:** 242-trap-phase (Trap / Method 026 Deconstructive Phase-Shift Minimalism)",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} — {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} — {len(SECTION_LABELS)} sections = {n_bars} bars (source: 5 sections = 32 bars)",
        f"- **Harmoniser:** `{HARMONIZER}`, compose_order={COMPOSE_ORDER}",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Why this piece differs from last night",
        "- 350 was Tango (032 Isorhythmic Talea-Color, functional close-triad);",
        "  tonight is Trap (018 Schillinger Resultants) — a rhythm-interference",
        "  method (union of two period streams) with chord-cycle pitch.",
        "",
        "## Method 018 — Schillinger Resultants",
        "- **Resultant r(a,b):** sorted union of two periodic onset streams of",
        "  periods a and b (16th units) within one bar. For coprime a,b the union",
        "  holds a+b-1 attacks — the 'resultant' interference grid.",
        "- **Per-section generators:** " + ", ".join(
            f"{la}:r({a},{b})" for la, (a, b) in zip(SECTION_LABELS, RESULTANTS)),
        "- **Chord-cycle pitch:** id + cyclic arpeggio contour "
        f"{CHORD_CYCLE} mapped to the bar's 7th chord then snapped to scale.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** — {inst.name} (program {inst.midi_program})"
                     f"{' [ch 9 drums]' if iname == 'drum_kit' else ''}")
    lines += ["", "## Chord progression (per-bar pitch classes)"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {pcs}  (tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")
    lines += ["- **Humanization:**"]
    if isinstance(hz, dict):
        for k in ("seed", "style", "profiles"):
            if k in hz:
                lines.append(f"  - {k}: {hz[k]}")
    lines += ["", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
                     f"(target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `params.json`, `REPORT.md`, `index.html`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(n_bars, full_plan):
    lines = [
        f"# {PROJECT}",
        "",
        f"Autonomous nightly rework (Trap / method 018 Schillinger Resultants).",
        f"Source: 242-trap-phase (Trap / Method 026).",
        "",
        f"- **Style:** trap | **Key:** D natural minor | **BPM:** 140",
        f"- **Form:** cinematic-build-extended (7 sections = {n_bars} bars, up from 32)",
        f"- **Method:** 018 (concrete, Rules-Based) — resultant-of-interference rhythm",
        f"- **Harmoniser:** {HARMONIZER} (compose_order {COMPOSE_ORDER})",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` — grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` — style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` — raw Schillinger draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


def _write_index(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm):
    BLOCK = "\u2588"
    SPACE = "\u2591"
    rows = []
    for s, name in enumerate(SECTION_LABELS):
        a, b = RESULTANTS[s]
        ons = set(resultant_onsets(a, b))
        cells = "".join(
            '<span class="{c}">{g}</span>'.format(
                c=("on" if k in ons else "off"),
                g=(BLOCK if k in ons else SPACE)) for k in range(16))
        rows.append(f"<tr><td>{name}</td><td>r({a},{b})</td>"
                    f"<td class=\"grid\">{cells}</td></tr>")
    voicing_rows = []
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        ch = 9 if iname == "drum_kit" else VOICES.index((vname, iname))
        mode = "percussion" if iname == "drum_kit" else (
            "in-scale-only" if ch in (0, 1) else "in-chord")
        voicing_rows.append(
            f"<tr><td>{vname}</td><td>{inst.name}</td><td>{inst.midi_program}</td>"
            f"<td>{ch}</td><td>{mode}</td></tr>")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>351 — Trap Schillinger Resultants Rework</title>
<style>
  :root {{ --bg:#050507; --accent:#00d992; --surface:#101010; --muted:#777; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:#e8e8e8;
         font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; }}
  header {{ padding:34px 28px 22px; border-bottom:1px solid #1c1c1c; }}
  h1 {{ font-size:60px; line-height:1.0; margin:0 0 8px; color:var(--accent); }}
  .sub {{ color:var(--muted); font-family:"JetBrains Mono",monospace; font-size:13px; }}
  main {{ padding:24px 28px; display:grid; gap:20px; }}
  .card {{ background:var(--surface); border:1px solid #1a1a1a; border-radius:10px;
          padding:18px 20px; }}
  h2 {{ font-size:15px; text-transform:uppercase; letter-spacing:.08em;
       color:var(--accent); margin:0 0 12px; }}
  table {{ border-collapse:collapse; width:100%; font-size:13px; }}
  th,td {{ text-align:left; padding:6px 10px; border-bottom:1px solid #1c1c1c;
          font-family:"JetBrains Mono",monospace; }}
  th {{ color:var(--muted); font-weight:500; }}
  .grid {{ font-size:18px; letter-spacing:2px; white-space:nowrap; }}
  .grid .on {{ color:var(--accent); }}
  .grid .off {{ color:#2a2a2a; }}
  a {{ color:var(--accent); text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  audio {{ width:100%; margin-top:6px; }}
  .badge {{ display:inline-block; padding:2px 8px; border-radius:20px;
           background:#0c2b21; color:var(--accent); font-size:11px;
           font-family:"JetBrains Mono",monospace; margin-right:6px; }}
</style>
</head>
<body>
<header>
  <h1>351 · Trap Schillinger Resultants</h1>
  <div class="sub">source: 242-trap-phase · method 018 Schillinger Resultants (concrete) · D natural minor · 140 BPM · 7 &times; ({' / '.join(map(str, BARS_PER))}) = {n_bars} bars</div>
  <div style="margin-top:10px">
    <span class="badge">trap</span><span class="badge">{HARMONIZER}</span>
    <span class="badge">{COMPOSE_ORDER}</span><span class="badge">perfect+humanized</span>
  </div>
</header>
<main>
  <div class="card">
    <h2>Schillinger Resultant DNA (per section)</h2>
    <table>
      <tr><th>Section</th><th>Resultant</th><th>16th grid</th></tr>
      {''.join(rows)}
    </table>
  </div>
  <div class="card">
    <h2>Voices</h2>
    <table>
      <tr><th>Voice</th><th>Instrument</th><th>GM</th><th>Ch</th><th>Audit</th></tr>
      {''.join(voicing_rows)}
    </table>
  </div>
  <div class="card">
    <h2>Listen</h2>
    <table>
      <tr><th>Render</th><th>Audio</th><th>MIDI</th></tr>
      <tr><td>perfect (grid-locked)</td>
          <td><audio controls preload="none" src="Audio/{PROJECT}-perfect.ogg"></audio></td>
          <td><a href="MIDI/{PROJECT}-perfect.mid">.mid</a></td></tr>
      <tr><td>humanized</td>
          <td><audio controls preload="none" src="Audio/{PROJECT}-humanized.ogg"></audio></td>
          <td><a href="MIDI/{PROJECT}-humanized.mid">.mid</a></td></tr>
      <tr><td>phase 1 (raw resultant draft)</td>
          <td><audio controls preload="none" src="Audio/{PROJECT}-phase1.ogg"></audio></td>
          <td><a href="MIDI/{PROJECT}-phase1.mid">.mid</a></td></tr>
    </table>
  </div>
  <div class="card">
    <h2>Verification</h2>
    <table>
      <tr><th>Check</th><th>Value</th><th>Gate</th></tr>
      <tr><td>Grid (perfect)</td><td>off-16th = {grid_perfect['off_16']} / {grid_perfect['total']}</td><td>must be 0</td></tr>
      <tr><td>Grid (humanized)</td><td>off-16th = {grid_humanized['off_16']} / {grid_humanized['total']}</td><td>must be &gt; 0</td></tr>
      <tr><td>Zero-drift</td><td>distinct track lengths = {drift['distinct_lengths']}</td><td>must be 1</td></tr>
    </table>
  </div>
</main>
</body>
</html>
"""
    (BASE / "index.html").write_text(html)


if __name__ == "__main__":
    main()
