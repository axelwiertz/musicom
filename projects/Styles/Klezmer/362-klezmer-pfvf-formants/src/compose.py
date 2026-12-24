#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
362-klezmer-pfvf-formants
Method 027: Parallel Filterbank Vowel Formations (PFVF)
Interpretation: 4 "vowel formants" = 4 pitch-cluster regions that evolve across a 4-bar loop.
Filter sweeps = melodic movement between formant regions.
Resonance = note density + velocity within formant bands.
"""
import os, json, random
from datetime import datetime

PROJ_ID = 362
PROJ_NAME = "362-klezmer-pfvf-formants"
PROJ_DIR = "/opt/data/projects/Styles/Klezmer/362-klezmer-pfvf-formants"
STYLE = "klezmer"
METHOD_ID = 27
METHOD_NAME = "Parallel Filterbank Vowel Formations (PFVF)"
LAYER = "concrete"
KEY_NAME = "Em"
KEY_MODE = "phrygian_dominant"  # Ahava Rabboh
BPM = 121
FORM = "loop4"
BARS = 4
TIME_SIG = "4/4"

SEED = 362 * 1000 + 27
rng = random.Random(SEED)

TPB = 480
BPB = 4
BAR_TICKS = TPB * BPB   # 1920
SECTION_TICKS = BAR_TICKS * BARS  # 7680
GRID_16 = 120

# E Phrygian dominant (Ahava Rabboh): E F G# A B C D  -> semitones from E
ROOT_MIDI = 52  # E3
SCALE_INTERVALS = (0, 1, 4, 5, 7, 8, 10)
SCALE_PCS = tuple((ROOT_MIDI + i) % 12 for i in SCALE_INTERVALS)

# Triads on scale degrees (degree -> semitone offsets within scale)
CHORD_TRIADS = {0: (0, 2, 4), 1: (1, 3, 5), 2: (2, 4, 6), 3: (3, 5, 0),
                4: (4, 6, 1), 5: (5, 0, 2), 6: (6, 1, 3)}
# Progression across 4 bars: i - bVI - bVII - i
CHORD_DEG_PER_BAR = [0, 5, 6, 0]

# Vowel formants -> pitch-cluster centers (scale degrees) + register + resonance
VOWELS = {
    'a': {'deg': [0, 2, 4, 6], 'oct': 4, 'res': 0.8},  # warm open: E G# B D
    'e': {'deg': [1, 3, 5, 0], 'oct': 5, 'res': 0.6},  # mid-forward: F A C E
    'i': {'deg': [2, 4, 6, 1], 'oct': 5, 'res': 0.9},  # bright tight
    'o': {'deg': [3, 5, 0, 2], 'oct': 4, 'res': 0.5},  # round hollow
}
VOWEL_SEQ = ['a', 'e', 'i', 'o']


def deg_to_midi(deg, octave):
    """Scale degree (may be >= 7) + octave -> exact MIDI pitch."""
    interval = SCALE_INTERVALS[deg % 7]
    oct_shift = deg // 7
    return ROOT_MIDI + interval + (octave + oct_shift - 3) * 12


def gen_raw():
    """Phase 1: PFVF vowel-formant generation -> raw (unquantized) float pitches."""
    raw = []  # each: {voice, bar, vowel, pitch_midi (float), onset, vel, dur}
    for bar, vowel in enumerate(VOWEL_SEQ):
        v = VOWELS[vowel]
        bs = bar * BAR_TICKS
        degs = v['deg']
        res = v['res']

        # Lead (clarinet): filter-sweep melody through formant degrees
        n_lead = int(6 + res * 4)
        for ni in range(n_lead):
            d = degs[(bar * 2 + ni) % len(degs)]
            octv = v['oct'] + (ni % 2)
            pitch = float(deg_to_midi(d, octv)) + rng.uniform(-0.5, 0.5)
            onset = bs + ni * GRID_16 * 2
            dur = int(GRID_16 * (1.5 + rng.random() * 1.5))
            vel = int(74 + res * 34 + rng.uniform(0, 12))
            raw.append(dict(voice='lead', bar=bar, vowel=vowel, pitch_midi=pitch,
                            onset=onset, dur=dur, vel=min(127, vel)))

        # Harmony (accordion): sustained formant dyads/triads
        n_harm = int(3 + res * 3)
        for ni in range(n_harm):
            d = degs[ni % 3]
            octv = v['oct'] + 1
            pitch = float(deg_to_midi(d, octv)) + rng.uniform(-0.3, 0.3)
            onset = bs + ni * GRID_16 * 3
            dur = int(GRID_16 * 2.5)
            vel = int(50 + res * 25)
            raw.append(dict(voice='harmony', bar=bar, vowel=vowel, pitch_midi=pitch,
                            onset=onset, dur=dur, vel=min(127, vel)))

        # Bass (acoustic bass): root-fifth walk on lowest formant degree
        d0 = degs[0]
        for ni in range(4):
            if ni == 0:
                d = d0
            elif ni == 1:
                d = d0 + 4   # fifth above
            elif ni == 2:
                d = d0 + 7   # octave
            else:
                d = d0 + 2   # third
            pitch = float(deg_to_midi(d, 2))   # E1/E2 register
            onset = bs + ni * (BAR_TICKS // 4)
            dur = BAR_TICKS // 4
            vel = int(82 + rng.uniform(0, 12))
            raw.append(dict(voice='bass', bar=bar, vowel=vowel, pitch_midi=pitch,
                            onset=onset, dur=dur, vel=min(127, vel)))

        # Rhythm (violin): short accents
        n_rh = int(4 + res * 3)
        for ni in range(n_rh):
            d = degs[ni % len(degs)]
            octv = v['oct'] + 2
            pitch = float(deg_to_midi(d, octv)) + rng.uniform(-0.4, 0.4)
            onset = bs + ni * GRID_16 * 2 + int(rng.random() * GRID_16)
            dur = int(GRID_16 * 0.7)
            vel = int(60 + res * 22 + rng.uniform(0, 10))
            raw.append(dict(voice='rhythm', bar=bar, vowel=vowel, pitch_midi=pitch,
                            onset=onset, dur=dur, vel=min(127, vel)))
    return raw


def snap_scale(pitch_midi):
    """Snap float pitch to nearest E phrygian-dominant scale tone."""
    # scale tones are ROOT + SCALE_INTERVALS across all octaves
    candidates = []
    for octave in range(-1, 6):
        for iv in SCALE_INTERVALS:
            candidates.append(ROOT_MIDI + iv + octave * 12)
    return min(candidates, key=lambda c: abs(c - pitch_midi))


def snap_chord(pitch_midi, bar):
    """Snap to nearest chord tone of the active bar's triad."""
    deg = CHORD_DEG_PER_BAR[bar]
    chord_ivs = CHORD_TRIADS[deg]
    candidates = []
    for octave in range(-1, 6):
        for iv_idx in chord_ivs:
            interval = SCALE_INTERVALS[iv_idx]
            candidates.append(ROOT_MIDI + interval + octave * 12)
    return min(candidates, key=lambda c: abs(c - pitch_midi))


def process_phase2(raw):
    """Phase 2: quantize to 16th grid, snap strong beats to chord, weak to scale."""
    strong_grid = (0, 960)  # beats 1 and 3 in 4/4
    out = []
    for e in raw:
        onset_grid = int(round(e['onset'] / GRID_16) * GRID_16)
        onset_grid = max(0, min(onset_grid, SECTION_TICKS - 1))
        # strong = onset on a downbeat/half-bar (0 or 960 within bar)
        pos_in_bar = onset_grid % BAR_TICKS
        is_strong = pos_in_bar in strong_grid
        if is_strong:
            snapped = snap_chord(e['pitch_midi'], e['bar'])
        else:
            snapped = snap_scale(e['pitch_midi'])
        e2 = dict(e)
        e2['pitch_midi'] = int(snapped)
        e2['onset'] = onset_grid
        out.append(e2)
    return out


def main():
    print(f"=== {PROJ_ID} {PROJ_NAME} ===")
    print(f"Style {STYLE} | Method {METHOD_ID} {METHOD_NAME} ({LAYER})")
    print(f"Key {KEY_NAME} ({KEY_MODE}) | {BPM} BPM | {FORM} | {BARS} bars")

    from structures import MusicUnit, MusicEvent
    from workflows.unitmatrix_composer import UnitMatrixComposer

    raw = gen_raw()
    print(f"Phase1 raw events: {len(raw)}")

    voices = ['lead', 'harmony', 'bass', 'rhythm']
    programs = {'lead': 71, 'harmony': 21, 'bass': 32, 'rhythm': 40}
    channels = {'lead': 0, 'harmony': 1, 'bass': 2, 'rhythm': 3}

    def build(events):
        composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
        composer.create_matrix(num_voices=len(voices), num_sections=1)
        for v in voices:
            composer.add_voice(v, program=programs[v], channel=channels[v])
        composer.add_section("A", bars=BARS)
        for v in voices:
            vevts = sorted([e for e in events if e['voice'] == v], key=lambda x: x['onset'])
            mes = []
            for e in vevts:
                end = min(e['onset'] + e['dur'], SECTION_TICKS)
                if end <= e['onset']:
                    end = e['onset'] + 1
                mes.append(MusicEvent(pitch=e['pitch_midi'], volume=e['vel'],
                                      start_tick=e['onset'], end_tick=end))
            if not mes or mes[-1].end_tick < SECTION_TICKS:
                mes.append(MusicEvent(pitch=0, volume=0, start_tick=SECTION_TICKS - 1,
                                      end_tick=SECTION_TICKS))
            composer.fill_voice_section(v, "A", MusicUnit(events=mes))
        return composer

    # Phase 1 export
    os.makedirs(f"{PROJ_DIR}/MIDI", exist_ok=True)
    p1 = build(raw)
    ok, msg = p1.validate()
    print(f"Phase1 validate: {ok} ({msg})")
    phase1_path = f"{PROJ_DIR}/MIDI/{PROJ_NAME}-phase1.mid"
    p1.to_midi(phase1_path)

    # Phase 2
    proc = process_phase2(raw)
    comp = build(proc)
    ok, msg = comp.validate()
    print(f"Phase2 validate: {ok} ({msg})")

    # Dual export
    from workflows.humanize import export_dual
    hz_seed = SEED + 1
    hz_instruments = {
        'lead': (6.0, 8.0, 4.0, 0.03),
        'harmony': (4.0, 6.0, 2.0, 0.02),
        'bass': (3.0, 5.0, 8.0, 0.02),
        'rhythm': (5.0, 7.0, 2.0, 0.03),
    }
    perfect_path = f"{PROJ_DIR}/MIDI/{PROJ_NAME}-perfect.mid"
    humanized_path = f"{PROJ_DIR}/MIDI/{PROJ_NAME}-humanized.mid"
    hz = export_dual(comp, perfect_path, humanized_path, style=STYLE,
                     seed=hz_seed, bpm=BPM, instruments=hz_instruments)
    print(f"export_dual stats: {json.dumps({k: hz.get(k) for k in list(hz)[:8]})}")

    # Grid audit
    import mido
    print("\n=== GRID AUDIT ===")
    for label, midi_path in [("perfect", perfect_path), ("humanized", humanized_path),
                             ("phase1", phase1_path)]:
        mf = mido.MidiFile(midi_path)
        for track in mf.tracks:
            tname = getattr(track, 'name', '') or 'unnamed'
            onsets, abs_t = [], 0
            for m in track:
                abs_t += m.time
                if m.type == 'note_on' and m.velocity > 0:
                    onsets.append(abs_t)
            if onsets:
                off16 = sum(1 for o in onsets if o % 120 != 0)
                print(f"  {label:10s} {tname:10s}: off-16th {off16}/{len(onsets)}")

    # Harmony audit (exclude channel 9 = drums; there are none here)
    print("\n=== HARMONY AUDIT ===")
    for label, midi_path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        mf = mido.MidiFile(midi_path)
        total, out = 0, 0
        for track in mf.tracks:
            abs_t = 0
            for m in track:
                abs_t += m.time
                if m.type == 'note_on' and m.velocity > 0 and m.note > 0:
                    if m.channel != 9:
                        total += 1
                        if m.note % 12 not in SCALE_PCS:
                            out += 1
        print(f"  {label:10s}: out-of-scale {out}/{total}")

    # Zero-drift
    print("\n=== ZERO-DRIFT ===")
    for label, midi_path in [("phase1", phase1_path), ("perfect", perfect_path),
                             ("humanized", humanized_path)]:
        mf = mido.MidiFile(midi_path)
        ends = []
        for track in mf.tracks:
            abs_t, last = 0, 0
            for m in track:
                abs_t += m.time
                if m.type == 'note_off' or (m.type == 'note_on' and m.velocity == 0):
                    last = max(last, abs_t)
            ends.append(last)
        uniq = set(ends)
        print(f"  {label:10s}: drift={len(uniq) > 1}  ends={sorted(uniq)}")

    # Provenance
    provenance = {
        'project_id': PROJ_ID, 'project_name': PROJ_NAME, 'style': STYLE,
        'method_id': METHOD_ID, 'method_name': METHOD_NAME, 'layer': LAYER,
        'generative_signature': 'PFVF: 4 vowel formants (a/e/i/o) x 4-bar loop; filter-sweep melody; resonance->note density+velocity; formant degree clusters -> pitch regions',
        'form': FORM, 'key': KEY_NAME, 'key_mode': KEY_MODE, 'bpm': BPM,
        'bars': BARS, 'time_signature': TIME_SIG,
        'harmoniser': 'method-embedded (formant-region chord regions, i-bVI-bVII-i)',
        'compose_order': 'harmony-first',
        'voices': {'lead': 'Clarinet(71)', 'harmony': 'Accordion(21)',
                   'bass': 'Acoustic Bass(32)', 'rhythm': 'Violin(40)'},
        'humanize_seed': hz_seed,
        'humanize_stats': {k: hz.get(k) for k in list(hz)},
        'date': datetime.now().isoformat(), 'seed': SEED,
    }
    with open(f"{PROJ_DIR}/provenance.json", 'w') as f:
        json.dump(provenance, f, indent=2, default=str)
    print(f"\nProvenance -> {PROJ_DIR}/provenance.json")
    print("DONE compose.")
    return perfect_path, humanized_path, phase1_path


if __name__ == '__main__':
    main()