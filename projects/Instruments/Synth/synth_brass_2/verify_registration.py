"""Final verification of Synth Brass 2 registration."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")
from instrument_registry import ALL_INSTRUMENTS, SYNTH_BRASS_2, by_name, by_program, registry_table

# Print registry table row for Synth Brass 2
rows = registry_table().split('\n')
for r in rows:
    if 'Brass 2' in r or r.startswith('| Family') or r.startswith('|---'):
        print(r)

print()
print(f'Total instruments: {len(ALL_INSTRUMENTS)}')
print(f'SYNTH_BRASS_2: prog={SYNTH_BRASS_2.midi_program} synth={SYNTH_BRASS_2.synthesis} stem={SYNTH_BRASS_2.stem_label}')
print(f'by_name("synth brass 2") -> {by_name("synth brass 2").name}')
print(f'by_program(63) -> {by_program(63).name}')
print(f'by_program(62) -> {by_program(62).name} (distinct sibling)')
assert SYNTH_BRASS_2.midi_program == 63
assert SYNTH_BRASS_2.stem_label == 'Synth_Brass_2'
assert SYNTH_BRASS_2.range_min == 36
assert SYNTH_BRASS_2.range_max == 96
print('ASSERTIONS PASSED')