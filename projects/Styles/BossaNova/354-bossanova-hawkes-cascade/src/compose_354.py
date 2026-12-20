# -*- coding: utf-8 -*-
"""354 -- Bossa Nova "Hawkes Cascade" composition (method 045).

Two-phase: phase 1 = raw self-exciting point-process draft -- a Hawkes process
(rate = baseline + decaying aftershocks from every prior onset) generates a
clustered, cascading onset stream.  Pitch is a bounded random walk (smooth
contour); onsets are fractional (off-grid = the point of phase 1).  -> phase 2
= realization spine (snap to F major + grid-lock to 16th + bossa style
variation) + chordarp harmoniser (chord + arp + bass: nylon-guitar comp /
vibraphone arp / double-bass line) + a soft bossa kit on channel 9.  Dual
version export (perfect + humanized), mastered to the bossa loudness target.

Style: bossa nova | Key: F major | 100 BPM | intro-A-A-B-A = 36 bars.
Method 045: Hawkes Process Self-Exciting Composition (Stochastic, concrete).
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
from workflows.harmony_method import (harmonizer_plan, voice_harmonizer,
                                      compose_order_for)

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
STYLE = "bossa nova"
METHOD_ID = "045"
METHOD_NAME = "Hawkes Process Self-Exciting Composition"
LAYER = "concrete"
PARADIGM = "Stochastic"
SIGNATURE = ("self-exciting point process: each onset raises the near-future "
             "rate (baseline 0.7/s + aftershock kernel a=1.6, b=4.0), so "
             "onsets cluster into cascading 'aftershock' bursts; F-major "
             "bossa realization @ 16th with syncopated off-beat accents")
KEY = "F"
PATTERN = "major"
KEY_LABEL = "F major"
BPM = 100
FORM = "intro-a-a-b-a"
SECTION_NAMES = ["Intro", "A", "A", "B", "A"]
SECTION_LABELS = ["Intro", "A1", "A2", "B", "A3"]
BARS_PER = [4, 8, 8, 8, 8]              # 4 + 8 + 8 + 8 + 8 = 36 bars
HARMONIZER = "chordarp"                 # chord + arp + bass (bossa comp texture)
COMPOSE_ORDER = compose_order_for(HARMONIZER)   # "harmony-first"
SEED = 2026121923
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                              # 16th-note grid lock
TICKS_PER_SEC = 480 * BPM / 60          # 800 ticks/sec at 100 BPM

# Hawkes process parameters (the method's DNA)
HAWKES_MU = 0.7                          # baseline events / second
HAWKES_ALPHA = 1.6                       # aftershock jump size
HAWKES_BETA = 4.0                        # aftershock decay rate (1/s)
# branching ratio = alpha / beta = 0.4 (subcritical: bursts without blowup)

# F major pitch classes: F G A Bb C D E
SCALE_PCS = [5, 7, 9, 10, 0, 2, 4]
ROOT_PC = 5
ROOT_MIDI = 53                          # F3

VOICES = [
    ("Lead", "flute"),
    ("Comp", "acoustic_guitar"),
    ("Bass", "double_bass"),
    ("Arp", "vibraphone"),
    ("Drums", "drum_kit"),
]
CHANNELS = {"Lead": 0, "Comp": 1, "Bass": 2, "Arp": 3, "Drums": 9}

# per-section register arc (statement / theme / shift / lift / return)
SECTION_PROFILE = [(72, 86), (69, 88), (71, 89), (74, 92), (68, 86)]

PROJECT = "354-bossanova-hawkes-cascade"
BASE = Path("/opt/data/projects/Styles/BossaNova") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)


def _clamp01(x):
    return max(0.0, min(1.0, x))


# ============================================================================
# Method 045: Hawkes self-exciting process -- raw phase-1 generator
# ============================================================================
def hawkes_raw(section_len, register, rng, mu, alpha, beta):
    """Ogata-thinning simulation of a univariate self-exciting point process.

    intensity l(t) = mu + sum_{ti<t} alpha * exp(-beta (t - ti)).  Each event
    raises the immediate future rate -> cascading aftershock clusters.  Emits
    RawNotes: pitch_index from a bounded random walk, velocity accented on
    close aftershocks, onset fractional (off-grid by construction).
    """
    T_seconds = section_len / TICKS_PER_SEC
    raw = []
    events = []              # accepted event times (seconds)
    t = 0.0
    dev = 0.5                # pitch-index random-walk state
    while t < T_seconds:
        # thinning upper bound: each prior event contributes at most alpha
        m_upper = mu + alpha * len(events) + 1e-9
        t += -math.log(1.0 - rng.random()) / m_upper
        if t >= T_seconds:
            break
        lam = mu + alpha * sum(math.exp(-beta * (t - ti)) for ti in events)
        if rng.random() * m_upper <= lam:
            events.append(t)
            dev = max(0.05, min(0.95, dev + rng.uniform(-0.18, 0.18)))
            gap = (t - events[-2]) if len(events) >= 2 else 1.0
            accent = 24 if gap < 0.25 else 0
            vel = int(min(108, 76 + accent + rng.randint(-6, 6)))
            raw.append(RawNote(
                pitch_index=dev, onset=float(t * TICKS_PER_SEC),
                velocity=vel))
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_LABELS))
    composer.add_voice("RawLead", program=_instr_by_name("flute").midi_program,
                       channel=0)
    for name, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(name, bars=bars)
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for r in all_raw[s]:
            pitch = int(round(lo + r.pitch_index * (hi - lo)))
            onset = int(round(r.onset))
            onset = max(1, min(onset, section_len - 2))
            evs.append(MusicEvent(pitch, r.velocity, onset,
                                  min(onset + rng.randint(150, 260),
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
# Chordarp harmoniser: chord -> Comp, melody(arp) -> Arp, bass -> Bass
# ============================================================================
def chordarp_voices(plan_slice, seed):
    from sound.generators.chord_arranger import ChordDrivenArranger
    chords = [(c.root_midi, c.quality) for c in plan_slice.chords]
    arr = ChordDrivenArranger(bpm=BPM, bars=len(chords), seed=seed)
    # swing=0 + ratchet=0 keeps every onset grid-locked (perfect audit == 0)
    raw = arr.generate(chords, macros={"swing": 0.0, "ratchet": 0.0})
    section_len = len(plan_slice.chords) * BAR
    chord_evs, arp_evs, bass_evs = [], [], []
    for e in raw:
        ev = MusicEvent(e["pitch"], e["vel"], e["start_tick"],
                        min(e["start_tick"] + e["duration_ticks"], section_len))
        if e["track"] == "chord":
            chord_evs.append(ev)
        elif e["track"] == "melody":
            arp_evs.append(ev)
        elif e["track"] == "bass":
            bass_evs.append(ev)
    return chord_evs, arp_evs, bass_evs


# ============================================================================
# Soft bossa kit (channel 9)
# ============================================================================
BOSS_KICK = 36      # bass drum (surdo)
BOSS_HAT = 42       # closed hi-hat (chick)
BOSS_RIM = 37       # side stick / cross stick
BOSS_CLAV = 75      # claves (cabaça-ish)
BOSS_MARA = 70      # maracas (shaker)


def bossa_kit(section_len, section_bars):
    """Gentle bossa percussion: kick on 1 & 3, hat on off-beat 8ths, clave."""
    evs = []
    hat_slots = [240, 720, 1200, 1680]      # the "and" of each beat
    for b in range(section_bars):
        base = b * BAR
        # surdo-ish kick on beats 1 and 3 (soft)
        evs.append(MusicEvent(BOSS_KICK, 84, base, base + 360))
        evs.append(MusicEvent(BOSS_KICK, 80, base + 960, base + 1320))
        # off-beat hi-hat chick (bossa syncopation)
        for slot in hat_slots:
            evs.append(MusicEvent(BOSS_HAT, 62, base + slot, base + slot + 120))
        # side-stick on 2 & 4 (light, not a backbeat)
        evs.append(MusicEvent(BOSS_RIM, 58, base + 480, base + 600))
        evs.append(MusicEvent(BOSS_RIM, 58, base + 1440, base + 1560))
        # claves pulse every other bar + maraca 8ths on the B section relief
        if b % 2 == 0:
            evs.append(MusicEvent(BOSS_CLAV, 66, base, base + 120))
            evs.append(MusicEvent(BOSS_CLAV, 66, base + 720, base + 840))
            evs.append(MusicEvent(BOSS_CLAV, 66, base + 1440, base + 1560))
        evs.append(MusicEvent(BOSS_MARA, 52, base + 240, base + 300))
        evs.append(MusicEvent(BOSS_MARA, 52, base + 1200, base + 1260))
    return evs


# ============================================================================
# Phase 2: realize spine + chordarp harmony + bossa band
# ============================================================================
def build_phase2(all_raw, all_reg, full_plan):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_LABELS))
    for vname, iname in VOICES:
        if vname == "Drums":
            composer.add_voice(vname, program=0, channel=9)
        else:
            composer.add_voice(vname,
                               program=_instr_by_name(iname).midi_program,
                               channel=CHANNELS[vname])
    for name, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(name, bars=bars)

    bar_offset = 0
    for s, name in enumerate(SECTION_LABELS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = SECTION_PROFILE[s]
        from workflows.cell_engine import CellContext

        tones = tuple(plan_slice.chord_at(0).chord_tones()) if plan_slice else ()
        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=1.0, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=0,
            instrument_name="flute",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        cseed = SEED * 1017 + s
        chord_evs, arp_evs, bass_evs = chordarp_voices(plan_slice, cseed)

        def to_unit(evs):
            u = MusicUnit()
            for e in evs:
                e.end_tick = min(e.end_tick, section_len)
                u.add_event(e)
            u.add_event(MusicEvent(0, 0, section_len, section_len))
            return u

        composer.fill_voice_section("Comp", name, to_unit(chord_evs))
        composer.fill_voice_section("Arp", name, to_unit(arp_evs))
        composer.fill_voice_section("Bass", name, to_unit(bass_evs))
        composer.fill_voice_section("Drums", name,
                                    to_unit(bossa_kit(section_len, section_bars)))

        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"
    return composer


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


CHANNEL_TO_VOICE = {0: "Lead", 1: "Comp", 2: "Bass", 3: "Arp"}


def harmony_audit(midi_path, chord_pcs_by_bar):
    import mido
    mid = mido.MidiFile(str(midi_path))
    results = {}
    for track in mid.tracks[1:]:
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
                notes.append({"pitch": m.note, "start_tick": t,
                              "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        if ch == 9:
            continue                      # drums are rhythm, not harmony
        vname = CHANNEL_TO_VOICE.get(ch, f"ch{ch}")
        if not pitched:
            results[vname] = {"audible": 0, "passes": True}
            continue
        if ch == 0:                       # lead: in-scale-only (varied voice)
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-scale-only"
        else:                             # comp/bass/arp: in-chord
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
    hrng = random.Random(SEED + 1)

    print("=== Phase 1: raw Hawkes self-exciting draft ===")
    all_raw, all_reg = [], []
    for s in range(len(SECTION_LABELS)):
        lo, hi = SECTION_PROFILE[s]
        section_len = BARS_PER[s] * BAR
        raw = hawkes_raw(section_len, (lo, hi), hrng,
                         HAWKES_MU, HAWKES_ALPHA, HAWKES_BETA)
        all_raw.append(raw)
        all_reg.append((lo, hi))
        print(f"  {SECTION_LABELS[s]}: {len(raw)} raw onsets "
              f"(bars={BARS_PER[s]}, mu={HAWKES_MU}, a/b={HAWKES_ALPHA:.1f}/{HAWKES_BETA:.1f})")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)

    print("\n=== Phase 2: realize + chordarp + bossa band ===")
    composer = build_phase2(all_raw, all_reg, full_plan)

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

    # --- audits -----------------------------------------------------------
    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:     off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid:   off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:       distinct={drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {st} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master --------------------------------------------------
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance --------------------------------------------------------
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "hawkes_mu": HAWKES_MU, "hawkes_alpha": HAWKES_ALPHA,
        "hawkes_beta": HAWKES_BETA,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    # --- summary + params --------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY, "bpm": BPM, "form": FORM,
        "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": n_bars,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "hawkes": {"mu": HAWKES_MU, "alpha": HAWKES_ALPHA, "beta": HAWKES_BETA},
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
        "project": PROJECT, "proj_num": 354, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "hawkes": {"mu": HAWKES_MU, "alpha": HAWKES_ALPHA, "beta": HAWKES_BETA},
        "signature": SIGNATURE,
    }, indent=2))

    # --- grid visualization --------------------------------------------------
    viz = ["# Grid visualization -- 354 Bossa Nova Hawkes Cascade",
           "F major, 100 BPM, intro-A-A-B-A (4+8+8+8+8 = 36 bars).",
           "Hawkes self-exciting point process (method 045):",
           "  baseline rate mu=0.7/s, aftershock kernel a=1.6 b=4.0,",
           "  branching ratio a/b = 0.4 (subcritical -> cascading bursts).",
           "Onset histogram per section (16th slots per bar, 64 slots = 4 bars, 128 = 8 bars):",
           ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for r in all_raw[s]:
            idx = int(r.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 3 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:6s} [{'x'.join('' for _ in range(1))}] {row}")
        viz.append(f"        {' '.join(str(x) for x in hist)}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift,
                  harm, hz, renders)
    _write_readme(n_bars, full_plan)

    print("\n=== DONE ===")
    return summary


def _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm,
                  hz, renders):
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} (354)",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} -- {len(SECTION_LABELS)} x sections = {n_bars} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        f"- **Harmoniser:** `{HARMONIZER}`, compose_order={COMPOSE_ORDER} "
        f"(source: template -- chord+arp+bass arranger)",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Why this piece differs from last night",
        "- 352 was a CONCRETE Rhyme-Density method (009) with a `chordarp` classical band; "
        "tonight is a fresh CONCRETE method (045 Hawkes self-exciting process) with a "
        "bossa-nova band (nylon comp / vibraphone arp / double bass / soft kit) -- a "
        "stochastic point-process paradigm with cascading aftershock rhythm, in 4/4 at "
        "100 BPM with a 36-bar intro-A-A-B-A form (vs 352's 24-bar ABA).",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        f"- **Hawkes process**: intensity l(t) = mu + sum(alpha * exp(-beta (t-ti))) over "
        f"all prior onsets ti. Each onset RAISES the rate of near-future onsets -> organic "
        f"afershock clustering and cascading swells.",
        f"- **Params**: baseline mu={HAWKES_MU} events/s, jump alpha={HAWKES_ALPHA}, "
        f"decay beta={HAWKES_BETA} (1/s). Branching ratio alpha/beta = 0.4 (subcritical: "
        f"bursts without blowup).",
        "- **Ogata thinning** simulates the process exactly (upper-bound proposal + "
        "accept/reject); onsets are fractional in phase 1 (off-grid by construction).",
        "- **Pitch** = bounded random walk (smooth contour); **velocity** = accented on "
        "close aftershocks (gap < 0.25 s).",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        if vname == "Drums":
            lines.append("- **Drums** -- Drum Kit (channel 9, GM percussion)")
            continue
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program})")
    lines += ["", "## Chord progression (chordarp harmoniser) -- per-bar pitch classes"]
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
    hz_lines = []
    if isinstance(hz, dict):
        for k in ("seed", "style", "profiles", "stats", "per_voice"):
            if k in hz:
                hz_lines.append(f"  - {k}: {hz[k]}")
    lines += ["- **Humanization:**"]
    lines += hz_lines or [f"  - seed={HZ_SEED}"]
    lines += ["", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
                     f"(target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `params.json`, `REPORT.md`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(n_bars, full_plan):
    lines = [
        f"# {PROJECT}",
        "",
        f"Autonomous nightly composition (Bossa Nova / method 045 Hawkes Self-Exciting)",
        "",
        f"- **Style:** bossa nova | **Key:** F major | **BPM:** {BPM}",
        f"- **Form:** intro-A-A-B-A ({n_bars} bars)",
        f"- **Method:** 045 (concrete, Stochastic) -- self-exciting point-process cascades",
        f"- **Harmoniser:** chordarp (chord + arp + bass)",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        "- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        "- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        "- `Audio/{PROJECT}-phase1.ogg` -- raw Hawkes cascade draft",
        "",
        "## Edit",
        "- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
