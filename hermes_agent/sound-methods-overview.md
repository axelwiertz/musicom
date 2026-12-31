# Sound Methods Overview — Comparison & Workflow Usage

Bridge document between the SP-xxx registry (`methods-registry.md`), the
surveillance findings (`surveillance.md`), and actual engine code in
`sound/`. Answers: *what transformation/creation method exists, what is it
comparable to, and how do I use it in a workflow?*

## 1. Method Comparison Table (creation + transformation)

| Method (file) | Class(es) | Category | Comparable to | Input → Output |
|---|---|---|---|---|
| `sound/synthesis/phase_mod.py` | PhaseModSynth, FDSSynth | synthesis | FM/DX7, FDS (NES) | freq+dur → WAV |
| `sound/synthesis/modal.py` | ResonatorBank, ModalSynth | physical modeling | AAS String Studio, physical vibraphone | mode params → WAV |
| `sound/synthesis/granular.py` | AperiodicGranulator | synthesis | granular, Clouds-style | grains → WAV cloud |
| `sound/synthesis/vocal.py` | FormantVocalGuide | synthesis | vocoder, formant synth | freq+vowel → WAV |
| `sound/synthesis/additive.py` | SoundWave | synthesis | additive, Hammond drawbars | sine+overtones → WAV |
| `sound/synthesis/bowed.py` | BowedString | physical modeling | bowed string, friction waveguide | note → WAV |
| `sound/synthesis/mass_spring.py` | MassSpringSystem | physical modeling | ANUKARI 3D mass-spring | bodies+springs → WAV |
| `sound/synthesis/west_coast.py` | Wavefolder, LowpassGate | waveshaping | Buchla West Coast, wavefolder | audio → folded audio |
| `sound/synthesis/binaural.py` | BinauralSynth, HaasDelay | spatial | binaural, Haas | mono → stereo/binaural |
| `sound/synthesis/polysynth.py` | Oscillator, EnvelopeGenerator | synthesis | virtual analog polysynth | note → WAV |
| `sound/synthesis/scale_quantizer.py` | ScaleQuantizer, ProbabilityEngine | pitch | Synterra, quantizer | value → scale pitch |
| `sound/synthesis/voice_allocator.py` | VoiceAllocator | voice mgmt | ECHON-6 mod matrix | voices → rendered mix |
| `sound/synthesis/polyrhythm.py` | PolyrhythmicArp | sequencing | Memory-V arp | notes+divisions → pattern |
| `sound/effects/filter.py` | StateVariableFilter, BiquadFilter | filter | SVF, RBJ biquad | audio → filtered audio |
| `sound/effects/reverb.py` | AlgorithmicReverb | reverb | Schroeder, Freeverb | audio → wet audio |
| `sound/effects/fdn_reverb.py` | FDN | reverb | Rev-Ocean, FDN | audio → FDN reverb |
| `sound/effects/vowel_filter.py` | VowelFilterBank | filter | vowel formant filter | audio → vowel-filtered |
| `sound/effects/tape_delay.py` | TapeDelay, SamplePlayer | delay/sampler | tape echo, drum machine | audio → delay/sample |
| `sound/effects/multiband.py` | MultibandCompressor | dynamics | UVI Rumble, multiband comp | audio → compressed |
| `sound/effects/quantize_mod.py` | QuantizeModulator, ModRouter | modulation | Radical1, quantize | values → quantized CV |
| `sound/effects/mastering.py` | LUFSMeter, DynamicEQ, Limiter | mastering | Ozone, Mastering-the-Mix | mix → mastered mix |
| `sound/effects/production_chain.py` | ProductionChain | chain | Ableton rack chain | audio → staged chain |
| `sound/modular/graph.py` | Node, OscNode, GainNode | modular | SynthEdit, VCV Rack | node graph → audio |
| `sound/modular/math_mod.py` | MathModulator, StepSequencer24 | modulation | Altitude | math expr → CV |
| `sound/modular/chaos_cv.py` | ChaosCV | modulation | Sofia2 / Leibniz | chaotic map → CV |
| `sound/modular/patch_loader.py` | PatchLoader, PatchBuilder | modular | Karst patches | JSON patch → graph |
| `sound/generators/event_core.py` | EventCore + Markov/Stochastic/Euclidean/LSystem/WeightedRandom cores | generative | KARST | params → event seq |
| `sound/generators/ratchet_seq.py` | RatchetSequencer | sequencing | SuperOS-808 | step+ratchet+prob+accent → events |
| `sound/generators/complex_noise.py` | ComplexNoise | synthesis (noise) | Q210 complex noise | noise type → white/pink/metallic/grainy/gate |
| `sound/generators/dice.py` | DiceVariation | variation | Karst dice | params → varied params |
| `sound/synthesis/mono_synth.py` | MonoSynth | synthesis | AD-202 / Roland MC-202 | osc+filter+env+lfo → mono WAV |
| `sound/synthesis/dx7_voice.py` | DX7Voice, DX7Operator, parse_dx7_packed/expanded | format parser | Rithmatic, DX7 | 128/155-byte voice → params dict |
| `sound/synthesis/equation_synth.py` | EquationSynth | synthesis | MathSynth | math expr (t,f,dur) → WAV |
| `sound/effects/spectral_gate.py` | SpectralGate | rhythmic spectral FX | Spectdrum | audio+patterns → gated audio |
| `sound/effects/tilt_eq.py` | TiltEQ | EQ | Triton Tilt EQ | audio+tilt → tilted audio |
| `sound/effects/liminal_reverb.py` | LiminalReverb | reverb | Liminal Space 2 | audio → gated/shimmer reverb |
| `sound/effects/scale_locked_granular.py` | ScaleLockedGranular | granular FX | Minimal Audio Lucid | audio → scale/tempo-locked grains + harmonic delay |
| `sound/effects/overlap_comp.py` | OverlapCompressor, CompBand | dynamics | Parish Audio Parametric Compressor | audio → overlapping-band compressed audio |
| `sound/generators/micro_timing_seq.py` | MicroTimingSequencer | sequencing | Rapid Flow miniGRID | lanes+shifts+shuffle → timed MIDI events |
| `sound/generators/trig_cond_seq.py` | TrigConditionSequencer | sequencing | Volca Drum alt firmware, Elektron trig conditions | steps+conditions+accents → gated events (pass-based) |
| `sound/synthesis/drum_synth_606.py` | DrumSynth606 | synthesis (drums) | AudioKit Super 606, Roland TR-606 | voice params → kick/snare/tom/clap/hat + flams/beat |
| `sound/synthesis/spectral_wavetable.py` | SpectralWavetableExtractor | synthesis (wavetable) | 3rd Wave Make Waves Spectral | audio → STFT-scored wavetable → oscillator |
| `sound/effects/room_reverb.py` | RoomReverb | reverb | bathROOMs, small-room reverb | audio+position/surface/slap/wash/temp → room audio |
| `sound/generators/param_lock_seq.py` | ParamLockSequencer | sequencing | Asterism, X0X param-lock | base params+locks+ratchet+randomize → (frac, params) hits |
| `sound/synthesis/memorymoog_synth.py` | MemorymoogVoice | synthesis | Memorymode 2, Memorymoog | freq+dur+detune-mode+doubling → WAV |
| `sound/synthesis/supersaw_swarm.py` | SupersawSwarm, SwarmSnapshot, MorphPad | synthesis | NI SuperStarSaw, JP-8000 supersaw | freq+dur+spread+harmony → stereo saw-swarm WAV (morphable via XY pad) |
| `sound/effects/bbd_chorus.py` | BBDChorus | effects (chorus) | UVI Thorus XT, Roland Dimension D / Juno chorus | audio+voices+rate+depth → BBD chorus wet mix (clocked, companded, per-voice variation) |
| `sound/effects/shimmer_reverb.py` | ShimmerVerb | effects (reverb) | 3rd Wave Shimmer Verb, shimmer reverbs | audio+pitch_cents+rev_time+pitch_amount → fractional-shift shimmer tail |
| `sound/generators/sample_slicer.py` | SampleSlicer, Slice, auto_tempo, auto_pitch | sampling | Bitwig 6.1 Sampler | audio → onsets/slices → played slices (oneshot/loop/reverse/pingpong) + BPM/pitch estimate |
| `sound/synthesis/formant_voice.py` | FormantVoiceSynth | synthesis (voice) | klattsch, Klatt 1980 cascade formant synth | phones/text+pitch curve → formant voice WAV (40+ phones incl. kana vowels, tts front end) |
| `sound/effects/subharmonic.py` | SubHarmonicGenerator, SubBand | effects (sub/LFE) | Penteo 8 Synthesized LFE, sub-harmonic pedals | audio → pitch-tracked 3-band sub-octave LFE signal (mute-able bands, add-fifth/sub-sub) |
| `sound/utils/midi.py` | MicrotonalExporter | export | KHÔRA microtonal | notes → pitch-bend MIDI |
| `sound/tuning/just_intonation.py` | JustIntonation | tuning | KHÔRA | ratio → freq/scale |
| `sound/effects/topology_distortion.py` | FuzzBillion, TopologyStage | effects (distortion) | Teaching Machines FuzzBillion | audio + 11-switch code (10^11 circuits) + gain → distorted audio |
| `sound/effects/morph_filter.py` | FusionFilter, filter_character | effects (filter) | ZERO9 Fusion Filter | audio + cutoff/res/position(0..4) → morphed five-character filtered audio |
| `sound/effects/severance.py` | GatedReverb, DualEngineDelay, RhythmicGlitchChain, ParallelBandCompressor, spectral_declash | effects (ZERO9 suite) | ZERO9 Severed Space / Eccentric Echo / Fractured Frequency / Crushing Compressor | audio + triggers/patterns → gated-reverb, dual-engine delay, glitch chain, 4-band up/down parallel compression |
| `sound/synthesis/critter_pad.py` | PadPartialBank, Partial, Critters | synthesis (pads) | Crow Hill Brackish Pads | partial balances + seed → wobbling microtonal pad with stochastic Critters layer, cassette + splosh |
| `sound/synthesis/music_box.py` | TwinCombMusicBox, MusicBoxComb | synthesis (modal, idiophone) | Muro Box N40 (Sublime twin comb) | midi note/melody + detune cents → inharmonic tine stereo audio (14-cent twin-comb chorus) |
| `sound/generators/drum_machine.py` | BullfrogDrums, SampleChannel, CVChannel, Kit | sequencing (drum machine) | Erica Synths Bullfrog Drums | 64-step X0X grid + velocity/swing/flam → stereo kit audio + CV/midi sequence |
| `sound/synthesis/lfsr_voice.py` | LFSRVoice, LFSR | synthesis (noise voice) | Noise Engineering AT Legio | midi note + bit depth → tuned maximal-LFSR noise voice (clock=f0·(2^b−1)) |
| `sound/synthesis/tzfm.py` | TZFMVoice, SteppedOscillator | synthesis (FM) | Korg Prologue Elixir TZFM/STEPr | note + depth/direction/ringmod/bitcrush → through-zero FM audio; per-note wave stepping |
| `sound/generators/polymetric_grid.py` | PolymetricGrid, Track, PerStepGraph | sequencing (polymetric) | Rapid Flow omniGRID | 16 tracks, per-track steps/resolution + 6 per-step graphs + shuffle → timed events/MIDI |
| `sound/generators/acid_seq.py` | AcidSequencer, AcidVoice | sequencing (acid) | BS-203 MacroAcidizer | scale-locked random pattern → 303/202-style rendered sequence audio |
|| `sound/generators/cadence_variator.py` | CadenceEngine, CadenceLayer, FluxRandomizer | sequencing (variation) | Emergence Audio Envoy Cadence Engine | 4-block lanes + flux randomizer + per-layer LFOs → rhythmic event streams |
|| `sound/generators/random_note_gen.py` | RandomNoteGenerator, NoteChanceSequencer | sequencing (generative) | NI Maschine 3.7 Random Note Gen + Note Event Chance | density+range+scale → MIDI note events; per-note prob re-roll each loop → active subset |
|| `sound/generators/euclidean_fill_seq.py` | EuclideanFillSequencer | sequencing (rhythm) | NI Maschine 3.7 Euclidean Sequencer | pulses+steps+fill_density+rotation → hit pattern w/ primary+fills → MIDI |
|| `sound/modular/random8.py` | Random8, RandomChannel | modular (random CV) | Befaco/Mylar Melodies RANDOM8 | 8 channels, 15 quantize scales, 8 styles → quantized random CV streams |
| `sound/synthesis/string_scales.py` | ArplusVoice, StringVoice | synthesis (strings) | Zlosynth Arplus | chord/scale pool + arpeggiation → plucked-string (KS) scale-quantized arps |
|| `sound/modular/wandering.py` | WanderingEngine, Portal, DriftCloudsVoice | modular (drift) | Sound Dust Drift Clouds | nested non-LFO wander + Portal jumps → Cloud/Shadow layer balance drift |
|| `sound/effects/haas_zone.py` | HaasZoneProcessor, ModulationLFO, EnvelopeFollower, BandpassFilter | effects (delay) | Verbos Haas Zone Processor, Marshall Time Modulator | mono audio input → multi-tap modulated short-delay with feedback BPF |
|| `sound/effects/mega_morph.py` | MegaMorph, MultiSegmentEnv, EnvSegment | modulation | Sync Audio MegaMorph | multi-segment envelope lanes → parameter modulation dict (6 shapes, 4 modes, tempo-sync) |
|| `sound/generators/fractal_seq.py` | FractalSequenceGenerator, ThueMorseMelody, FibonacciRhythm, SierpinskiAccent, LogisticMapMelody | generative (sequence) | Kaona B.A.C.H. FRACTAL | fractal/chaotic system params → FractalEvent list + MIDI file |
| `sound/synthesis/air_pipe.py` | AirPipe, AirPipePatch | synthesis (physical, aerophone) | Modartt Airteq | pipe length + air pressure/mod → flue-pipe audio (open/stopped modes, overblow, MPE air) |
| `sound/effects/glitch_chopper.py` | GlitchChopper, ChannelChopper | effects (glitch) | GlitchShredder | stereo audio + bpm + glitch/reverse prob → transient-snapped 16-slot recombination |
| `sound/generators/harmony_writer.py` | HarmonyWriter | generators (harmony/arrangement) | HarmonyKeen | monophonic melody + key + style → rule-based harmony parts (phrase/cadence analysis, SATB voice-leading) |
|| `sound/effects/orbit_sculptor.py` | OrbitalStereoSculptor, OrbitalBandProcessor, LinkwitzRiley4Crossover | effects (spatial/modulation) | SoundGhost Orbit | audio + 3-band LR4 crossover + per-band pan/width/gain modulators → sculpted stereo audio |
|| `sound/effects/delta_sigma_saturator.py` | DeltaSigmaSaturator, DeltaSigmaStage, SlewLimiter, ReconstructionFilter | effects (distortion/saturation) | Mixland Grey Matter, PS1 DAC | audio + drive + strain + mode (clean/console/broken) → DAC-saturated audio |
|| `sound/effects/multiband_saturator.py` | MultibandSaturator, BandConfig | effects (saturation/distortion) | Kreuzberg Audio Oberton | audio + 6 LR4-split bands + per-band algo (15 types) + M/S mode + global trim → saturated stereo audio |
|| `sound/effects/haas_zone.py` | HaasZoneProcessor, ModulationLFO, EnvelopeFollower, BandpassFilter | effects (delay) | Verbos Haas Zone Processor | mono audio → multi-tap modulated short-delay w/ feedback BPF |
|| `sound/effects/mega_morph.py` | MegaMorph, MultiSegmentEnv, EnvSegment, SegmentShape, EnvMode | modulation | Sync Audio MegaMorph | multi-segment envelope → parameter modulation dict |
|| `sound/effects/ir_designer.py` | design_ir, IR_RECIPES (10 generators) | effects (IR synthesis) | Convolution Playground | recipe + duration + optional params → IR array + sr |
|| `sound/generators/fractal_seq.py` | FractalSequenceGenerator, ThueMorseMelody, FibonacciRhythm, SierpinskiAccent, LogisticMapMelody | generative (fractal seq) | Kaona B.A.C.H. FRACTAL | fractal/chaotic params → FractalEvent[] + MIDI |
||| `sound/generators/bach_composer.py` | compose_with, BACH_ENGINES (11 engines) | generative (composition) | Kaona B.A.C.H. (11 languages) | engine name + overrides → BachEvent[] |
||| `sound/synthesis/modal_blot.py` | BLOTEngine, ModalResonator, WaveguideString, FormantFilter, MultibandSaturator, FeedbackDelayNetwork | synthesis (modal) | Laboratory 0 BLOT | lump geometry + midi_root + seed → modal resonator audio (8-mode just-intonation, waveguide, formant, ring mod, saturator, FDN) |
||| `sound/effects/raspel_filter.py` | RaspelProcessor, CascadeFilter, SVF2Pole, Wavefolder | effects (filter/waveshaping) | Kreuzberg Audio Raspel | audio + filter_type/cutoff/resonance/drive/character → saturated filtered + wavefolded audio |
|||| `sound/effects/multiband_saturator.py` | MultibandSaturator, BandConfig | effects (saturation/distortion) | Kreuzberg Audio Oberton | audio + 6 LR4-split bands + per-band algo (15 types) + M/S mode + global trim → saturated stereo audio |
|||| `sound/effects/parallel_filter_bank.py` | ParallelSEMFilterBank, SEMFilter2Pole, FilterSlot | effects (filter) | Analogue Solutions Filtopia | audio + base cutoff → 5 parallel 12dB/oct SEM-style filters with per-slot offset/resonance/mix, summed |
|||| `sound/generators/param_animator.py` | ParameterAnimator, ParamLane, LoopMode | modulation (sequencer) | Cherry Audio Pentaphonic | 4×16-step modulation patterns → per-sample CV signals (cutoff/resonance/pitch_mod/gain) |
||||| `sound/effects/spectral_panner.py` | SpectralBrightnessPanner, BrightnessTracker, PanLaw, LFO | effects (spatial) | Sound Particles Brightness Panner 2 | stereo audio → brightness-controlled auto-panned stereo with virtual centre, LFO blend |
||| `sound/generators/orchid_chord.py` | generate_chord, generate_two_finger_chord, apply_strum/slop/harp/arpeggiate | generators (chord engine) | Telepathic Instruments Orchid V | single-note/two-finger input → chord MIDI pitches + articulation timing |
||| `sound/synthesis/riemann_synth.py` | render_supersaw, zeta_tuned_detune, prime_harmonic_gain, PrimeLFO | synthesis (supersaw) | Riemann Synth by Daniel Breyer | zeta-zero detuning + prime harmonics → detuned supersaw audio + prime-rate LFO |
||| `sound/effects/bass_synth_processor.py` | BassSynthProcessor, detect_pitch, SVFilter | effects (bass synth) | Vexon Audio Tensile | audio bass input → pitch-tracked 3-layer (SUB/ROOT/UPPER) synth output |
||| `sound/synthesis/resonant_delay_voice.py` | ResonantDelayVoice, ComplexOscillator, ResonantDelayMatrix | synthesis (hybrid voice) | NUSofting Sinnah 2.0 | oscillator waveshape + harmonics + noise → resonant delay matrix (chorus/tuned/random/slapback) |
||||| `sound/effects/frequency_shifter.py` | FrequencyShifter, QuadOsc, SpiralProcessor, ShelfFilter | effects (frequency shift) | FAC Gravity | audio + shift_hz → complex SSB frequency-shifted (stereo/mono/quadrature modes, spiral feedback with delay+blur+shelf) |
||||| `sound/effects/bit_crusher.py` | BitCrusher, FidelityConfig | effects (lo-fi) | Modbap Fidelity Theory | audio → sample-rate/bit-depth reduced with Iron/Worn character voicing + ring aliasing |
||||| `sound/generators/poly_arp_seq.py` | Arpeggiator, PolySequencer, ArpSeqCombined | sequencing (arp+seq) | Prophet Rev4 firmware mod | held notes/chords → Up/Down/UpDown/Random/Assign arpeggios + polyphonic step sequence (512 steps, chords≤10 notes, forward/backward/pendulum, transpose) |
||||| `sound/effects/tape_stop.py` | TapeStop, default_rate_curve | effects (time/pitch) | Cableguys TimeStop | audio + mode (classic/modern/loop) + rate curve → tape-stopped audio (classic: pitch+time drop; modern: pitch-only drop, time-locked; loop: capture+retrigger stutter) |
||||| `sound/effects/hyperwarp_granular.py` | HyperWarpGranular, PROFILES | effects (granular) | Baby Audio HyperWarp | audio + profile + step-graph lanes → graph-sequenced granular warp with per-grain sonic imprint (7 profiles) |
||||| `sound/synthesis/odd1_engine.py` | Odd1Microsonic, Playhead, RollingBuffer | synthesis (granular) | Oddment ODD-1/ODD-1v | sample/rolling buffer + time path (fwd/back/freeze) → 2-layer × 4-playhead microsonic render (SYNTH/LIVE/LOOPS) |
||||| `sound/generators/auto_divisi.py` | AutoDivisi | orchestration (voice allocation) | Forma Labs Filament 1.2 | chord + N instrument parts (+ previous assignment) → pitch→part map, minimal-motion + load-balanced; revoice(held) on note-off |
||||| `sound/effects/supervariable_filter.py` | SuperVariableFilter | effects (filter) | Shear Electronics Relic Supervariable VCF | audio + cutoff/res/bandwidth/profile (±1, HP↔notch↔LP) + order → morphable-character filtered audio (bp/x/lp24 modes) |
|||||| `sound/modular/mod_matrix.py` | ModMatrix, MOD_SOURCES, MOD_DESTINATIONS, morph | modulation (routing) | Sequential Take 5 editor | slot config (source→dest, amount, enable) → per-destination summed modulation streams; A/B snapshot morph(t) |
|||||| `sound/generators/chord_arranger.py` | ChordDrivenArranger, euclidean_mask, QUALITIES, MACROS | sequencing (generative arranger) | Midicake UNA | chord progression + macros/lanes → 3 coordinated MIDI event tracks (chord/rhythm, arp melody, bass) w/ ratchet/trill/swing/probability/accent/euclidean-mute |
|||||| `sound/generators/multimode_sample_player.py` | SevenModeSamplePlayer, slide_trigs | sampling (7-mode playback) | Elektron Model-TG firmware | sample → oneshot/loop/slice/granular/stretch/pluck/wave render; equal/transient/manual slicing; slide-trig parameter glide |
|||||| `sound/effects/reverse_reverb.py` | ReverseReverb, make_reverb_ir | effects (reverb) | Bixlab Reverse Reverb | audio + decay/wet/pre-delay → reverse-reverb render (swell into the hit), align-to-hit trim |
|||||| `sound/effects/resonant_filterbank.py` | ResonantFilterbank, band_centers | effects (filterbank) | Erica Synths Resonant Filterbank | audio + band gains/resonance/feedback/spread → 10-band BP filterbank render (Filter mode LP/HP/BP/notch, self-osc drone) |
|||||| `sound/effects/spectral_resonance_suppressor.py` | SpectralResonanceSuppressor | effects (spectral) | Newfangled Audio Fixate:Midrange, Soothe | audio + amount/threshold/band → STFT de-resonated audio (midrange resonant-peak suppression) |
|||||| `sound/synthesis/waveshaper_voice.py` | WaveShaperVoice, chebyshev, WAVESHAPERS | synthesis (wavetable + waveshaping) | Roland n/vision | wavetable + freq/drive/shaper/step-LFO → two-layer shaped stereo render (Chebyshev harmonic generation) |
|||||| `sound/effects/scale_eq.py` | ScaleEQ, DynamicBand, SCALES, note_freq | effects (spectral/musical EQ) | Scaler EQ Pro | audio + root/scale/boost/cut/Q (+live MIDI notes, dynamic per band) → key-locked harmonic-EQ render: in-key boosted, out-of-key cut; M/S Magic Shelf |
|||||| `sound/synthesis/circle_drone.py` | CircleDrone, DETUNE_RANGE_CENTS | synthesis (drone) | Impact Soundworks Circle Drone Of Doom | root + per-osc detune (±3600 c) / waveshape / unison / thick / unity → 6-osc always-on stereo drone w/ A/R env + LP + Schroeder tail |
|||||| `sound/effects/lofi_reverb.py` | LoFiReverb, MODES, rt60 | effects (reverb) | Synthesizers.com Q215 | audio + mode/wet/damp/gain → 11-mode algorithmic reverb (plate/room/hall/cloud/flanged/spring/snappy; 32 kHz Abstract Hall lo-fi modes), stereo decorrelated |
|||||| `sound/effects/spectral_journey.py` | SpectralJourney, SPECTRAL_EFFECTS, stft, istft | effects (spectral/granular) | Blinksonic Holodrift | 8 slot buffers + journey position + ordered effect chain + grain_ms → morphed/spectrally-processed audio |
|||||| `sound/generators/drumline.py` | Drumline, DynamicFilter, MODELS | synthesis (drum machine) | TE OP-XY drumline | model + params (tone/decay/pitch/snap) + 16-step velocities + funk/randomize → drum audio |
|||||| `sound/effects/quadra_morph.py` | QuadraMorph, Corner, morph_weights | effects (morphing multi-FX) | Sample Logic Quadra | 4 corner effect chains + XY position(s)/motion mode → morphed stereo audio |
|||||| `sound/synthesis/keys_engine.py` | KeysEngine, chord_notes, SCALES, CHORDS | synthesis (keys/physical modelling) | TE OP-1 Keys engine, Rhodes/Wurli/Clavinet | model + midi + dur + velocity (+ chord/scale/strum) → keyboard instrument audio |
|||||| `sound/generators/sample_flipper.py` | SampleFlipper, Flip, FLIP_MODES | sequencing (sample flipper) | Knobula Drum Farm Player | 16-slot bank + slot_map + flip mode + steps/bpm → flipped drum audio + plan |
|||||| `sound/generators/key_chord_transformer.py` | KeyChordTransformer, ChordEvent | orchestration/harmony (MIDI transformer) | Denormal Guardrail, zplane Tonic 2 | incoming note + key/scale + spacing (+ strum/arp) → in-key chord events |
|||||| `sound/synthesis/plaits_models.py` | PlaitsVoice, LowpassGate, MODEL_NAMES | synthesis (multi-model voice) | Mutable Instruments Plaits, Push and Groove MICRONIX | model (0..23 subset) + pitch/dur + Harmonics/Timbre/Morph macros + ADSR/LPG → mono voice render (VA/wavefold/FM/formant/harmonic/wavetable/modal/string/drum/noise) |
|||||| `sound/effects/lexicon_224_reverb.py` | Lexicon224Reverb, PROGRAMS | effects (reverb) | Lexicon 224, Cineol-X 224, Dattorro | audio + program/decay/bass-decay/treble-decay/diffusion/mod/dirt → stereo diffuse reverb render (8 cross-coupled modulated delay lines, all-pass diffusers) |
|||||| `sound/synthesis/bbd_resonator.py` | BBDResonatorVoice, estimate_f0 | synthesis (BBD physical modelling) | Morphor ECHON 6, analogue BBD resonators | pitch/dur + decay/tone/excite → clocked bucket-brigade resonator voice (stage-charge-transfer lowpass, ZOH grain, clock jitter, pre-emphasis) |
|||||| `sound/modular/modbox_cv.py` | ThreePhaseLFO, SkewLFO, SampleHold, ModboxCV | modular (CV source) | WMD Modbox MKII, Turing Machine, classic S&H | clock+mode+waveform/shape/loop params → 3-phase LFO + skew LFO + S&H/T&H/Turing CV streams |
|||||| `sound/generators/drum_grid.py` | DrumGridSequencer, DrumLane, DrumStep, DrumHit | sequencing (drum grid) | Rapid Flow drumGRID, Elektron-style grids | bpm+lanes+per-step lanes/Euclidean/shuffle/rolls → drum hit events + stereo render |
|||||| `sound/generators/wave_melody.py` | WaveMelodyGenerator, build_wavetable | generative (wave→melody) | BangZilla Wave Theory, wavetable-driven MIDI | wavetable+key/scale+chords+4 lane params → in-key note stream → absolute-tick MIDI |
|||||| `sound/effects/spectral_sidechain.py` | SpectralSidechain, BlobMap, Canvas2Mix | effects (spectral) | Art DSP Canvas 2.0, spectral sidechain | main+sidechain audio + threshold/ratio/bands → band-ducked audio + blob (pan,height,depth) analytics |
|||||| `sound/synthesis/noise_resonator.py` | NoiseSource, Resonator, NoiseResonatorVoice | synthesis (noise-through-resonance) | Expressive E Noisy 2.6, noise→resonator | noise kind + up to 3 resonator modes (VA/FM/harmonic/wavemap/acoustic) + filter/drive → note/melody render |
|||||| `sound/synthesis/string_ensemble.py` | StringEnsembleVoice, EnsembleSection, LinesVoice, CremaVoice | synthesis (string machine) | Waldorf Crema / Streichfett, string ensembles | midi chord + engine mix + flavour → stereo string-pad render (ensemble chorus + VA lines + shimmer) |
|||||||| `sound/modular/patch_mutator.py` | PatchMutator, ModuleScrambler, Morpher | modular (patch mutation) | Warsaw Wave Revolt, NI Massive XL Mutator | patch dict + selectable/excluded/groups/strength → mutated patch + change report; scrambler; morph frames |
|||| `sound/effects/spectral_warper.py` | SpectralWarper | effects (spectral warp) | Steinberg Cubase 16 Spectral AudioWarp, HALion stretch | audio + stretch/pitch/formant-semitone params → phase-locked, transient-preserving warped audio |
|||| `sound/effects/formant_harmonizer.py` | PSOLAShifter, PitchCorrector, HarmonyStacker, estimate_f0 | effects (vocal tuning/harmony) | Klevgrand Altitude Harmony, Antares/Talkbox-style tuning | mono voice + key/scale/style/intervals → retuned lead + 1-3 diatonic parts + stereo mix |
|| `sound/modular/event_modulator.py` | EventModulator, ModulatedEvent, EventModCurve | modulation (per-event) | Bitwig Studio 6.2 Event Modulators | note event + breakpoint curves → per-voice per-parameter modulation values at any tick; curves move with the event |
|| `sound/effects/reverb_designer.py` | ReverbDesigner, build_ir, process | effects (reverb) | MeldaProduction MReverbDesigner | 6 drawn envelope curves (level/density/width/randomness/noise/filter) → procedural stereo IR → convolution |
||||||| `sound/generators/arp1601_seq.py` | ARP1601Sequencer, SeqStep, StepEvent | sequencing (analogue step seq) | ARP 1601, Behringer 1601, analogue CV sequencers | bpm/split/pattern + per-step CV/gate/bus/skip-reset/PW + transpose → absolute-tick gate events |
||||||| `sound/generators/strum_stretch.py` | strum, stretch_selection, groove_shift, Note | sequencing (note-editor ops) | Cubase 16 Strum / Stretch Selection | note tuples + spread/direction/curve or target length + accel/rit → retimed note tuples |
|||||||| `sound/effects/feedback_loop_fx.py` | FeedbackLoopFX, spectral_codec | effects (feedback delay / codec) | XLN Audio RC-20 V2 Echo+Loss, lo-fi codec degradation | audio + delay/fb/wobble/drive/tone/smear/codec → echo whose repeats degrade per pass |
|||||||| `sound/synthesis/boids_wavetable.py` | BoidFlock, WavetableGrid, Boid | synthesis (flocking wavetable) | Morpheral Machines The Swarm, Reynolds boids | note freq + boid count + attractor/predators → stereo WAV whose timbre is the flock's motion over an nxn frame grid |
|||||||| `sound/modular/mod_functions.py` | ModFunctionBank, Ramp, Tracker, LagProcessor | modulation (function generators) | Oberheim Matrix-12 ramps/trackers/lag | bpm + ramp segments/tracker points/lag times → control-rate modulation streams per destination |
|||||||| `sound/generators/perf_seq.py` | Pattern, Sequencer, MemoryBank, LoopRecorder | sequencing (performance step seq) | Stylophone On-The-Fly | 8-step cell + memories + live direction/effects/swing → absolute-tick NoteEvents + MIDI |
|||||||| `sound/synthesis/sandbender_fm.py` | SandbenderFM, wavefold, svf | synthesis (4-op FM + waveshaping) | Audio Damage Sandbender, DX-style FM with arbitrary routing | ratios/matrix/env → audio |
|||||||| `sound/synthesis/anukari_modal.py` | AnukariScene, ResonatorObject | physical modeling (3D object network) | Anukari 1.1, modal bar/bell banks | objects + 3D positions + hits → audio |
|||||||| `sound/synthesis/slot_morph_synth.py` | SlotMorphSynth, SlotSystem | synthesis (slot-sequenced subtractive) | Unusable Engineering Currents & Nostalgia | osc/filter slot lists + note → audio |
|||||||| `sound/effects/phrase_delay_midgar.py` | Midgar, PhraseDelay, Shimmer, pt2399_delay | effects (phrase capture + lo-fi delay) | Bram Bos MIDGAR | audio → stereo ambient audio |
|||||||| `sound/effects/wax_theory_vinyl.py` | WaxTheory | effects (media/playback model) | Modbap Wax Theory, vinyl sims | audio + side/format/stylus → vinyl audio |
|||||||| `sound/effects/hose_delay.py` | CooperTimeCube, Hose, FractionalDelay | effects (acoustic tube delay) | UAD Cooper Time Cube | audio → stereo hose slapback |
|||||||| `sound/generators/gilla_arp.py` | GillaArp, ClassicArp, ModMatrix | sequencing (harmonic arp) + modulation | quietformat CERNION GILLA ARP | chord + steps → note list / audio |
|||||||| `sound/effects/whole_tone_filterbank.py` | WholeToneFilterbank | effects (spectral filter bank) | AudioThing/Hainbach Seconds, SWR Sekundenfilterbank | audio + band gains/ring mod → stereo filtered audio; freeze + transfer = spectral envelope stamping |
|||||||| `sound/generators/arp2_seq.py` | Arp2, ArpStep | sequencing (probability/ratchet/fill arp) | Synthstrom Deluge Arp 2.0 | chord + steps (probability/iteration/fill) → absolute-tick note events |
|||||||| `sound/synthesis/origami_duo.py` | OrigamiDuo, sine_fold, comparator_morph | synthesis (dual complex osc + M/S) | Larix Elektro Origami Duo, AS3340 voice | note freq + fold/comp/PW/width → stereo audio |
||||||||| `sound/effects/feedback_lab.py` | FeedbackLab, PT2399, SVF | effects (feedback instrument) | Body Synths Laboratory | audio or silence + feedback/routing → self-oscillating stereo drone |
||||||||| `sound/effects/multiband_freq_shifter.py` | MultibandFreqShifter, Hilbert, BandSplitter | effects (3-band SSB shifting) | FAC Shifter, Bode/Hilbert frequency shifters | stereo audio + per-band shift/sideband → shifted stereo audio |
||||||||| `sound/generators/fm_groovebox.py` | FMGroovebox, FMTrack, FMPatch, FMVoice | sequencing + synthesis (4-op FM groovebox) | Pikoto, Digitone, Volca FM | 4 tracks of steps + locks → absolute-tick events + audio |
||||||||| `sound/synthesis/tb303_circuit.py` | TB303Circuit, Ladder | synthesis (303 circuit topology) | Roland TB-303 / DW-303 (topology level) | steps (pitch/accent/slide) → bass audio |
||||||||| `sound/generators/multi_playhead_seq.py` | MultiPlayheadSequencer, SeqTrack, Playhead | sequencing (multi-playhead polymetric) | AARM ADEPT, Norns pattern readers | step pool + 3 heads × division/direction → absolute-tick events + SMF |
||||||||| `sound/effects/upward_dynamics.py` | UpwardDynamics, BandDynamics, FreqLift | effects (upward+downward dynamics) | Freqport FreqLift, upward compressors | stereo audio → 2-band dynamically lifted audio |
||||||||| `sound/effects/structural_split_eq.py` | StructuralSplitEQ, StructuralSplit | effects (transient/tonal split EQ) | Eventide SplitEQ 2, SPL transient designer family | audio → per-element EQ'd/dynamically shaped audio |
||||||||| `sound/generators/formula_drumkit.py` | FormulaDrumKit, DrumVoice, Formula | generators (procedural drum synthesis) | Drumlabooh 14 formula engine, SynthEdit formula drums | kit spec + steps → drum audio |
|||||||||| `sound/synthesis/virus_va.py` | VirusVA, VirusVoice, VirusOsc, VirusFilter | synthesis (virtual analog) | Access Virus B/C, InfeKt-FM1 firmware | midi notes + patch → polyphonic morphing-osc VA audio (unison/mono) |
|||||||||| `sound/synthesis/paraphonic_voice.py` | ParaphonicVoice, ParaphonicOsc, SaturatingMixer, LadderFilter | synthesis (paraphonic) | Dubspot SM-1, Moog Grandmother-style paraphonic | notes + mode/mk → shared-filter paraphonic voice audio |
|||||||||| `sound/generators/wavetable_drums.py` | WavetableDrumMachine, DrumTrack, WavetableOsc, TickSource | generators (drum synthesis + sequencing) | Sonicware CyDrums', wavetable drum machines | pattern dict → stereo drum audio + hit events |
||||||||||| `sound/effects/drum_replacer.py` | DrumReplacer, detect_hits, hit_feature | effects (drum replacement) | Drumagog 6, Slate Trigger | drum track + samples → replaced/reinforced track |
|||||||||| `sound/effects/spectral_reverb.py` | SpectralReverb, SpectralGate, SpectralDucker, HarmonyFollow, SpectralEnhancer, PitchShifter, FrequencyShifter | effects (spectral reverb) | BLEASS Spectral Reverb | audio → FFT spectral reverb w/ configurable block/hop/smooth, spectral maps, 4 block slots |
||||||||| `sound/modular/drawable_shapes.py` | DrawableShape, MotionLFO | modulation (drawable shapes) | Zero9 Earthwave | breakpoints → shape values (Hz or tempo-synced, bipolar/unipolar, depth/offset/smoothing) |
||||||||| `sound/effects/percolate_granular.py` | PercolateEngine | effects (granular) | ebbandflow Lanes Percolate | audio → transient-detected impulse pool → random-selected recombined impulses |
||| `sound/sync/clock.py` | DAWClockBridge | sync | MTC/MIDI clock | bpm → clock pulses |
|| `sound/render/fluidsynth.py` | FluidSynthRenderer | render | SF2 synth | MIDI → WAV |
|| `sound/render/vst.py` | VSTRenderer | render | DAW VST3 | MIDI → VST audio |
|| `sound/render/pipeline.py` | RenderPipeline | render | export chain | MIDI → WAV/OGG/stems |
|| `sound/synthesis/image_sounder.py` | ImageSounder | synthesis (additive/image sonification) | MeldaProduction MSoundFactory ImageSounder | image path → spectral frames → additive WAV (pixel rows = harmonic amplitudes, columns = time frames; RGB → stereo L/R/C) |
||| `sound/generators/sq1_seq.py` | SQ1Sequencer, SQ1Channel, SQ1Step, ScalePreset | sequencing (step sequencer) | Korg SQ-1 mkII | 2×8 steps + scale quantise + transpose + active step + step jump + slide → CV/gate events; 8 playback modes (parallel/chain/random/pingpong) |
||| `sound/effects/spectral_unmasking.py` | SpectralUnmaskingDelay | effects (spectral delay) | PhotonDSP 3D GammaDelay | audio + delay_ms/feedback/amount/threshold/selectivity/wet/dry → spectrally-unmasked delay (N-band STFT overlap analysis, per-band repeat attenuation) |
||| `sound/generators/auto_articulations.py` | AutoArticulator, Articulation, NoteContext | orchestration (articulation suggestion) | Orchestral Tools Eclectic | note context (pitch/vel/duration/interval/phrase position) → articulation name (15 built-in, rule-based scoring) |
|||| `sound/effects/pitch_to_midi.py` | PitchTracker, audio_to_midi, NoteEvent | pitch detection | Akai MPC OS 3.11 | mono audio → MIDI NoteEvent list (YIN autocorrelation, onset/offset segmentation, velocity estimation) |
|||| `sound/effects/multiband_spatial.py` | MultibandSpatialProcessor, BandConfig, AdvancedSpatialConfig | effects (spatial/multiband) | PhotonDSP 3D WideEngine | stereo audio + per-band pan/Haas/detune/width → spatially processed stereo (5-band LR8, Advanced Spatial mode, transient-aware reduction) |
||||| `sound/effects/cycle_wavetable.py` | CycleWavetable, CycleFrame | synthesis (wavetable) | VirSyn Tera Pro 3.4 Cycles Mode | waveform → cycle-extracted wavetable → scanned audio at variable rate/offset |
||||| `sound/effects/panomatrix.py` | Panomatrix, BandConfig, CrossoverBank, TransientSustainSplit, DynamicsProcessor, SaturationProcessor | effects (spatial/dynamics/saturation) | Panorama Labs Panomatrix | stereo audio → 5-band LR4 split → M/S decode → T/S split → 2D matrix dynamics + saturation → recombined stereo |
||||| `sound/synthesis/struck_bar.py` | StruckBar, MATERIALS | synthesis (physical modeling, modal) | VirtualRobot Chime | freq+dur+material+decay+detune → struck-bar modal synthesis audio (inharmonic free-free bar series, 4 material profiles) |
| `sound/effects/bleass_spectral_gate.py` | BleassSpectralGate | effects (spectral gate) | BLEASS Spectral Gate | audio + threshold/mode/tilt/sharpness/attack/release → FFT per-frequency gated audio (manual/auto, M/S, freeze/delta, energy compensation) |
| `sound/effects/multivoice_chorus.py` | MultivoiceChorus, VoiceConfig | effects (chorus/harmonizer) | Instant Audio Tetrasonic | mono + 4 voice configs (offset/filter/pitch/effect) → 4-voice chorus/harmonizer mix (12 effects, key/scale harmonize, vintage) |
| `sound/generators/longform_euclidean.py` | LongformEuclidean, EuclideanPattern, RhythmEvent, bjorklund | sequencing (long-form Euclidean) | Chronologies (Max for Live) | 8 patterns × ≤100 steps (pulses/steps/rotation) → interlocking Euclidean events + MIDI (LCM cycle analysis) |
| `sound/synthesis/coprimia_engine.py` | CoprimiaEngine, SubharmonicVoice, SubharmonicOsc, PitchSequencer, ClockDivider, PulseLogic | synthesis (subharmonic) + sequencing (polyrhythmic) | Trambustissimo COPRIMIA | two oscs × {/1,/2,/4} (six-tone) + two 4-step pitch sequencers + four /1../16 clock dividers (OR/XOR) → polyrhythmic subharmonic audio |
| `sound/synthesis/super_808.py` | Super808, S808Pattern | synthesis (analog drum) + sequencing (per-step) | AudioKit Pro Super 808 | name+tune+velocity → synthesized 808 drum hit; 16-step pattern with per-step tuning/velocity → mix |
| `sound/generators/weather_gen.py` | WeatherGen | generative (data mapping) | WeatherGen | weather snapshot (temp/wind/humidity/radar) → note events + ambient audio (root pitch/scale, tempo/density, brightness, tick probability) |
| `sound/effects/stereo_field_morph.py` | StereoFieldMorph, StereoField, pan_gains | effects (stereo imaging/morph) | OSCILL/R L/RRY | {signal, pan, level} sources + B snapshot → constant-power stereo mix with smoothstep A/B pan/level morph + animated pan LFO |

## 2. Categories at a glance

| Category | Purpose | Key files |
|---|---|---|
|| **synthesis/** | create audio from scratch | phase_mod, modal, granular, vocal, additive, bowed, mass_spring, polysynth, west_coast, mono_synth, dx7_voice, equation_synth, drum_synth_606, spectral_wavetable, memorymoog_synth, supersaw_swarm, formant_voice, modal_blot |
||| **effects/** | transform existing audio | filter, reverb, fdn_reverb, vowel_filter, tape_delay, multiband, quantize_mod, mastering, production_chain, spectral_gate, tilt_eq, liminal_reverb, scale_locked_granular, overlap_comp, room_reverb, bbd_chorus, shimmer_reverb, subharmonic, raspel_filter, spectral_panner, parallel_filter_bank, spectral_reverb, percolate_granular |
| **modular/** | node-graph DSP | graph, math_mod, patch_loader, drawable_shapes |
|| **generators/** | generative event/pattern engines | event_core, dice, ratchet_seq, complex_noise, micro_timing_seq, trig_cond_seq, param_lock_seq, sample_slicer, param_animator |
| **analysis/** | extract info from audio | pitch, rhythm, chroma |
| **render/** | symbolic → audio | fluidsynth, vst, pipeline |
| **tuning/** | microtonal / just intonation | just_intonation |
| **sync/** | DAW clock | clock |
| **utils/** | shared helpers | io, envelope, pitch, midi |

## 3. How to use in a workflow

### A. Full composition → sound pipeline (most common)
```python
# 1. compose (UnitMatrix)
composer = UnitMatrixComposer(bpm=120)
composer.create_matrix(num_voices=4, num_sections=4)
# ... add voices/sections/fill cells ...
ok, msg = composer.validate()          # zero-drift gate
composer.to_midi("out.mid")

# 2. render MIDI → WAV/OGG + stems
from sound.render import RenderPipeline
pipe = RenderPipeline(fluidsynth_bin=".../fluidsynth", soundfont_path="TimGM6mb.sf2")
pipe.render_to_wav("out.mid", "mix.wav")
pipe.render_to_ogg("out.mid", "mix.ogg")
stems = pipe.render_stems("out.mid", "stems/", format="wav")
```

### B. Transform a rendered mix (effects chain)
```python
from sound.effects import AlgorithmicReverb, BiquadFilter, TapeDelay, normalize_to_lufs
from sound.utils.io import read_wav, write_wav

audio, sr = read_wav("mix.wav")
wet = AlgorithmicReverb(sample_rate=sr).process(audio, size=0.7)
wet = BiquadFilter(sample_rate=sr).process(wet, cutoff=12000, mode="lowpass")
wet = TapeDelay(sample_rate=sr).process(wet, delay_seconds=0.28, feedback=0.3)
write_wav("mix_processed.wav", wet, sr)
```

### C. Synthesize from scratch (no MIDI)
```python
from sound.synthesis import PhaseModSynth, ModalSynth, FormantVocalGuide

pm = PhaseModSynth().render_note(freq=440.0, duration=1.0, mod_depth=2.0)   # FM tone
marimba = ModalSynth(preset="marimba").render_note(midi=72, duration=0.5)  # physical
voc = FormantVocalGuide().render_syllable(freq=330.0, dur=1.0, vowel="a")  # formant
```

### D. Generative events (pattern engines)
```python
from sound.generators.event_core import MarkovCore, EuclideanCore

mc = MarkovCore(transition_matrix={0: {0: 0.5, 1: 0.5}, 1: {0: 0.5, 1: 0.5}})
seq = mc.generate(steps=32, seed=42)              # probability-driven events
ec = EuclideanCore()
hits = ec.generate(steps=16, pulses=5)            # Euclidean rhythm
```

### E. Modular node graph
```python
from sound.modular.graph import Node, OscNode, GainNode, LfoNode

g = OscNode(freq=220.0, waveform="saw")
lfo = LfoNode(freq=0.5)
gain = GainNode(gain=0.5)
# connect and process n_samples
```

## 4. Replicability flow (surveillance → registry → code)

1. **Surveillance cron** (Mon/Thu) finds gear techniques → `hermes_agent/surveillance.md`
2. **Registry** `hermes_agent/methods-registry.md` tracks SP-xxx status
3. **Code lands** in `sound/` (see paths above)
4. **This overview** keeps the comparable + how-to-use view current

## 5. Pitfalls

- `sound/synthesis/granular.py` stochastic grains need a seed for determinism
- `sound/effects/*` per-sample Python loops are offline-only (not real-time)
- `VSTRenderer` requires the py3.11 env (dawdreamer); `FluidSynthRenderer` works everywhere
- Microtonal export uses pitch bends (2-semitone range default) — check `MicrotonalExporter(cents_range=...)`
- `production_chain.py` stages run in order; each stage's report has `summary_table()`
