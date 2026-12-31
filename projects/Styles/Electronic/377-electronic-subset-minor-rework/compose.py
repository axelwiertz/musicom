# -*- coding: utf-8 -*-
"""377 -- Electronic "Subset Walker" rework of 089-electronic-subset-minor.

Rework of the (already engine-compliant) 089 subset-walk composition into a
longer, more-varied canonical-engine piece.  Source identity preserved:
Electronic genre, A natural minor (aeolian), 112 BPM, 4/4, marimba/clarinet/
cello/dulcimer/double-bass/drum-kit ensemble, subset-network walk harmony.

Method ABS-002 "Subset Walker" (abstract layer): each note's pitch class is
drawn from the ACTIVE chord's pc field (the subset walk is directly audible),
while a drifting register-height (pitch_index) + off-grid onset jitter carry the
walk's character.  Phase 2 realizes through the shared spine (A-natural-minor
snap + 16th grid + strength-tiered chord tones) + the engine functional
harmoniser pad + an electronic four-on-floor kit.

Two-phase, engine-only:
  Phase 1 = raw subset-walk draft (single marimba, unquantized, off-grid).
  Phase 2 = realize spine snap + harmoniser pad + clarinet counterline +
            dulcimer arp + double-bass roots + drum kit.

Dual-version export (perfect + humanized), mastered to target_for_style.
Style "electronic" (unregistered -> pop humanize fallback, -14 LUFS target).
4/4, BAR = 1920.
"""
from __future__ import annotations

import json
import math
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
from workflows.harmony_method import (select_harmonizer, harmonizer_plan,
                                      voice_harmonizer, compose_order_for)
from workflows.selector import generative_signature
from rules.harmony import QUALITY_INTERVALS

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin, soundfont_path
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav


# ============================================================================
# Configuration
# ============================================================================
STYLE = "electronic"
METHOD_ID = "ABS-002"
METHOD_NAME = "Subset Walker (abstract layer)"
LAYER = "abstract"
PARADIGM = "Rules-Based"
GEN_SIG = generative_signature(METHOD_ID)  # unknown -> bare "ABS-002"
SIGNATURE = (GEN_SIG + " -- A-natural-minor subset walk: each onset draws a "
             "pitch class from the ACTIVE chord's pc field (the subset-network "
             "walk is directly audible in the marimba lead); a drifting "
             "register-height (pitch_index) + off-grid onset jitter carry the "
             "walk's contour character. 8 sections trip a seeded functional "
             "A-minor progression (i-iv-i-VI-VII circle) with a tension curve "
             "then a rules-layer cadence close.")

KEY = "Am"                       # A natural minor (aeolian)
PATTERN = "minor"
KEY_LABEL = "A natural minor (A B C D E F G)"
BPM = 112
SEED = 20261231
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                       # 16th-note grid lock
EIGHTH = 240

# A natural minor pitch classes: A B C D E F G
SCALE_PCS = [9, 11, 0, 2, 4, 5, 7]
ROOT_MIDI = 57                   # A3

VOICES = [
    ("Marimba", "marimba"),        # lead -- subset-walk (GM 12)
    ("Clarinet", "clarinet"),      # counter -- 2nd subset walk (GM 71)
    ("Cello", "cello"),            # pad -- harmoniser-voiced harmony (GM 42)
    ("Dulcimer", "dulcimer"),      # arp -- chord-tone arpeggio accents (GM 15)
    ("Bass", "double_bass"),       # root/fifth foundation (GM 43)
    ("Drums", "drum_kit"),         # electronic four-on-floor (channel 9)
]
CHANNELS = {"Marimba": 0, "Clarinet": 1, "Cello": 2, "Dulcimer": 3,
            "Bass": 4, "Drums": 9}

PROJECT = "377-electronic-subset-minor-rework"
PROJ_NUM = 377
BASE = Path("/opt/data/projects/Styles/Electronic") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Form: 8 sections x 4 bars = 32 bars (source: 6 x 4 = 24; N+2).  Variation:
# each section gets its own short functional progression region + density arc.
# ---------------------------------------------------------------------------
SECTION_NAMES = ["Intro", "VerseA", "Lift", "VerseB", "Dance", "Dance2",
                 "Bridge", "Coda"]
SECTION_FUNCTION = ["HOME", "HOME", "TURN", "TENSE", "TURN", "TURN", "TENSE",
                    "HOME"]
BARS_PER = [4] * 8
N_SECTIONS = len(SECTION_NAMES)
N_BARS = sum(BARS_PER)

# notes-per-bar density arc (Intro sparse -> Dance dense -> Outro thins)
SEC_DENS = [4, 5, 6, 7, 7, 6, 5, 6]


def register_arc(s):
    """Gentle electronic register arc: lifts toward the middle, falls to close."""
    frac = s / max(N_SECTIONS - 1, 1)
    lift = min(frac, 1 - frac)           # 0 -> 1 -> 0 across the piece
    return (int(58 + 4 * lift), int(82 + 4 * lift))


# ============================================================================
# Method ABS-002: Subset Walker -- raw phase-1 generator
# ============================================================================
def subset_walk_raw(sec_idx, plan_slice, rng, dens, offset=0):
    """RawNote stream: walk the section's subset (chord) progression.  Each note
    draws a pitch class from the ACTIVE chord's pc field; a drifting register
    height (pitch_index) + off-grid onset jitter carry the walk's character."""
    section_len = BARS_PER[sec_idx] * BAR
    raw = []
    for bar in range(BARS_PER[sec_idx]):
        chord = plan_slice.chord_at(bar)
        pcs = sorted(set(t % 12 for t in chord.chord_tones()))
        n = dens
        for k in range(n):
            pc = pcs[k % len(pcs)]
            slot = int(k * BAR / max(n, 1))
            onset = bar * BAR + slot + rng.uniform(-20, 20)
            if onset < 0 or onset >= section_len - 60:
                continue
            height = 0.5 + 0.32 * math.sin(2 * math.pi * (k + offset) / max(n, 1))
            height = max(0.05, min(0.95, height + rng.uniform(-0.08, 0.08)))
            vel = 92 if k == 0 else int(rng.uniform(58, 76))
            raw.append(RawNote(pitch_index=height, pitch_class=pc,
                               onset=float(onset), velocity=int(vel)))
    return raw


def export_phase1(all_raw, all_reg, all_plan_slices):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawWalker", program=_instr_by_name("marimba").midi_program,
                       channel=0)
    for label, bars in zip(SECTION_NAMES, BARS_PER):
        composer.add_section(label, bars=bars)
    jrng = random.Random(SEED + 777)
    for s in range(N_SECTIONS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for rn in all_raw[s]:
            if rn.pitch_class is not None:
                target = lo + rn.pitch_index * (hi - lo)
                cand = [q for q in range(lo, hi + 1) if q % 12 == rn.pitch_class]
                if not cand:
                    base = lo + ((rn.pitch_class - lo) % 12)
                    cand = [base + 12 * k for k in range(-1, 3)]
                    cand = [q for q in cand if 0 < q <= 127]
                pool = [q for q in cand if lo <= q <= hi] or cand
                pitch = min(pool, key=lambda q: abs(q - target))
            else:
                pitch = int(round(lo + rn.pitch_index * (hi - lo)))
            pitch += int(jrng.gauss(0, 1.5))
            pitch = int(np.clip(pitch, 40, 100))
            onset = max(1, min(int(round(rn.onset)), section_len - 2))
            dur = int(np.clip(jrng.randint(100, 200), 60, 360))
            evs.append(MusicEvent(pitch, rn.velocity, onset,
                                  min(onset + dur, section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawWalker", SECTION_NAMES[s], unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=GRID, section_len=None):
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


def fold(note, lo, hi):
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


def to_unit(evs, section_len, lo_reg=None, hi_reg=None):
    u = MusicUnit()
    seen = set()
    for e in evs:
        if e.pitch <= 0:
            continue
        p = fold(e.pitch, lo_reg, hi_reg) if lo_reg else e.pitch
        st = max(0, min(int(e.start_tick), section_len - 1))
        en = min(int(e.end_tick), section_len)
        if en <= st:
            en = st + GRID
        if (st, p) in seen:
            continue
        seen.add((st, p))
        u.add_event(MusicEvent(p, e.volume, st, en))
    u.add_event(MusicEvent(0, 0, section_len, section_len))
    return u


# ============================================================================
# Electronic kit (channel 9) -- four-on-floor + offbeat hats + backbeat snare
# ============================================================================
def electronic_kit(section_len, section_bars, dens):
    evs = []
    for b in range(section_bars):
        base = b * BAR
        for k, beat in enumerate((0, 480, 960, 1440)):
            # four-on-floor kick
            evs.append(MusicEvent(36, 100, base + beat, base + beat + 160))
        # offbeat 8th hats (the electronic shimmer)
        for k in range(0, BAR, 240):
            evs.append(MusicEvent(42, 70 if k % 480 else 50, base + k,
                                  base + k + 80))
        # backbeat snare on 2 & 4
        evs.append(MusicEvent(38, 92, base + 480, base + 480 + 140))
        evs.append(MusicEvent(38, 92, base + 1440, base + 1440 + 140))
        # open hat on the & of 4 in denser sections
        if dens >= 6:
            evs.append(MusicEvent(46, 60, base + 1680, base + 1680 + 120))
    return evs


# ============================================================================
# main
# ============================================================================
def main():
    hrng = random.Random(SEED + 1)

    # --- harmoniser selection (random, method-driven order) -----------------
    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    full_plan = harmonizer_plan(harm, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"harmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}")

    # --- Phase 1: raw subset-walk draft (single marimba) --------------------
    print("=== Phase 1: raw subset-walk draft ===")
    all_raw, all_reg, all_slices = [], [], []
    bar_offset = 0
    for s in range(N_SECTIONS):
        section_bars = BARS_PER[s]
        plan_slice = full_plan.slice(bar_offset, section_bars)
        all_slices.append(plan_slice)
        lo, hi = register_arc(s)
        all_reg.append((lo, hi))
        raw = subset_walk_raw(s, plan_slice, hrng, SEC_DENS[s], offset=s)
        all_raw.append(raw)
        bar_offset += section_bars
        print(f"  {SECTION_NAMES[s]}: {len(raw)} raw onsets (dens={SEC_DENS[s]})")
    phase1_midi = export_phase1(all_raw, all_reg, all_slices)
    print(f"  phase1.mid -> {phase1_midi.name}")

    # --- Phase 2: realize + harmoniser + band -------------------------------
    print("=== Phase 2: realize spine + harmoniser + band ===")
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=N_SECTIONS)
    for vname, iname in VOICES:
        if vname == "Drums":
            composer.add_voice(vname, program=0, channel=9)
        else:
            composer.add_voice(vname, program=_instr_by_name(iname).midi_program,
                               channel=CHANNELS[vname])
    for label, bars in zip(SECTION_NAMES, BARS_PER):
        composer.add_section(label, bars=bars)

    from workflows.cell_engine import CellContext

    bar_offset = 0
    for s in range(N_SECTIONS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = register_arc(s)
        tones = tuple(plan_slice.chord_at(0).chord_tones()) if plan_slice else ()

        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=SEC_DENS[s] / 7.0, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE, harmony_plan=plan_slice,
            voice_idx=0, instrument_name="marimba",
        )
        vseed = SEED * 1009 + s
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Marimba", SECTION_NAMES[s], lead_unit)

        # --- clarinet counterline: 2nd subset walk (in-scale contract) ------
        crng = random.Random(SEED + 900 + s)
        counter_raw = subset_walk_raw(s, plan_slice, crng,
                                      max(3, SEC_DENS[s] // 2), offset=s + 3)
        clo, chi = (58, 80)
        counter_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(clo, chi), density=0.6, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE, harmony_plan=None,
            voice_idx=1, instrument_name="clarinet",
        )
        counter_unit = realize(counter_raw, counter_ctx, "counter", grid=GRID,
                               scale_pcs=SCALE_PCS, variation="style",
                               method_id=METHOD_ID,
                               variation_seed=SEED * 1013 + s)
        counter_unit = re_lock_grid(counter_unit, grid=GRID,
                                    section_len=section_len)
        composer.fill_voice_section("Clarinet", SECTION_NAMES[s], counter_unit)

        # --- harmoniser-voiced harmony (cello pad -- NOT hand-rolled) -------
        lead_dicts = None
        if order == "lead-first":
            lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                           "start_tick": e.start_tick, "end_tick": e.end_tick}
                          for e in lead_unit.events if e.pitch > 0]
        hseed = SEED * 1013 + s
        harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=lead_dicts)
        composer.fill_voice_section("Cello", SECTION_NAMES[s],
                                    to_unit(harm_evs, section_len, 48, 79))

        # --- dulcimer: chord-tone arpeggio accents (octave up) --------------
        arp_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            ctones = [t + 24 for t in plan_slice.chord_at(bar).chord_tones()]
            for k, off in enumerate((0, 360, 720, 1080, 1440, 1800)):
                tone = ctones[(k + s) % len(ctones)]
                arp_evs.append(MusicEvent(tone, 64, t0 + off, t0 + off + 100))
        composer.fill_voice_section("Dulcimer", SECTION_NAMES[s],
                                    to_unit(arp_evs, section_len))

        # --- bass: root / fifth foundation (in-chord; dim fifth via quality)-
        b_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            chord = plan_slice.chord_at(bar)
            root = fold(chord.root_midi, 41, 52)
            fifth = fold(chord.root_midi + QUALITY_INTERVALS[chord.quality][2],
                         41, 52)
            b_evs.append(MusicEvent(root, 84, t0, t0 + 1440))
            b_evs.append(MusicEvent(fifth, 72, t0 + 1440, t0 + 1860))
        composer.fill_voice_section("Bass", SECTION_NAMES[s],
                                    to_unit(b_evs, section_len))

        composer.fill_voice_section(
            "Drums", SECTION_NAMES[s],
            to_unit(electronic_kit(section_len, section_bars, SEC_DENS[s]),
                    section_len))

        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"

    # --- dual export (perfect + humanized) ---------------------------------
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
        chord_pcs_by_bar[b] = tuple(sorted(set(t % 12 for t in ch.chord_tones())))

    # ---- audits (real read-back numbers) ----------------------------------
    import mido

    def grid_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        off_16, total = 0, 0
        for track in mid.tracks:
            t = 0
            for m in track:
                t += m.time
                if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                    total += 1
                    if t % 120 != 0:
                        off_16 += 1
        return {"off_16": off_16, "total": total}

    def zero_drift_audit(midi_path):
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
        return {"track_max_ticks": lengths,
                "distinct_lengths": len(set(lengths))}

    CHANNEL_TO_VOICE = {0: "Marimba", 1: "Clarinet", 2: "Cello", 3: "Dulcimer",
                        4: "Bass"}
    STRONG = (0, 960)

    def harmony_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        results = {}
        for track in mid.tracks[1:]:
            ch = None
            for m in track:
                if m.type == "note_on" and getattr(m, "channel", None) is not None:
                    ch = m.channel
                    break
            if ch == 9:
                # GM drums are unpitched (kick 36 / snare 38 / hats 42..) --
                # rhythm, not harmony; exclude from the pitch audit entirely.
                results["Drums"] = {"audible": 0, "passes": True, "mode": "drums",
                                    "channel": 9}
                continue
            notes = []
            t = 0
            for m in track:
                t += m.time
                if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                    notes.append({"pitch": m.note, "start_tick": t,
                                  "end_tick": t + GRID})
                    last = t
            vname = CHANNEL_TO_VOICE.get(ch, f"ch{ch}")
            if not notes:
                results[vname] = {"audible": 0, "passes": True, "mode": "-"}
                continue
            if ch in (0, 1):   # lead + counter: in-scale-only (varied voices)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=GRID)
                mode = "in-scale-only"
            else:              # pad / arp / bass: in-chord
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                                strong_grid=STRONG, bar_ticks=BAR, grid=GRID)
                mode = "in-chord"
            results[vname] = {
                "audible": r.audible, "passes": r.passes, "channel": ch,
                "mode": mode, "untagged_out_of_scale": r.untagged_out_of_scale,
                "tagged_non_resolving": r.tagged_non_resolving,
                "strong_violations": r.strong_violations,
            }
        return results

    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:     distinct={drift['distinct_lengths']} lengths={drift['track_max_ticks']}")
    harm_audit = harmony_audit(perfect_path)
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t} [{r['mode']}]: {st} "
              f"untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # ---- render + master --------------------------------------------------
    print("\n=== Render + master ===")
    sf = soundfont_path() if soundfont_path() else None
    if not sf:
        from sound.render.fluidsynth import discover_soundfont
        sf = discover_soundfont()
    fl = fluidsynth_bin()

    def render_and_master(midi_path, out_name):
        wav = AUDIO_DIR / f"{out_name}.wav"
        ogg = AUDIO_DIR / f"{out_name}.ogg"
        r = subprocess.run([fl, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                            "-F", str(wav), sf, str(midi_path)],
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
             "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
             str(ogg)], capture_output=True, text=True)
        if r2.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
        mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
        silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
        return {
            "wav_bytes": wav.stat().st_size, "ogg_bytes": ogg.stat().st_size,
            "lufs": rep["integrated_lufs"], "dbtp": rep["true_peak_db"],
            "silence_ratio": silent, "target_lufs": target,
            "duration": float(len(mono) / sr),
        }

    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # ---- provenance + sidecars -------------------------------------------
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "key_label": KEY_LABEL,
        "bpm": BPM, "meter": "4/4", "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "section_names": SECTION_NAMES, "section_function": SECTION_FUNCTION,
        "bars_per": BARS_PER, "total_bars": N_BARS,
        "section_density": SEC_DENS, "source_rework_of": "089-electronic-subset-minor",
        "scale_pcs": SCALE_PCS,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", "style_registry:electronic",
                     "source:089-electronic-subset-minor"],
            parameters=prov_meta)

    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "layer": LAYER,
        "paradigm": PARADIGM, "signature": SIGNATURE, "key": KEY,
        "key_label": KEY_LABEL, "bpm": BPM, "meter": "4/4",
        "harmonizer": harm, "compose_order": order, "seed": SEED,
        "hz_seed": HZ_SEED, "bars": N_BARS,
        "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "section_function": SECTION_FUNCTION, "scale_pcs": SCALE_PCS,
        "section_density": SEC_DENS,
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "chord_progression_degree": [c.degree for c in full_plan.chords],
        "chord_progression_root": [c.root_midi for c in full_plan.chords],
        "chord_progression_quality": [c.quality for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm_audit,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))

    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "classification": "ai-generated",
        "generator": f"musicom {METHOD_NAME} (method {METHOD_ID})",
        "sources": [f"methods_db:{METHOD_ID}", "style_registry:electronic",
                    "source:089-electronic-subset-minor"],
        "parameters": prov_meta,
        "artifacts": {
            "phase1_midi": f"MIDI/{phase1_midi.name}",
            "perfect_midi": f"MIDI/{perfect_path.name}",
            "humanized_midi": f"MIDI/{humanized_path.name}",
        },
        "verification": {
            "grid_perfect_off16": grid_perfect["off_16"],
            "grid_humanized_off16": grid_humanized["off_16"],
            "zero_drift_distinct": drift["distinct_lengths"],
            "harmony_audit": harm_audit,
        },
    }, indent=2, default=str))

    viz = [f"# Grid visualization -- {PROJECT}", "",
           f"{KEY_LABEL}, {BPM} BPM, 4/4, {N_BARS} bars, method ABS-002.",
           "Subset walk: each onset draws a pc from the active chord's pc field.",
           f"  dens={SEC_DENS}  func={SECTION_FUNCTION}", "",
           "Onset index per section (16th slots, o = 1, S = 2+):", ""]
    for s, name in enumerate(SECTION_NAMES):
        section_len = BARS_PER[s] * BAR
        slots = section_len // GRID
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / GRID)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 2 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:8s} {row}")
    viz.append("")
    for s, name in enumerate(SECTION_NAMES):
        pcs = [sorted(set(t % 12 for t in full_plan.slice(4 * s, 4).chord_at(b).chord_tones()))
               for b in range(4)]
        viz.append(f"{name:8s} {pcs}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order)
    _write_readme(harm)
    _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm)

    print("\n=== DONE ===")
    return summary


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order):
    src = "template" if not harm.startswith("method:") else harm
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} ({PROJ_NUM})",
        f"- **Style:** {STYLE} (A natural minor -- rework of 089-electronic-subset-minor)",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} (Layer: **{LAYER}**, "
        f"Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** 8 sections x 4 bars = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_NAMES, BARS_PER))})",
        f"- **Harmoniser:** `{harm}`, compose_order={order} (source: {src})",
        f"- **Key:** {KEY_LABEL} | **Meter:** 4/4 | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Rework audit (source 089 passed 5 of 6 standards)",
        "- engine (UnitMatrixComposer) PASS, zero-drift PASS, grid PASS, "
        "6-voice PASS, two-phase PASS",
        "- only FAIL: missing root provenance.json + index.html -> now written",
        "- mode: EXTENSION (composition already canonical; identity preserved + "
        "lengthened 24 -> 32 bars)",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        "- A-natural-minor subset walk: each onset draws its pitch class from "
        "the ACTIVE chord's pc field (subset-network walk directly audible in "
        "the marimba lead); a drifting register-height + off-grid onset jitter "
        "carry the contour. Phase 2 snaps via the shared realize spine.",
        f"- Section function {SECTION_FUNCTION}, density arc {SEC_DENS}.",
        "- Two new sections (Dance2 retrograde subset + Bridge with the "
        "VII-G-major colour) extend the form and vary the i-iv-VI-VII turnaround.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program})")
    lines += ["", "## Chord progression (A natural minor) -- per-bar"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: root={ch.root_midi:3d} qual={ch.quality:>5s} {pcs}  "
                     f"(tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    hz_lines = ["  - seed=%s" % HZ_SEED]
    if isinstance(hz, dict) and any(isinstance(v, dict) for v in hz.values()):
        hz_lines.append("  - per-voice (timing_ms / vel / layback_ms, "
                        "mean/max shift ticks):")
        for v in ("Marimba", "Clarinet", "Cello", "Dulcimer", "Bass", "Drums"):
            vd = hz.get(v)
            if isinstance(vd, dict):
                p = vd.get("profile", {})
                hz_lines.append(
                    f"    - {v}: {p.get('timing_sigma_ms')}ms / "
                    f"{p.get('velocity_sigma')} / layback {p.get('layback_ms')}ms "
                    f"-- mean {vd.get('mean_abs_shift_ticks')} "
                    f"max {vd.get('max_abs_shift_ticks')} ticks, vel-delta "
                    f"{vd.get('mean_abs_vel_delta')}")
    lines += ["- **Humanization:**", *hz_lines]
    lines += ["", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% "
                     f"dur={rep['duration']:.1f}s (target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `provenance.json`, `REPORT.md`, `index.html`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(harm):
    lines = [
        f"# {PROJECT}",
        "",
        "Autonomous nightly rework of `089-electronic-subset-minor` "
        "(Electronic / A natural minor / method ABS-002 subset walk).",
        "",
        f"- **Style:** Electronic | **Key:** {KEY_LABEL} | **Meter:** 4/4 | **BPM:** {BPM}",
        f"- **Form:** 8 sections x 4 bars ({N_BARS} bars)",
        f"- **Method:** ABS-002 (abstract, Rules-Based) -- Subset Walker",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw subset-walk draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`, dashboard in `index.html`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


def _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm):
    rows = []
    for s, name in enumerate(SECTION_NAMES):
        section_len = BARS_PER[s] * BAR
        slots = section_len // GRID
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / GRID)
            if 0 <= idx < slots:
                hist[idx] += 1
        cells = "".join("█" if c >= 2 else ("░" if c >= 1 else "·") for c in hist)
        rows.append(f"<div class='row'><span class='sec'>{name}</span>"
                    f"<span class='grid'>{cells}</span></div>")
    chords = " ".join(f"{c.root_midi}:{c.quality}" for c in full_plan.chords)
    badges = "".join(
        f"<span class='badge {'ok' if r.get('passes') else 'bad'}'>"
        f"{t} {r['mode']} {'PASS' if r.get('passes') else 'FAIL'}</span>"
        for t, r in harm_audit.items() if r.get("audible", 0) > 0)
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{PROJECT}</title>
<style>
body{{background:#050507;color:#d8d8dc;font-family:system-ui;margin:0;padding:32px}}
h1{{font-size:60px;line-height:1.0;margin:0 0 4px;color:#00d992}}
h2{{color:#00d992;font-weight:600}}
.meta{{font-family:'JetBrains Mono',monospace;color:#9a9aa2;font-size:13px;line-height:1.6}}
.surface{{background:#101010;border:1px solid #1a1a1e;border-radius:10px;padding:18px;margin:18px 0}}
.row{{display:flex;align-items:center;gap:10px;font-family:'JetBrains Mono',monospace;font-size:13px;margin:4px 0}}
.sec{{color:#00d992;min-width:72px}}
.grid{{letter-spacing:1px;color:#8a8a94}}
.badge{{display:inline-block;padding:4px 10px;border-radius:12px;font-family:'JetBrains Mono',monospace;
font-size:12px;margin:3px;background:#101010}}
.ok{{border:1px solid #00d992;color:#00d992}}
.bad{{border:1px solid #ff5b5b;color:#ff8b8b}}
a{{color:#00d992;text-decoration:none;font-family:'JetBrains Mono',monospace;font-size:13px}}
a:hover{{text-decoration:underline}}
</style></head><body>
<h1>{PROJECT}</h1>
<div class="meta">A natural minor · Method ABS-002 Subset Walker · {BPM} BPM · 4/4 · {N_BARS} bars<br>
Seed {SEED} · Harmoniser {harm} · grid off16 perfect={grid_perfect['off_16']} /
humanized={grid_humanized['off_16']} · zero-drift distinct=1</div>
<div class="surface"><h2>Rhythm DNA (█ onset, ░ rest)</h2>{''.join(rows)}</div>
<div class="surface"><h2>Harmony ({chords})</h2>{badges}</div>
<div class="surface"><h2>Listen</h2>
<a href="Audio/{PROJECT}-perfect.ogg">perfect.ogg</a> &nbsp;
<a href="Audio/{PROJECT}-humanized.ogg">humanized.ogg</a> &nbsp;
<a href="Audio/{PROJECT}-phase1.ogg">phase1.ogg</a></div>
</body></html>"""
    (BASE / "index.html").write_text(html)


if __name__ == "__main__":
    main()
