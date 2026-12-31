# -*- coding: utf-8 -*-
from rules.progression import Scale7ChordDegree
from workflows.harmony_plan import Chord, HarmonyPlan
from structures import MidiPercussion

SCALE_INTERVALS = [0, 2, 4, 5, 7, 9, 11]
print("=== get_diatonic_note (G3=55) ===")
for d in range(7):
    print(d, "->", Scale7ChordDegree.get_diatonic_note(55, SCALE_INTERVALS, d))

print("=== chord_at ===")
chords = tuple(Chord(root_midi=Scale7ChordDegree.get_diatonic_note(55, SCALE_INTERVALS, d),
                     quality="maj", degree=str(d)) for d in range(7))
plan = HarmonyPlan(chords=chords)
s = plan.slice(0, 3)
for i in range(3):
    print(i, s.chord_at(i).degree, s.chord_at(i).root_midi,
          sorted(s.chord_at(i).chord_tones()))

print("=== MidiPercussion ===")
print({k: v for k, v in vars(MidiPercussion).items() if not k.startswith('_')
       and k in ('BASS_DRUM', 'ACOUSTIC_SNARE', 'CLOSED_HI_HAT', 'OPEN_HI_HAT',
                 'LOW_TOM', 'HIGH_TOM', 'RIDE_CYMBAL_1', 'CRASH_CYMBAL_1')})
