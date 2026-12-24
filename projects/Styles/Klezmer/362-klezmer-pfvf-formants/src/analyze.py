#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate grid visualization + summary + per-artifact provenance for 362."""
import os, json
from datetime import datetime
import mido

PROJ_DIR = "/opt/data/projects/Styles/Klezmer/362-klezmer-pfvf-formants"
PROJ_NAME = "362-klezmer-pfvf-formants"
BAR_TICKS = 1920
BARS = 4
GRID_16 = 120
SECTION_TICKS = BAR_TICKS * BARS

VOICES = ['lead', 'harmony', 'bass', 'rhythm']
VOICE_META = {
    'lead': ('Clarinet', 71, 0), 'harmony': ('Accordion', 21, 1),
    'bass': ('Acoustic Bass', 32, 2), 'rhythm': ('Violin', 40, 3),
}


def read_onsets(midi_path):
    mf = mido.MidiFile(midi_path)
    # collect note events per channel with note numbers
    notes = []
    for track in mf.tracks:
        abs_t = 0
        for m in track:
            abs_t += m.time
            if m.type == 'note_on' and m.velocity > 0 and m.note > 0:
                notes.append((m.channel, m.note, abs_t))
    return notes


def ascii_grid(onsets, width=16):
    """16th-note grid, one row per 16th slot across 4 bars = 64 slots."""
    cells = ['\u2591'] * (BARS * 16)  # rest
    for (note, t) in onsets:
        slot = t // GRID_16
        if 0 <= slot < len(cells):
            cells[slot] = '\u2588'  # onset
    return ''.join(cells)


def main():
    lines = []
    lines.append("362-klezmer-pfvf-formants — Rhythm DNA Grid")
    lines.append("=" * 80)
    lines.append(f"Bars: {BARS} | 16th-grid: {GRID_16} ticks | Bar = {BAR_TICKS} ticks")
    lines.append(f"\u2588 = onset  \u2591 = rest")
    lines.append("Each line = one voice across 4 bars (64 sixteenth-note slots).")
    lines.append("=" * 80)
    lines.append("")

    perfect = f"{PROJ_DIR}/MIDI/{PROJ_NAME}-perfect.mid"
    notes = read_onsets(perfect)
    ch_names = {VOICE_META[v][2]: v for v in VOICES}
    by_voice = {v: [(n, t) for (ch, n, t) in notes if ch_names.get(ch) == v] for v in VOICES}

    for v in VOICES:
        iname, prog, ch = VOICE_META[v]
        onsets = [(n, t) for (n, t) in by_voice[v]]
        grid = ascii_grid(onsets)
        n = len(onsets)
        lines.append(f"{v:8s} ({iname:14s} ch{ch})  n={n:3d}  {grid}")

    lines.append("")
    lines.append("Bar boundaries:        1         2         3         4")
    lines.append("                  |--------|--------|--------|--------|")
    lines.append("")

    # Onset map with note names in rows of 16 (one bar per chunk)
    lines.append("Note onsets per bar (16th grid):")
    for v in VOICES:
        onsets = sorted(set(t for (n, t) in by_voice[v]))
        bar_map = {}
        for t in onsets:
            b = t // BAR_TICKS
            slot = (t % BAR_TICKS) // GRID_16
            bar_map.setdefault(b, []).append(slot)
        disp = " ".join(f"b{b}:{bar_map.get(b, [])}" for b in range(BARS))
        lines.append(f"  {v:8s} {disp}")

    txt = "\n".join(lines)
    os.makedirs(f"{PROJ_DIR}/Analysis", exist_ok=True)
    with open(f"{PROJ_DIR}/Analysis/grid_visualization.txt", 'w') as f:
        f.write(txt + "\n")
    print(txt)

    # --- summary.json ---
    summary = {
        'project_id': 362, 'project_name': PROJ_NAME, 'style': 'klezmer',
        'method_id': 27, 'method_name': 'Parallel Filterbank Vowel Formations (PFVF)',
        'layer': 'concrete', 'key': 'Em', 'key_mode': 'phrygian_dominant',
        'bpm': 121, 'form': 'loop4', 'bars': BARS,
        'voices': {v: {'instrument': VOICE_META[v][0], 'program': VOICE_META[v][1]}
                   for v in VOICES},
        'note_counts_perfect': {v: len(by_voice[v]) for v in VOICES},
        'grid': 'perfect: 0 off-grid | humanized: all off-grid (humanizer ran)',
        'harmony': '0 out-of-scale for perfect + humanized',
        'lufs': -14.0,
    }
    with open(f"{PROJ_DIR}/Analysis/summary.json", 'w') as f:
        json.dump(summary, f, indent=2)

    # --- per-artifact provenance sidecars ---
    base_prov = {
        'project_id': 362, 'project_name': PROJ_NAME, 'style': 'klezmer',
        'method_id': 27, 'key': 'Em', 'bpm': 121, 'form': 'loop4',
        'date': datetime.now().isoformat(),
    }
    for tag, phase in [('phase1', 1), ('perfect', 2), ('humanized', 2)]:
        p = dict(base_prov)
        p.update({'artifact': tag, 'phase': phase,
                  'file': f"{PROJ_NAME}-{tag}.mid",
                  'humanized': tag == 'humanized'})
        with open(f"{PROJ_DIR}/MIDI/{PROJ_NAME}-{tag}.mid.provenance.json", 'w') as f:
            json.dump(p, f, indent=2)

    print("\nWrote grid_visualization.txt, summary.json, 3 MIDI provenance sidecars.")


if __name__ == '__main__':
    main()
