# -*- coding: utf-8 -*-
import inspect
import random

from workflows.selector import generative_signature
from workflows.harmony_method import (select_harmonizer, compose_order_for,
                                      voice_harmonizer, harmonizer_plan)
from workflows.method_contract import RawNote
from workflows.realize_spine import realize
from workflows.cell_engine import CellComposer, CellContext, default_resolve_role
from workflows.pitch_audit import audit_voice
from sound.synthesis.scale_quantizer import (STRONG_GRID, classify_weight,
                                             ScaleQuantizer)
from workflows.harmony_plan import Chord, HarmonyPlan

print('=== sig 082 ===')
print(generative_signature('082'))

print('=== harmonizer 082 ===')
h = select_harmonizer('082', random.Random(1))
print('harm =', h, '| order =', compose_order_for(h),
      '| voice =', type(voice_harmonizer(h)).__name__)

print('=== harmonizer_plan sig ===')
print(inspect.signature(harmonizer_plan))

print('=== RawNote ===')
print(inspect.signature(RawNote.__init__))
print(RawNote.__annotations__)

print('=== realize sig ===')
print(inspect.signature(realize))

print('=== CellContext sig ===')
print(inspect.signature(CellContext.__init__))
print('=== default_resolve_role sig ===')
print(inspect.signature(default_resolve_role))
print('=== CellComposer.fill_cell sig ===')
print(inspect.signature(CellComposer.fill_cell))

print('=== audit_voice sig ===')
print(inspect.signature(audit_voice))

print('=== STRONG_GRID ===')
print(STRONG_GRID)
print('=== classify_weight / ScaleQuantizer.tiered_quantize ===')
print(inspect.signature(classify_weight))
print(inspect.signature(ScaleQuantizer.tiered_quantize))
print('=== Chord/HarmonyPlan ===')
print(inspect.signature(Chord.__init__))
print(inspect.signature(HarmonyPlan.__init__))
print('=== HarmonyPlan.slice sig ===')
print(inspect.signature(HarmonyPlan.slice))
