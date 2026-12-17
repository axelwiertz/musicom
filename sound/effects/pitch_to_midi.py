"""Pitch-to-MIDI Converter — Akai MPC OS 3.11-style.

Monophonic pitch detection using autocorrelation (YIN-inspired) that converts
audio input into MIDI note events.  Supports real-time streaming and sample-
based batch transcription.

Architecture
------------
1. **Pitch detection**: Normalised autocorrelation (YIN-style) with a
   difference-function minimum search over a configurable pitch range.
2. **Note segmentation**: Adaptive energy threshold detects note onsets and
   offsets; pitch is tracked continuously and quantised to the nearest MIDI
   note.
3. **MIDI output**: Produces note-on/note-off events with velocity (from RMS
   energy), pitch (MIDI note number), and timing (in seconds or ticks).

Limitations
-----------
- **Monophonic only** — polyphonic pitch detection requires spectral methods
  (NMF, neural nets) beyond the scope of this module.
- Latency = one analysis window (default ~46 ms at 2048/44100).
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


# ---------------------------------------------------------------------------
# Pitch detection core (YIN-inspired)
# ---------------------------------------------------------------------------

def _difference_function(signal: np.ndarray, max_lag: int) -> np.ndarray:
    """Compute YIN difference function d(tau)."""
    n = len(signal)
    d = np.zeros(max_lag)
    for tau in range(1, max_lag + 1):
        diff = signal[:n - tau] - signal[tau:]
        d[tau - 1] = np.sum(diff * diff)
    return d


def _cumulative_mean_normalised(d: np.ndarray) -> np.ndarray:
    """Apply cumulative mean normalisation to the difference function."""
    dn = np.zeros_like(d)
    running = 0.0
    for tau in range(len(d)):
        running += d[tau]
        dn[tau] = d[tau] * tau / running if running > 0 else 1.0
    return dn


def detect_pitch(
    signal: np.ndarray,
    sample_rate: int = 44100,
    min_freq: float = 65.0,    # C2
    max_freq: float = 2100.0,  # ~C7
    threshold: float = 0.1,
) -> Tuple[Optional[float], float]:
    """Detect fundamental frequency in a mono signal.

    Parameters
    ----------
    signal : (N,) ndarray
        Mono audio frame.
    sample_rate : int
        Sample rate in Hz.
    min_freq, max_freq : float
        Search range in Hz.
    threshold : float
        YIN threshold for period candidate acceptance (lower = stricter).

    Returns
    -------
    (f0, confidence) where f0 is None if no pitch detected, confidence 0..1.
    """
    if len(signal) < 2:
        return None, 0.0

    max_lag = min(len(signal) // 2, int(sample_rate / min_freq))
    min_lag = max(1, int(sample_rate / max_freq))

    if max_lag <= min_lag:
        return None, 0.0

    d = _difference_function(signal, max_lag)
    dn = _cumulative_mean_normalised(d)

    # Find first tau where dn[tau] < threshold
    tau_star = None
    for tau in range(min_lag, max_lag):
        if dn[tau] < threshold:
            tau_star = tau
            break

    if tau_star is None:
        # Absolute minimum
        tau_star = int(np.argmin(dn[min_lag:max_lag])) + min_lag
        if dn[tau_star] > 0.5:
            return None, 0.0

    # Parabolic interpolation for sub-sample accuracy
    if 1 < tau_star < len(dn) - 1:
        a, b, c = dn[tau_star - 1], dn[tau_star], dn[tau_star + 1]
        if a + c - 2 * b != 0:
            tau_star = tau_star + (a - c) / (2 * (a + c - 2 * b))

    f0 = sample_rate / tau_star if tau_star > 0 else 0.0
    confidence = max(0.0, 1.0 - dn[int(tau_star)])

    # Clamp to search range
    if f0 < min_freq or f0 > max_freq:
        return None, confidence * 0.5

    return f0, confidence


def freq_to_midi(freq: float) -> int:
    """Convert frequency in Hz to the nearest MIDI note number (A4 = 69 = 440 Hz)."""
    if freq <= 0:
        return 0
    return int(round(69 + 12 * np.log2(freq / 440.0)))


def midi_to_freq(midi: int) -> float:
    """Convert MIDI note number to frequency in Hz."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def estimate_velocity(signal: np.ndarray) -> int:
    """Estimate MIDI velocity (0..127) from signal RMS energy."""
    rms = np.sqrt(np.mean(signal * signal)) if len(signal) > 0 else 0.0
    # Map RMS to velocity (log scale)
    db = 20 * np.log10(max(rms, 1e-10))
    # -60 dBFS → 0, 0 dBFS → 127
    velocity = int(127 * (db + 60) / 60)
    return max(0, min(127, velocity))


# ---------------------------------------------------------------------------
# Note segmentation
# ---------------------------------------------------------------------------

@dataclass
class NoteEvent:
    """A detected MIDI note event from pitch-to-MIDI conversion."""
    pitch: int            # MIDI note number (0..127)
    velocity: int         # MIDI velocity (0..127)
    onset_sec: float      # Onset time in seconds
    offset_sec: float = 0.0  # Offset time in seconds
    confidence: float = 1.0  # Detection confidence 0..1


class PitchTracker:
    """Streaming pitch tracker with onset/offset detection.

    Parameters
    ----------
    sample_rate : int
        Audio sample rate.
    hop_size : int
        Samples between analyses (default 512).
    window_size : int
        Analysis window size (default 2048).
    min_freq : float
        Minimum detectable frequency (default 65 Hz / C2).
    max_freq : float
        Maximum detectable frequency (default 2100 Hz / ~C7).
    voice_threshold : float
        RMS energy threshold for voice activity detection (default 0.005).
    hold_frames : int
        Frames to hold note after energy drops (default 3).
    min_note_duration : float
        Minimum note duration in seconds (default 0.05).
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        hop_size: int = 512,
        window_size: int = 2048,
        min_freq: float = 65.0,
        max_freq: float = 2100.0,
        voice_threshold: float = 0.005,
        hold_frames: int = 3,
        min_note_duration: float = 0.05,
    ):
        self.sr = sample_rate
        self.hop = hop_size
        self.win = window_size
        self.min_freq = min_freq
        self.max_freq = max_freq
        self.voice_threshold = voice_threshold
        self.hold_frames = hold_frames
        self.min_note_dur = min_note_duration

        self._current_pitch: Optional[float] = None
        self._current_note: Optional[NoteEvent] = None
        self._notes: List[NoteEvent] = []
        self._silence_counter = 0
        self._frame_time = hop_size / sample_rate
        self._global_time = 0.0

    def reset(self):
        """Reset tracker state for a new stream."""
        self._current_pitch = None
        self._current_note = None
        self._notes = []
        self._silence_counter = 0
        self._global_time = 0.0

    def process_frame(self, frame: np.ndarray):
        """Process one audio frame.

        Parameters
        ----------
        frame : ndarray
            Audio frame of length `self.win` samples.
        """
        if len(frame) < self.win:
            return

        rms = np.sqrt(np.mean(frame * frame))
        t = self._global_time

        if rms < self.voice_threshold:
            self._silence_counter += 1
            if self._silence_counter > self.hold_frames and self._current_note is not None:
                # End current note
                self._current_note.offset_sec = t
                if self._current_note.offset_sec - self._current_note.onset_sec >= self.min_note_dur:
                    self._notes.append(self._current_note)
                self._current_note = None
                self._current_pitch = None
        else:
            self._silence_counter = 0
            f0, conf = detect_pitch(frame, self.sr, self.min_freq, self.max_freq)

            if f0 is not None and conf > 0.5:
                midi = freq_to_midi(f0)
                vel = estimate_velocity(frame)

                if self._current_note is None:
                    # Start new note
                    self._current_note = NoteEvent(
                        pitch=midi,
                        velocity=vel,
                        onset_sec=t,
                        confidence=conf,
                    )
                    self._current_pitch = f0
                elif abs(f0 - self._current_pitch) > 5.0:  # type: ignore[operator]
                    # Pitch changed significantly — end old note, start new
                    if self._current_note is not None:
                        self._current_note.offset_sec = t
                        if self._current_note.offset_sec - self._current_note.onset_sec >= self.min_note_dur:
                            self._notes.append(self._current_note)
                    self._current_note = NoteEvent(
                        pitch=midi,
                        velocity=vel,
                        onset_sec=t,
                        confidence=conf,
                    )
                    self._current_pitch = f0
                else:
                    # Update current note pitch (median smooth)
                    self._current_pitch = 0.5 * self._current_pitch + 0.5 * f0

        self._global_time += self._frame_time

    def process(self, audio: np.ndarray) -> List[NoteEvent]:
        """Process an entire audio signal and return detected note events.

        Parameters
        ----------
        audio : (N,) ndarray
            Mono audio signal.

        Returns
        -------
        list of NoteEvent
            Detected MIDI note events, sorted by onset time.
        """
        self.reset()
        for offset in range(0, len(audio) - self.win, self.hop):
            frame = audio[offset:offset + self.win]
            self.process_frame(frame)

        # Close final note
        if self._current_note is not None:
            self._current_note.offset_sec = self._global_time
            if self._current_note.offset_sec - self._current_note.onset_sec >= self.min_note_dur:
                self._notes.append(self._current_note)

        return self._notes


# ---------------------------------------------------------------------------
# High-level convenience
# ---------------------------------------------------------------------------

def audio_to_midi(
    audio: np.ndarray,
    sample_rate: int = 44100,
    min_freq: float = 65.0,
    max_freq: float = 2100.0,
    voice_threshold: float = 0.005,
) -> List[NoteEvent]:
    """Convert mono audio to MIDI note events (monophonic pitch tracking).

    Parameters
    ----------
    audio : (N,) ndarray
        Mono audio signal.
    sample_rate : int
        Sample rate in Hz.
    min_freq, max_freq : float
        Pitch detection range in Hz.
    voice_threshold : float
        RMS threshold for voice activity.

    Returns
    -------
    list of NoteEvent
        Detected MIDI note events.
    """
    tracker = PitchTracker(
        sample_rate=sample_rate,
        min_freq=min_freq,
        max_freq=max_freq,
        voice_threshold=voice_threshold,
    )
    return tracker.process(audio)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo():
    """Demonstrate pitch-to-MIDI on a simple generated tone."""
    sr = 44100
    duration = 2.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    # Generate: C4 (261.63 Hz) for 0.5s, E4 (329.63 Hz) for 0.5s, G4 (392 Hz) for 0.5s, silence
    segments = []
    for f, dur in [(261.63, 0.5), (329.63, 0.5), (392.00, 0.5)]:
        n = int(sr * dur)
        seg_t = t[:n] if len(t) >= n else t
        segments.append(0.3 * np.sin(2 * np.pi * f * seg_t))
    audio = np.concatenate(segments) if segments else np.array([])
    # Add a tiny silence gap between notes
    silence = np.zeros(int(sr * 0.1))
    audio = np.concatenate([
        segments[0],
        silence,
        segments[1],
        silence,
        segments[2],
        silence,
    ])

    notes = audio_to_midi(audio, sample_rate=sr)

    print(f"PitchToMIDI demo: {len(notes)} note(s) detected from {len(audio)/sr:.2f}s audio:")
    for n in notes:
        print(f"  MIDI {n.pitch} ({n.pitch:3d})  vel={n.velocity:3d}  "
              f"onset={n.onset_sec:.3f}s  offset={n.offset_sec:.3f}s  "
              f"conf={n.confidence:.2f}")

    if notes:
        print("  OK — pitch-to-MIDI conversion produced output.")
    else:
        print("  WARNING: no notes detected (may need lower voice_threshold).")

    return notes


if __name__ == "__main__":
    demo()