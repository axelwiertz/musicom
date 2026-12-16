# 347-pop-5part-rework

Rework of `pop-5part-methods` (Pop / Skeleton-first M-001 family).

**Identity preserved**: C major, 120 BPM, I-V-vi-IV family, 5-voice pop
texture, markov melody.

**Extended**: 5 -> 7 sections (28 -> 32 bars), 5 -> 6 voices (added
electric-piano counterline), per-section register/density arc, method/style
variation via the realization spine.

- Bars: 32
- Sections: 7
- Voices: ['Lead', 'Counter', 'Pad', 'Bass', 'Arp', 'Drums']
- Harmonizer: functional (harmony-first)
- Progression: I-V-vi-IV (C-G-Am-F)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`

## Verification
- off-grid (perfect): 0
- off-grid (humanized): 699
- zero-drift distinct track lengths: 1
- harmony audit: {'track1': {'audible': 65, 'passes': True, 'channel': 0, 'mode': 'in-scale-only', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track2': {'audible': 42, 'passes': True, 'channel': 1, 'mode': 'in-scale-only', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track3': {'audible': 96, 'passes': True, 'channel': 2, 'mode': 'in-chord', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track4': {'audible': 64, 'passes': True, 'channel': 3, 'mode': 'in-chord', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track5': {'audible': 512, 'passes': True, 'channel': 4, 'mode': 'in-chord', 'untagged_out_of_scale': 0, 'tagged_non_resolving': 0, 'strong_violations': 0}, 'track6': {'audible': 0, 'passes': True}}
- renders: {'347-pop-5part-rework-phase1': {'lufs': -10.97, 'dbtp': -1.0, 'silence_ratio': 0.6207875068568294, 'duration': 66.140589569161}, '347-pop-5part-rework-perfect': {'lufs': -9.73, 'dbtp': -1.0, 'silence_ratio': 0.09239752445295957, 'duration': 71.96009070294785}, '347-pop-5part-rework-humanized': {'lufs': -9.71, 'dbtp': -1.0, 'silence_ratio': 0.08982783699027952, 'duration': 71.96154195011339}}
