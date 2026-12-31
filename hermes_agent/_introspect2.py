# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")
from instrument_registry import by_name

from workflows.harmony_plan import Chord

for q in ("maj", "min", "dim", "maj7", "min7", "dom7"):
    try:
        c = Chord(root_midi=60, quality=q, degree="I")
        print(q, "-> tones", sorted(c.chord_tones()), "pcs", sorted(set(t % 12 for t in c.chord_tones())))
    except Exception as e:
        print(q, "ERR", repr(e))

print("=== instruments ===")
for n in ("Marimba", "Kalimba", "Double Bass", "Xylophone", "Drum Kit",
          "Bass", "Flute", "Piano", "Violin"):
    try:
        i = by_name(n)
        print(n, "-> prog", i.midi_program, "name", getattr(i, "name", "?"),
              "hdna", getattr(i, "humanize_dna", None))
    except Exception as e:
        print(n, "ERR", repr(e))

# check registry contents
import instrument_registry as ir
print("=== registry keys ===")
print([k for k in dir(ir) if not k.startswith('_')][:60])
