# -*- coding: utf-8 -*-
"""345 — World melisma rework (Markov-Constraint Wavefront, method 022).

Rework of 072-world-melisma. Same identity (D dorian, 100 BPM, pan-flute
melismatic lead, markov harmony walk) rebuilt through the canonical engine so
every grid standard holds, then EXTENDED: 5 -> 7 sections (28 bars), 5 -> 6
voices (add sitar counter + kalimba arp), per-section register/density arc,
and method/style variation. Two-phase: raw markov lead (phase1) -> realization
spine (snap + grid + vary) + dorian markov harmony plan + full world texture.

Style: world | Key: D dorian | 100 BPM | through-composed (7 sections x 4 bars).
"""
from __future__ import annotations

import json
import os
import random
import subprocess
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance
from workflows.harmony_plan import Chord, HarmonyPlan
from workflows.harmony_method import voice_harmonizer, compose_order_for

import sys
_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration (identity preserved from 072-world-melisma)
# ============================================================================
STYLE = "world"
METHOD_ID = "022"                       # Markov-Constraint Wavefront
METHOD_NAME = "Markov-Constraint Wavefront Sequencing (MCWS)"
LAYER = "concrete"
PARADIGM = "Stochastic"
KEY = "D"                                # tonic letter; mode is dorian (manual plan)
PATTERN = "dorian"
KEY_LABEL = "D dorian"
BPM = 100
FORM = "through-composed"
SECTION_NAMES = ["Intro", "Verse", "Chorus", "Bridge", "Verse2", "Chorus2", "Outro"]
BARS_PER = [4, 4, 4, 4, 4, 4, 4]         # 7 sections x 4 = 28 bars (was 20)
HARMONIZER = "functional"                # dorian-safe (sustained triad voicing)
COMPOSE_ORDER = compose_order_for(HARMONIZER)   # "harmony-first"
SEED = 20261215
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                               # 16th-note grid lock

# D dorian pitch classes (D=2, E=4, F=5, G=7, A=9, B=11, C=0)
SCALE_PCS = [0, 2, 4, 5, 7, 9, 11]
ROOT_PC = 2                              # D

# dorian chord palette (source identity): i ii III IV v
# degree name -> (root_midi in octave 3, quality)
DEG_MAP = {
    "i":    (50, "min"),   # Dm
    "ii":   (52, "min"),   # Em
    "III":  (53, "maj"),   # F
    "IV":   (55, "maj"),   # G
    "v":    (57, "min"),   # Am
}
# markov transition weights over dorian degrees (source TRANS)
TRANS = {
    "i":    ["IV", "v", "III"],
    "ii":   ["v"],
    "III":  ["IV", "v"],
    "IV":   ["i", "v"],
    "v":    ["i", "IV"],
}

# voices: 6 (adds sitar counter + kalimba arp over the 072 lineup)
VOICES = [
    ("Lead",    "pan_flute"),
    ("Counter", "sitar"),
    ("Pad",     "warm_pad"),
    ("Bass",    "fretless_bass"),
    ("Arp",     "kalimba"),
    ("Drums",   "drum_kit"),
]

# per-section lead (density, register) — the variation arc
SECTION_PROFILE = [
    (0.35, (60, 72)),   # Intro  sparse low
    (0.50, (62, 80)),   # Verse
    (0.70, (62, 84)),   # Chorus dense
    (0.45, (55, 72)),   # Bridge register drop
    (0.50, (62, 80)),   # Verse2
    (0.75, (64, 84)),   # Chorus2 lift
    (0.30, (60, 72)),   # Outro  sparse fade
]

PROJECT = "345-world-melisma-rework"
BASE = Path("/opt/data/projects/Styles/World") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)


# ============================================================================
# Dorian markov harmony plan (re-applies the markov process to chord space)
# ============================================================================
def build_dorian_plan(n_bars, seed):
    r = random.Random(seed)
    walk = []
    state = "i"
    for _ in range(n_bars):
        walk.append(state)
        state = r.choice(TRANS[state])
    chords = []
    for deg in walk:
        root, qual = DEG_MAP[deg]
        chords.append(Chord(root_midi=root, quality=qual, degree=deg))
    return HarmonyPlan(chords=tuple(chords)), walk


# ============================================================================
# Phase 1: raw markov lead (unquantized, single voice)
# ============================================================================
def markov_raw_section(n_bars, register, rng, density):
    """Markov-constraint wavefront: stepwise meander (<= ~2.2 semitone steps)."""
    lo, hi = register
    raw = []
    prev = 0.5
    onset = 0.0
    limit = n_bars * BAR
    steps = [240, 480, 480, 480, 720, 960]
    while onset < limit:
        step = rng.choice([-2, -1, -1, 0, 1, 1, 2])
        prev = min(0.97, max(0.03, prev + step * 0.09))
        raw.append(RawNote(pitch_index=prev, onset=onset + rng.uniform(-60, 60),
                           velocity=rng.randint(72, 100)))
        onset += rng.choice(steps) / density
    return raw


def raw_to_events(raw, register):
    lo, hi = register
    evs = []
    for r in raw:
        pitch = int(round(lo + r.pitch_index * (hi - lo)))
        onset = int(round(r.onset))
        evs.append(MusicEvent(pitch, r.velocity, onset, onset + GRID))
    return evs


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    composer.add_voice("RawLead", program=_instr_by_name("pan_flute").midi_program,
                       channel=0)
    for s, name in enumerate(SECTION_NAMES):
        composer.add_section(name, bars=BARS_PER[s])
    for s, name in enumerate(SECTION_NAMES):
        section_len = BARS_PER[s] * BAR
        evs = raw_to_events(all_raw[s], all_reg[s])
        unit = MusicUnit()
        for e in evs:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawLead", name, unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    return path


def re_lock_grid(unit, grid=120, section_len=None):
    """Final grid re-lock (CRITICAL rhythm-grid sync)."""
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


# ============================================================================
# Phase 2: rules post-processing + full world texture
# ============================================================================
def build_phase2(all_raw, all_reg, full_plan, counter_raw, counter_reg):
    programs = []
    for vname, iname in VOICES:
        if iname == "drum_kit":
            programs.append((vname, 0, 9))
        else:
            programs.append((vname, _instr_by_name(iname).midi_program,
                             VOICES.index((vname, iname))))

    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_NAMES))
    for vname, prog, ch in programs:
        composer.add_voice(vname, program=prog, channel=ch)
    for s, name in enumerate(SECTION_NAMES):
        composer.add_section(name, bars=BARS_PER[s])

    hv = voice_harmonizer(HARMONIZER)

    REG_LEAD = (60, 84)
    REG_COUNTER = (55, 79)
    REG_BASS = (36, 55)
    REG_ARP = (60, 84)

    bar_offset = 0
    for s, name in enumerate(SECTION_NAMES):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        from workflows.cell_engine import CellContext

        def make_ctx(reg, vidx, iname):
            return CellContext(
                key=KEY, pattern=PATTERN,
                chord_tones=tuple(plan_slice.chord_at(0).chord_tones()),
                register=reg, density=1.0,
                root_midi=plan_slice.chord_at(0).root_midi,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=plan_slice, voice_idx=vidx,
                instrument_name=iname,
            )

        # --- Lead: realize raw markov notes (snap + grid + vary) -----------
        lead_ctx = make_ctx((60, 84), 0, "pan_flute")
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Counter: realize second markov cloud (varied counterline) -----
        c_ctx = make_ctx((55, 79), 1, "sitar")
        cseed = (SEED * 1013 + s)
        counter_unit = realize(counter_raw[s], c_ctx, "counter", grid=GRID,
                               scale_pcs=SCALE_PCS, variation="style",
                               method_id=METHOD_ID, variation_seed=cseed)
        counter_unit = re_lock_grid(counter_unit, grid=GRID,
                                    section_len=section_len)
        composer.fill_voice_section("Counter", name, counter_unit)

        # --- Pad: harmoniser-voiced sustained triad (dorian plan) ----------
        pad_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        pad_unit = MusicUnit()
        for e in pad_events:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            e.pitch += 12   # lift warm pad into its sweet register (62-76)
            pad_unit.add_event(e)
        pad_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Pad", name, pad_unit)

        # --- Bass: root + fifth walk (chord quality fifth) -----------------
        bass_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            root = ch.root_midi
            while root > REG_BASS[1]:
                root -= 12
            fifth = tones[2] if len(tones) > 2 else root + 7
            while fifth > REG_BASS[1]:
                fifth -= 12
            base = b * BAR
            bass_evs.append(MusicEvent(root, 94, base, base + 900))
            bass_evs.append(MusicEvent(fifth, 82, base + 960, base + 960 + 700))
        bass_unit = MusicUnit()
        for e in bass_evs:
            bass_unit.add_event(e)
        bass_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Arp: kalimba 16th arpeggio (chord tones) ----------------------
        arp_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            base = b * BAR
            for i in range(16):
                note = tones[i % len(tones)]
                while note < REG_ARP[0]:
                    note += 12
                while note > REG_ARP[1]:
                    note -= 12
                st = base + i * 120
                arp_evs.append(MusicEvent(note, 64, st, st + 120))
        arp_unit = MusicUnit()
        for e in arp_evs:
            arp_unit.add_event(e)
        arp_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Arp", name, arp_unit)

        # --- Drums: world percussion (toms + shaker + cabasa, no snare) ----
        drum_evs = _drum_section(s, section_bars)
        drum_unit = MusicUnit()
        for e in drum_evs:
            drum_unit.add_event(e)
        drum_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += section_bars

    return composer, full_plan


def _drum_section(s, section_bars):
    """World groove density per section. All onsets grid-locked (120)."""
    # density tiers per section index (7 sections)
    tiers = {0: "sparse", 1: "med", 2: "dense", 3: "med", 4: "med",
             5: "dense", 6: "sparse"}
    tier = tiers[s]
    evs = []
    for bar in range(section_bars):
        t0 = bar * BAR
        # low floor tom on beats 1 & 3 (anchor)
        evs.append(MusicEvent(41, 90, t0, t0 + 140))
        evs.append(MusicEvent(41, 86, t0 + 960, t0 + 960 + 140))
        if tier == "sparse":
            continue
        # shaker 8th-note pulse
        for k in range(0, 1920, 240):
            evs.append(MusicEvent(82, 48, t0 + k, t0 + k + 80))
        # high bongo off-beats
        evs.append(MusicEvent(60, 66, t0 + 480, t0 + 600))
        evs.append(MusicEvent(60, 62, t0 + 1440, t0 + 1560))
        if tier == "dense":
            # kick on beat 1 + cabasa off-beats
            evs.append(MusicEvent(35, 98, t0, t0 + 120))
            for k in (720, 1680):
                evs.append(MusicEvent(69, 54, t0 + k, t0 + k + 90))
    return evs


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
# Audits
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
            if getattr(m, "channel", None) == 9 or m.type == "program_change":
                continue
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": t, "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        if not pitched:
            results[f"track{i+1}"] = {"audible": 0, "passes": True}
            continue
        # Lead (ch0) + Counter (ch1) are VARIED voices -> in-scale-only audit
        if ch in (0, 1):
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        else:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        results[f"track{i+1}"] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": "in-scale-only" if ch in (0, 1) else "in-chord",
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


# ============================================================================
# Main
# ============================================================================
def main():
    n_bars = sum(BARS_PER)
    full_plan, walk = build_dorian_plan(n_bars, SEED)
    print("dorian walk:", walk)

    # --- Phase 1: raw markov lead (per-section register/density) -----------
    print("\n=== Phase 1: raw draft ===")
    all_raw, all_reg = [], []
    counter_raw, counter_reg = [], []
    crng = random.Random(SEED + 777)
    for s, name in enumerate(SECTION_NAMES):
        dens, reg = SECTION_PROFILE[s]
        raw = markov_raw_section(BARS_PER[s], reg, rng, dens)
        all_raw.append(raw)
        all_reg.append(reg)
        c_raw = markov_raw_section(BARS_PER[s], (55, 79), crng, dens * 0.6)
        counter_raw.append(c_raw)
        counter_reg.append((55, 79))
        print(f"  {name}: lead {len(raw)} raw, counter {len(c_raw)} raw, "
              f"density={dens}, reg={reg}")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    # --- Phase 2 ------------------------------------------------------------
    print("\n=== Phase 2: rules post-processing ===")
    composer, full_plan = build_phase2(all_raw, all_reg, full_plan,
                                       counter_raw, counter_reg)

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

    # --- audits -------------------------------------------------------------
    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    drift = zero_drift_audit(perfect_path)
    print(f"  zero-drift: distinct track lengths = {drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        status = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {status} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master all three ------------------------------------------
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance sidecars -------------------------------------------------
    provenance_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY_LABEL, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER,
        "compose_order": COMPOSE_ORDER, "seed": SEED, "hz_seed": HZ_SEED,
        "source": "072-world-melisma",
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi),
            classification="ai-generated",
            generator=f"musicom MCWS (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=provenance_meta,
        )

    # --- summary + params + dashboard ---------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "key": KEY_LABEL, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED,
        "source": "072-world-melisma",
        "bars": n_bars, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "scale_pcs": SCALE_PCS, "root_pc": ROOT_PC,
        "dorian_walk": walk,
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm, "humanize": hz,
        "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 345, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY_LABEL,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "voices": VOICES, "source": "072-world-melisma",
    }, indent=2))

    # grid visualization (ASCII rhythm dna)
    viz = ["# Grid visualization — 345 world melisma rework",
           "D dorian, 100 BPM, Markov-Constraint Wavefront, 7 sections x 4 bars.",
           ""]
    step_names = ["/","1","2","3","4","5","6","7","8","9","10","11","12","13","14","15"]
    for s, name in enumerate(SECTION_NAMES):
        dens, reg = SECTION_PROFILE[s]
        on = max(1, int(16 * dens))
        row = "".join("█" if i < on else "░" for i in range(16))
        viz.append(f"{name:8s} dens={dens:.2f} reg={reg[0]}-{reg[1]}  16th: {row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_readme(n_bars, walk, grid_perfect, grid_humanized, drift,
                  harm, renders)

    print("\n=== DONE ===")
    return summary


def _write_readme(n_bars, walk, grid_perfect, grid_humanized, drift, harm, renders):
    lines = [
        f"# {PROJECT}",
        "",
        "Rework of `072-world-melisma` (World / Markov-Harmony M-022).",
        "",
        "**Identity preserved**: D dorian, 100 BPM, pan-flute melismatic lead,",
        "markov harmony walk over i/ii/III/IV/v.",
        "",
        "**Extended**: 5 -> 7 sections (20 -> 28 bars), 5 -> 6 voices (added",
        "sitar counterline + kalimba arp), per-section register/density arc,",
        "method/style variation via the realization spine.",
        "",
        f"- Bars: {n_bars}",
        f"- Sections: {len(SECTION_NAMES)} x {BARS_PER[0]}",
        f"- Voices: {[v[0] for v in VOICES]}",
        f"- Harmonizer: {HARMONIZER} ({COMPOSE_ORDER})",
        f"- Chord walk: {walk}",
        "",
        "## Files",
        "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
        "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
        "- Analysis/: `summary.json`, `grid_visualization.txt`",
        "",
        "## Verification",
        f"- off-grid (perfect): {grid_perfect['off_16']}",
        f"- off-grid (humanized): {grid_humanized['off_16']}",
        f"- zero-drift distinct track lengths: {drift['distinct_lengths']}",
        f"- harmony audit: {harm}",
        f"- renders: { {k: {kk: vv for kk, vv in v.items() if kk in ('lufs','dbtp','silence_ratio','duration')} for k, v in renders.items()} }",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
