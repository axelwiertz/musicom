# -*- coding: utf-8 -*-
"""Family-diverse per-section method assignment (deterministic per seed).

MULTI_METHOD_VARIATION_PLAN.md P0. Assigns one concrete (registry-adapter)
method per section such that NO two adjacent sections share the same audible
output *family* (``selector.family_of``), and no family is reused while unused
families remain. This is what ends "one method per piece" — the nightly job
uses ONE method uniformly; this picker gives it a varied map instead.

Pure stdlib + ``selector.family_of`` (dependency-light, no import cycle:
selector does NOT import musicom_workflow at module load). Deterministic per
seed so a nightly piece is reproducible from its recorded seed.
"""

from __future__ import annotations

import random
from typing import Dict, List, Optional

from workflows.selector import family_of


# The 14 distinct concrete methods (14 adapters — 010 de-aliased from Markov;
# 031 flocking is a correlated poly method). Family map (selector.METHOD_FAMILY):
# 001/002/003/023/079 == "tonal-walk"; 010 == "diffusion"; the rest are their
# own family (031/012/018/037/040/043/049/053).
_CONCRETE_METHODS: List[str] = [
    "001", "002", "003", "010", "012", "018", "023", "031", "037", "040",
    "043", "049", "053", "079",
]

# Section archetype -> preferred methods (ordered). Used to give each section a
# musically apt character; the *family-distinctness* invariant (below) is the
# hard guarantee — preference is only consulted within that constraint.
ARCHETYPE_PREFS: Dict[str, List[str]] = {
    "intro":  ["023", "037", "010"],   # sparse corridor / nature / fractal fill
    "verse":  ["002", "040", "053"],   # stepwise walk / smooth / Lévy contour
    "chorus": ["040", "031", "049"],   # lift: contour / flocking / IFS texture
    "bridge": ["018", "037", "049"],   # rhythm-deterministic / nature pulse / IFS
    "outro":  ["012", "001", "018"],   # decelerate / resolve
    "head":   ["002", "040", "079"],
    "solo":   ["040", "053", "037"],   # smooth / Lévy / spiking solo
    "loop":   ["002", "040", "018"],
}


def pick_section_methods(section_names: List[str], style: str = "pop",
                         seed: Optional[int] = 0,
                         methods: Optional[List[str]] = None) -> Dict[str, str]:
    """Map N section names -> N concrete method IDs, family-diverse.

    Greedy, deterministic-per-seed:
      1. prefer the section archetype's methods (``ARCHETYPE_PREFS``) whose
         family is not yet used AND is in the pool;
      2. else any pool method with an unused family;
      3. else (families exhausted) prefer archetype methods whose family
         differs from the previous section's family.

    Guarantee: adjacent sections never share a family; families are NOT reused
    while unused families remain (so a 5-section piece gets 5 distinct audible
    families out of the 6 available).

    ``style`` is reserved for future style->paradigm weighting; the current
    picker is section-archetype driven only.
    """
    rng = random.Random((seed if seed is not None else 0) * 1009
                        + len(section_names))
    pool = list(methods) if methods else list(_CONCRETE_METHODS)

    out: Dict[str, str] = {}
    used: set = set()
    prev_fam: Optional[str] = None

    for sname in section_names:
        prefs = ARCHETYPE_PREFS.get(sname.lower(), [])
        # 1. archetype preference, family unused, in pool
        cand = [m for m in prefs if m in pool and family_of(m) not in used]
        # 2. any pool method with an unused family
        if not cand:
            cand = [m for m in pool if family_of(m) not in used]
        # 3. families exhausted — any pool method distinct from the neighbour
        if not cand:
            cand = [m for m in pool if family_of(m) != prev_fam] or pool
        pick = rng.choice(cand)
        out[sname] = pick
        used.add(family_of(pick))
        prev_fam = family_of(pick)

    return out
