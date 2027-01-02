# -*- coding: utf-8 -*-
"""Generator registry — maps methods_db.md method IDs to working code.

This is the bridge between the knowledge DB (methods_db.md) and the
implementation (generators/). It exists so:
  1. A composer agent can resolve a method ID ("002") to a callable.
  2. The methods DB table can be auto-generated from reality (no drift).

Each entry: method ID -> (module_path, class_or_callable, short_desc)

The tables in docs/methods.md should be generated from this registry via
`registry_table()` — never hand-maintained.
"""

import importlib

# method ID -> (module path, class/function name, one-line description)
# Entries marked NOT-IMPLEMENTED have spec in methods_db.md but no shared
# code yet — resolve to a clear error rather than a misleading fake.
GENERATOR_REGISTRY = {
    "001": ("generators.base", "FunctionGenerator", "Skeleton-First Refinement (form-first drafting)"),
    "002": ("generators.chain", "MarkovChainGenerator", "Markov Probabilistic Transitions"),
    "003": ("generators.genetic", "GeneticGenerator", "Genetic Genome Selection"),
    "010": ("generators.nature_sim", "midpoint_displacement", "Hierarchical Diffusion (midpoint-displacement fractal contour)"),
    "012": ("generators.rhythm", "euclidian", "Euclidean Groove Locking (Bjorklund)"),
    "018": ("generators.schillinger", "SchillingerGenerator", "Schillinger System of Musical Design"),
    "023": ("generators.tendency_masking", "TendencyMaskingGenerator", "Tendency Masking Stochastic Bounds"),
    "026": (None, None, "DPSM — spec only, NO shared code yet (was one-off project script)"),
    "031": ("generators.nature_sim", "flock", "Boids Flocking (Reynolds swarm — correlated multi-voice) — nature-led"),
    "037": ("generators.nature_sim", "fitzhugh_nagumo_spikes", "FitzHugh-Nagumo Neural Spiking (ISI -> pitch) — nature-led"),
    "040": ("generators.pitchpattern", None, "Perlin Noise Composition (see pitchpattern.py)"),
    "043": ("generators.nature_sim", "lorenz", "Strange Attractor Trajectory (Lorenz/Rossler chaotic) — nature-led"),
    "049": ("generators.nature_sim", "ifs_points", "IFS Fractal Generation (chaos-game point cloud) — nature-led"),
    "053": ("generators.nature_sim", "levy_flight", "Lévy Flight (heavy-tailed jumps) — nature-led"),
    "048": (None, None, "RBMPD — spec only, NO shared code yet (was one-off project script)"),
    "079": ("generators.tintinnabuli", None, "Tintinnabuli Composition (TINC) — Arvo Pärt M/T-voice"),
    "HC-012": ("generators.chord_degrees", None, "Flamenco Compas & Falseta (human method)"),
    # --- Abstract layer (rules/subset_network.py — LAYER_ARCHITECTURE.md) ---
    "ABS-001": ("rules.subset_network", None, "Tension Curve Planner (abstract: per-section tension targets)"),
    "ABS-002": ("rules.subset_network", None, "Subset Walker (abstract: pattern-network walk -> progression)"),
    "ABS-003": ("rules.subset_network", None, "Z-Variation (abstract: same-ICV re-harmonization)"),
    "ABS-004": ("rules.subset_network", None, "Parsimonious Voice Leading (abstract: P/L/R smooth moves)"),
    "ABS-005": ("rules.subset_network", None, "Complement Contrast (abstract: matched-tension contrast)"),
    "ABS-095": ("rules.subset_network", None, "Contour Theory Composition (abstract: contour prototypes CAS/CSeg -> ContourNetwork)"),
    # --- Human methods (HC-*, human_methods_db.md) — spec-only until shared code ---
    "HC-018": (None, None, "Clave-Guided Montuno (Cuban son; spec in human_methods_db.md)"),
    "HC-019": (None, None, "Bulgarian Aksak Horo (spec in human_methods_db.md)"),
    "HC-020": (None, None, "Tension-and-Release Drop Arrangement (spec in human_methods_db.md)"),
    "HC-021": (None, None, "Species Counterpoint (spec in human_methods_db.md)"),
    "HC-022": (None, None, "Twelve-Bar Blues AAB Form (spec in human_methods_db.md)"),
    "HC-023": (None, None, "Spectral Listening & Harmonic-Series Orchestration (spec in human_methods_db.md)"),
    "HC-024": (None, None, "Graphic Score & Indeterminate Notation (spec in human_methods_db.md)"),
    "HC-025": (None, None, "Kora Griot Ostinato-Song (spec in human_methods_db.md)"),
    "HC-026": (None, None, "Scottish Pibroch Theme-and-Variation (spec in human_methods_db.md)"),
    "HC-027": (None, None, "Tuvan Overtone Throat Singing (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-09-13 (reports HC-028..HC-034) ---
    "HC-028": (None, None, "Jazz Chord-Scale Improvisation & Comping (spec in human_methods_db.md)"),
    "HC-029": (None, None, "Shakuhachi Honkyoku Breath-Phrase & Ma (spec in human_methods_db.md)"),
    "HC-030": (None, None, "Argentine Tango Marcato Counterpoint (spec in human_methods_db.md)"),
    "HC-031": (None, None, "Persian Radif Dastgah-Gusheh Ordering (spec in human_methods_db.md)"),
    "HC-032": (None, None, "Guqin Jianzipu Tablature & Dapu Reconstruction (spec in human_methods_db.md)"),
    "HC-033": (None, None, "Inuit Katajjaq Throat-Singing Duet (spec in human_methods_db.md)"),
    "HC-034": (None, None, "Choro Rondo & Baixaria Counterpoint (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-09-20 (reports HC-035..HC-040) ---
    "HC-035": (None, None, "Shona Mbira Kushaura/Kutsinhira Interlocking (spec in human_methods_db.md)"),
    "HC-036": (None, None, "Norwegian Hardanger Fiddle Slått Craft (spec in human_methods_db.md)"),
    "HC-037": (None, None, "Klezmer Ornament-Led Ensemble Craft (spec in human_methods_db.md)"),
    "HC-038": (None, None, "Sonata Form Process (spec in human_methods_db.md)"),
    "HC-039": (None, None, "Irish Traditional Dance Tune Setting & Ornamentation Craft (spec in human_methods_db.md)"),
    "HC-040": (None, None, "Andalusi Nūbah Suite Architecture & Mīzān Metric Acceleration (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-09-27 (reports HC-041..HC-047) ---
    "HC-041": (None, None, "Gagaku Kangen Orchestral Stratification & Jo-Ha-Kyū Acceleration (spec in human_methods_db.md)"),
    "HC-042": (None, None, "Andean Sikuri Hocket & Communal Tropa Craft (Ira-Arka Interlocking) (spec in human_methods_db.md)"),
    "HC-043": (None, None, "Cante Alentejano Choral Stratification & Parallel-Third Descant (spec in human_methods_db.md)"),
    "HC-044": (None, None, "Zulu Isicathamiya/Mbube A Cappella Choral Craft (spec in human_methods_db.md)"),
    "HC-045": (None, None, "Ethiopian Qañat Kiñit Modal System — Azmari Wax-and-Gold (spec in human_methods_db.md)"),
    "HC-046": (None, None, "Javanese Gamelan Gending Composition — Colotomic & Pathet (spec in human_methods_db.md)"),
    "HC-047": (None, None, "Barbershop Quartet Voicing & Overtone Ring Craft (spec in human_methods_db.md)"),
    # --- Abstract layer weekly promotion 2026-10-04 (reports 099, 104) ---
    "ABS-099": ("rules.subset_network", None, "Self-Similarity Matrix Composition (SSMC) — abstract form design (rules.subset_network)"),
    "ABS-104": ("rules.subset_network", None, "Parsimonious Subset Sequence Composition (PSSC) — abstract subset sequences (rules.subset_network)"),
    # --- Human methods weekly promotion 2026-10-04 (reports HC-048..HC-054) ---
    "HC-048": (None, None, "Cuban Rumba — Guaguancó/Yambú/Columbia Drum-Dance-Song Integration (spec in human_methods_db.md)"),
    "HC-049": (None, None, "Kecak (Ramayana Monkey Chant) — Balinese Vocal Interlocking & Dramatic Architecture (spec in human_methods_db.md)"),
    "HC-050": (None, None, "Yoruba Dùndún Talking-Drum Ensemble — Àyàn Speech-Surrogate & Praise Poetry Craft (spec in human_methods_db.md)"),
    "HC-051": (None, None, "Ragtime Stride Piano — Multi-Strain March Form & Oompah Craft (spec in human_methods_db.md)"),
    "HC-052": (None, None, "Reggae Riddim Construction — Bass-Led One-Drop/Rockers/Rub-a-Dub (spec in human_methods_db.md)"),
    "HC-053": (None, None, "Bossa Nova Guitar Beat & Vocal Fraseado (Batida + Tempo Rubato) (spec in human_methods_db.md)"),
    "HC-054": (None, None, "Bluegrass Ensemble Arrangement — Scruggs Banjo Roll & High Lonesome Harmony (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-10-11 (reports HC-055..HC-061) ---
    "HC-055": (None, None, "Fugue Composition — Baroque Fugal Craft (Subject/Answer/Exposition/Episodes/Stretto) (spec in human_methods_db.md)"),
    "HC-056": (None, None, "Qawwali Composition — Sufi Devotional Song-Craft (Sama/Qaul/Takrar/Wajd) (spec in human_methods_db.md)"),
    "HC-057": (None, None, "Fado — Portuguese Urban Song (Fado Castiço & Canção) (spec in human_methods_db.md)"),
    "HC-058": (None, None, "Samba Batucada Bateria Arrangement — Carnival Percussion Suite (spec in human_methods_db.md)"),
    "HC-059": (None, None, "Hawaiian Slack-Key Guitar (Kī Hōʻalu) Open-Tuning Fingerstyle (spec in human_methods_db.md)"),
    "HC-060": (None, None, "Verbunkos Composition — Lassú–Friss Recruiting-Dance Architecture (spec in human_methods_db.md)"),
    "HC-061": (None, None, "Corsican Paghjella Polyphony — Three-Voice Staggered-Entry Craft (spec in human_methods_db.md)"),
    # --- Abstract layer weekly promotion 2026-10-18 (report 113) ---
    "ABS-113": ("rules.subset_network", None, "Pitch-Class Fourier Spectrum Composition (PCFSC) — abstract Fourier quality-magnitude + phase design (rules.subset_network)"),
    # --- Human methods weekly promotion 2026-10-18 (reports HC-062..HC-068) ---
    "HC-062": (None, None, "Twelve-Tone Serial Composition — Dodecaphonic Row-Based Architecture (spec in human_methods_db.md)"),
    "HC-063": (None, None, "Improvisation-to-Notation Composition Workflow — Capture the Gesture, Fix on Paper (spec in human_methods_db.md)"),
    "HC-064": (None, None, "Funk Groove Construction — The One / Chicken Scratch / Horn-Stab Interlock (spec in human_methods_db.md)"),
    "HC-065": (None, None, "Thai Piphat Thang Elaboration — One Melody, Many Paths (spec in human_methods_db.md)"),
    "HC-066": (None, None, "Ground-Bass Variation Set — Chaconne & Passacaglia Continuous-Variation Craft (spec in human_methods_db.md)"),
    "HC-067": (None, None, "Call-and-Response (Antiphonal) Composition — Leader/Chorus Exchange Craft (spec in human_methods_db.md)"),
    "HC-068": (None, None, "Musical-Rhetorical Figures Composition (Figurenlehre / Musica Poetica) (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-10-25 (reports HC-069..HC-074) ---
    "HC-069": (None, None, "Afrobeat Layer-Vamp Architecture & Interlocking Groove Craft (spec in human_methods_db.md)"),
    "HC-070": (None, None, "Carnatic Kriti Composition — Sangati-Built Sahitya Architecture (spec in human_methods_db.md)"),
    "HC-071": (None, None, "Chorale Harmonization (Four-Part Chorale Setting) — SATB Cantus-Firmus Realization (spec in human_methods_db.md)"),
    "HC-072": (None, None, "Tabla Solo Composition — Gharana Theme-and-Variation Architecture (spec in human_methods_db.md)"),
    "HC-073": (None, None, "Lithuanian Sutartinės Polyphonic Craft — Secondal-Cluster Interlock (spec in human_methods_db.md)"),
    "HC-074": (None, None, "Isorhythmic Motet Composition — Talea & Color Cyclic Architecture (spec in human_methods_db.md)"),
    # --- Abstract layer weekly promotion 2026-11-01 (report 127) ---
    "ABS-127": ("rules.subset_network", None, "Sprague-Grundy Nimber Composition (SGNC) — abstract nimber tension curves + P-position cadence schedule (rules.subset_network)"),
    # --- Human methods weekly promotion 2026-11-01 (reports HC-075..HC-080) ---
    "HC-075": (None, None, "Bel Canto Aria Construction — La Solita Forma (spec in human_methods_db.md)"),
    "HC-076": (None, None, "Pansori Madang Composition — Sori/Aniri/Ballim over Jangdan Cycles (spec in human_methods_db.md)"),
    "HC-077": (None, None, "Kulintang/Palabunibunyan — Rhythmic-Mode Binding & Ornamental Improvisation (spec in human_methods_db.md)"),
    "HC-078": (None, None, "Tin Pan Alley 32-Bar AABA Song Form (spec in human_methods_db.md)"),
    "HC-079": (None, None, "Musique Concrète Tape-Music Composition — Studio Montage of Sound Objects (spec in human_methods_db.md)"),
    "HC-080": (None, None, "Notre-Dame Organum & Rhythmic-Mode Composition (spec in human_methods_db.md)"),
    # --- Abstract layer weekly promotion 2026-11-15 (reports 131, 133, 134, 139) ---
    "ABS-131": ("rules.subset_network", None, "Tonality Diamond Ratio-Pool Composition (TDRPC) — abstract just-intonation pitch-pool design (rules.subset_network)"),
    "ABS-133": ("rules.subset_network", None, "Z-Relation Network Composition (ZRNC) — abstract z-twin set-class network (rules.subset_network)"),
    "ABS-134": ("rules.subset_network", None, "Cellular Sheaf Cohomology Composition (CSCC) — abstract section-graph harmonic plan (rules.subset_network)"),
    "ABS-139": ("rules.subset_network", None, "Latin Square & Orthogonal-Array Composition (LSAC) — abstract factorial matrix design (rules.subset_network)"),
    # --- Human methods weekly promotion 2026-11-15 (reports HC-081..HC-092) ---
    "HC-081": (None, None, "Gnawa Lila/Derdeba Ritual Composition — Treq Seven-Suite Architecture (spec in human_methods_db.md)"),
    "HC-082": (None, None, "Jingju (Beijing Opera) Aria Composition — Xipi/Erhuang Modes & Banshi Chains (spec in human_methods_db.md)"),
    "HC-083": (None, None, "Mariachi Son Jalisciense Composition — Sesquialtera Armonía & Parallel-Thirds (spec in human_methods_db.md)"),
    "HC-084": (None, None, "Rebetiko (Greek Urban Song) Composition — Dromos, Taximi & Dance-Rhythm (spec in human_methods_db.md)"),
    "HC-085": (None, None, "Danmono (Koto Sectional Variation) Composition — Fixed-Length Dan Architecture (spec in human_methods_db.md)"),
    "HC-086": (None, None, "Steelband Panorama Arrangement — Theme-and-Variation Competition Craft (spec in human_methods_db.md)"),
    "HC-087": (None, None, "Znamenny Chant Popevka (Kokiza) Formula Assembly (spec in human_methods_db.md)"),
    "HC-088": (None, None, "Bebop Contrafact Head Composition — New Melody Over Borrowed Changes (spec in human_methods_db.md)"),
    "HC-089": (None, None, "Canon Composition — Strict Imitation & Canonic Counterpoint (spec in human_methods_db.md)"),
    "HC-090": (None, None, "Kalevala-Meter Rune Song Composition — Oral-Formulaic Parallelistic Craft (spec in human_methods_db.md)"),
    "HC-091": (None, None, "Mongolian Urtiin Duu (Long Song) Composition — Shilber Skeleton & Khooslol Ornament (spec in human_methods_db.md)"),
    "HC-092": (None, None, "Gospel Music Vamp & Modulation-Ladder Arrangement (spec in human_methods_db.md)"),
    # --- Abstract layer weekly promotion 2026-12-06 (reports 143, 145, 146, 151) ---
    "ABS-143": ("rules.subset_network", None, "Fokker Periodicity Block Composition (FPBC) — abstract pitch-pool/lattice-quotient design (rules.subset_network)"),
    "ABS-145": ("rules.subset_network", None, "Dyck Path Ballot Composition (DPBC) — abstract tension-curve/contour design (rules.subset_network)"),
    "ABS-146": ("rules.subset_network", None, "Hindemith Harmonic Fluctuation Composition (HHFC) — abstract harmonic-tension plan (rules.subset_network)"),
    "ABS-151": ("rules.subset_network", None, "Matroid Basis-Exchange Composition (MBEC) — abstract subset/chord-basis design (rules.subset_network)"),
    # --- Human methods weekly promotion 2026-12-06 (reports HC-093..HC-107) ---
    "HC-093": (None, None, "Gregorian Plainchant Composition — Psalmody & Centonization (spec in human_methods_db.md)"),
    "HC-094": (None, None, "Plains Powwow Songcraft — Push-Up Form & Seconding (spec in human_methods_db.md)"),
    "HC-095": (None, None, "Sami Joik (Luohti) — Motif-as-Identity Craft (spec in human_methods_db.md)"),
    "HC-096": (None, None, "Noh Theatre Composition (Yokyoku) — Shodan Modular Craft & Jo-ha-kyu Architecture (spec in human_methods_db.md)"),
    "HC-097": (None, None, "Nashville Number System (NNS) Charting & Arrangement Craft (spec in human_methods_db.md)"),
    "HC-098": (None, None, "Renaissance Imitative Motet — Point-of-Imitation Craft (spec in human_methods_db.md)"),
    "HC-099": (None, None, "Cumbia (Colombian) Composition & Arrangement Craft (spec in human_methods_db.md)"),
    "HC-100": (None, None, "Transcription-Based Learning — Aural Transcription as Composition Pedagogy (spec in human_methods_db.md)"),
    "HC-101": (None, None, "Kazakh Dombra Kuy Composition — Programmatic Narrative Instrumental Craft (spec in human_methods_db.md)"),
    "HC-102": (None, None, "Vietnamese Nha nhac Court Music Composition — Stratification & Suite Linkage (spec in human_methods_db.md)"),
    "HC-103": (None, None, "Cuban Son Composition & Montuno Craft — Clave-Interlock Ensemble Architecture (spec in human_methods_db.md)"),
    "HC-104": (None, None, "Puerto Rican Bomba Composition & Arrangement Craft — Rhythmic Layering (spec in human_methods_db.md)"),
    "HC-105": (None, None, "Baroque Dance Suite Composition — Allemande-Courante-Sarabande-Gigue (spec in human_methods_db.md)"),
    "HC-106": (None, None, "Ottoman/Turkish Makam Composition — Fasil Suite Form & Seyir-Guided Craft (spec in human_methods_db.md)"),
    "HC-107": (None, None, "Sardinian Cantu a Tenore — Overtone Polyphonic Pastoral Song Craft (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-12-13 (reports HC-108..HC-114) ---
    "HC-108": (None, None, "Dominican Merengue Típico (Cibaeño) — Güira–Tambora–Accordion Trio & Paseo–Jaleo Form (spec in human_methods_db.md)"),
    "HC-109": (None, None, "Congolese Rumba / Soukous — Sebene-Led Two-Part & Guitar Interlock (spec in human_methods_db.md)"),
    "HC-110": (None, None, "Salsa Dura Arranging — Montuno–Mambo–Moña Sectional Architecture (spec in human_methods_db.md)"),
    "HC-111": (None, None, "African-American Gospel Choir Arranging — Climactic Modulation Stack (spec in human_methods_db.md)"),
    "HC-112": (None, None, "Ewe (Ghana) Drum Ensemble — Vu Architecture & Time-Line Interlock (spec in human_methods_db.md)"),
    "HC-113": (None, None, "Hip-Hop Sample-Based Beat (MPC/Drum-Machine) — Record Digging & Boom-Bap (spec in human_methods_db.md)"),
    "HC-114": (None, None, "Electric Guitar Riff (Hard Rock / Metal) — Palm-Mute Chug & Power-Chord Grid (spec in human_methods_db.md)"),
    # --- Abstract layer weekly promotion 2026-12-20 (report 168) ---
    "ABS-168": ("rules.subset_network", None, "Morse Theory Composition (MTC) — abstract critical-point / gradient-flow form design (rules.subset_network)"),
    # --- Human methods weekly promotion 2026-12-20 (reports HC-115..HC-121) ---
    "HC-115": (None, None, "New Orleans Brass Band / Second Line Parade — Head-Arrangement Street-Beat Craft (spec in human_methods_db.md)"),
    "HC-116": (None, None, "Samba Batucada Composition & Bateria Arrangement — Surdo Grid × Caixa Carpet (spec in human_methods_db.md)"),
    "HC-117": (None, None, "Maracatu Nação (Baque Virado) — Alfaia Triad & Viração Interlock (spec in human_methods_db.md)"),
    "HC-118": (None, None, "Harmolodics — Ornette Coleman Collective Composition (Equal-Value Doctrine) (spec in human_methods_db.md)"),
    "HC-119": (None, None, "Cajun / Zydeco — Diatonic-Accordion Dance-Tune & Frottoir Craft (spec in human_methods_db.md)"),
    "HC-120": (None, None, "Samul Nori (Korean Percussion Quartet) — Changdan Cycle Sequence (spec in human_methods_db.md)"),
    "HC-121": (None, None, "Punjabi Bhangra — Dhol Chaal & Boliyan Call-and-Response Craft (spec in human_methods_db.md)"),
    # --- Human methods weekly promotion 2026-12-27 (reports HC-122..HC-128) ---
    "HC-122": (None, None, "Opera Buffa Ensemble Finale — Rossini Crescendo Chain Form & Voice-Layering (spec in human_methods_db.md)"),
    "HC-123": (None, None, "Tintinnabuli — Arvo Pärt M-Voice/T-Voice Two-Part Counterpoint (spec in human_methods_db.md)"),
    "HC-124": (None, None, "Kumi-Daiko — Japanese Ensemble Taiko Layered Rhythm Architecture (spec in human_methods_db.md)"),
    "HC-125": (None, None, "Flamenco Cante y Toque — Palo/Compás Guitar-Voice Architecture (spec in human_methods_db.md)"),
    "HC-126": (None, None, "Himene Tarava — Polynesian Choral Stratification & Spontaneous Ornament (spec in human_methods_db.md)"),
    "HC-127": (None, None, "Conduction / Comprovisation — Butch Morris Gesture-Vocabulary Real-Time Form (spec in human_methods_db.md)"),
    "HC-128": (None, None, "Alpine Naturjodel — Register-Break Multi-Voice Vocal Yodel (spec in human_methods_db.md)"),
}


def _resolve(entry):
    mod_path, class_name, _ = entry
    if mod_path is None:
        raise NotImplementedError(
            "This method has spec in methods_db.md but no shared code yet. "
            "Promote the one-off project implementation to generators/ first.")
    mod = importlib.import_module(mod_path)
    if class_name:
        return getattr(mod, class_name)
    return mod


def get_generator(method_id):
    """Resolve a method ID to its implementation (class or module)."""
    if method_id not in GENERATOR_REGISTRY:
        raise KeyError(
            f"Method {method_id!r} not in registry. "
            f"Available: {sorted(GENERATOR_REGISTRY)}")
    return _resolve(GENERATOR_REGISTRY[method_id])


def registry_table():
    """Markdown table of method ID -> implementation (for docs/)."""
    rows = ["| Method ID | Implementation | Description |", "|---|---|---|"]
    for mid in sorted(GENERATOR_REGISTRY):
        mod_path, class_name, desc = GENERATOR_REGISTRY[mid]
        if mod_path is None:
            impl = "⚠️ NO CODE (spec only)"
        else:
            impl = f"`{mod_path}`"
            if class_name:
                impl += f".{class_name}"
        rows.append(f"| {mid} | {impl} | {desc} |")
    return "\n".join(rows)


if __name__ == "__main__":
    print(registry_table())
