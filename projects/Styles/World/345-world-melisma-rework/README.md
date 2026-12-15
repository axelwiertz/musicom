# 345-world-melisma-rework

Rework of `072-world-melisma` (World / Markov-Harmony M-022).

**Identity preserved**: D dorian, 100 BPM, pan-flute melismatic lead,
markov harmony walk over i/ii/III/IV/v.

**Extended**: 5 -> 7 sections (20 -> 28 bars), 5 -> 6 voices (added
sitar counterline + kalimba arp), per-section register/density arc,
method/style variation via the realization spine.

- Bars: 28
- Sections: 7 x 4
- Voices: ['Lead', 'Counter', 'Pad', 'Bass', 'Arp', 'Drums']
- Harmonizer: functional (harmony-first)
- Chord walk: ['i', 'v', 'i', 'v', 'IV', 'v', 'i', 'IV', 'i', 'III', 'v', 'i', 'III', 'v', 'i', 'IV', 'i', 'III', 'v', 'IV', 'i', 'v', 'IV', 'v', 'i', 'III', 'IV', 'i']

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`

## Verification
- off-grid (perfect): 0
- off-grid (humanized): 786
- zero-drift distinct track lengths: 1
- harmony audit: {'track1': {'audible': 52, 'passes': True, 'channel': 0, 'mode': 'in-scale-only', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track2': {'audible': 34, 'passes': True, 'channel': 1, 'mode': 'in-scale-only', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track3': {'audible': 84, 'passes': True, 'channel': 2, 'mode': 'in-chord', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track4': {'audible': 56, 'passes': True, 'channel': 3, 'mode': 'in-chord', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track5': {'audible': 448, 'passes': True, 'channel': 4, 'mode': 'in-chord', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track6': {'audible': 0, 'passes': True}}
- renders: {'345-world-melisma-rework-phase1': {'lufs': -17.48, 'dbtp': -1.0, 'silence_ratio': 0.5513418134633532, 'duration': 69.20272108843537}, '345-world-melisma-rework-perfect': {'lufs': -14.01, 'dbtp': -1.0, 'silence_ratio': 0.07374825103697383, 'duration': 73.12399092970522}, '345-world-melisma-rework-humanized': {'lufs': -14.01, 'dbtp': -1.0, 'silence_ratio': 0.07440380207196301, 'duration': 73.12399092970522}}
