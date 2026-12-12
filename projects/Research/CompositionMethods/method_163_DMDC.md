# Dynamic Mode Decomposition Composition (DMDC)

**Method ID:** 163
**Paradigm:** AI-Driven
**Layer:** concrete
**Acronym:** DMDC

## Overview

Dynamic Mode Decomposition Composition (DMDC) applies the DMD algorithm from fluid dynamics and Koopman operator theory to decompose musical snapshot sequences into coherent spatiotemporal modes, each with a fixed oscillation frequency and growth/decay rate. Composition proceeds by evolving the learned linear model forward, editing the eigenvalue spectrum, or mixing modes from multiple sources.

## The DMD Algorithm (SVD-based, Exact DMD)

Given a time series of snapshot vectors $\mathbf{x}_k \in \mathbb{R}^M$ (e.g., $M$ pitch-class/velocity bins at time step $k$), arranged into two data matrices:

$$\mathbf{X} = [\mathbf{x}_1, \mathbf{x}_2, \ldots, \mathbf{x}_{N-1}] \in \mathbb{R}^{M \times (N-1)}$$
$$\mathbf{X}' = [\mathbf{x}_2, \mathbf{x}_3, \ldots, \mathbf{x}_N] \in \mathbb{R}^{M \times (N-1)}$$

DMD assumes $\mathbf{x}_{k+1} = \mathbf{A} \mathbf{x}_k$ and computes the leading eigendecomposition of $\mathbf{A}$:

1. **SVD**: $\mathbf{X} \approx \mathbf{U}_r \mathbf{\Sigma}_r \mathbf{V}_r^*$ (rank $r$ truncation)
2. **Reduced operator**: $\tilde{\mathbf{A}} = \mathbf{U}_r^* \mathbf{X}' \mathbf{V}_r \mathbf{\Sigma}_r^{-1} \in \mathbb{C}^{r \times r}$
3. **Eigendecomposition**: $\tilde{\mathbf{A}} \mathbf{W} = \mathbf{W} \mathbf{\Lambda}$, $\mathbf{\Lambda} = \mathrm{diag}(\lambda_1, \ldots, \lambda_r)$
4. **DMD modes**: $\mathbf{\Phi} = \mathbf{U}_r \mathbf{W}$ (spatial patterns)
5. **Mode amplitudes**: $\mathbf{b} = \mathbf{\Phi}^\dagger \mathbf{x}_1$
6. **Continuous eigenvalues**: $\omega_k = \log(\lambda_k) / \Delta t$

Reconstruction at any future time $t$:

$$\mathbf{x}(t) = \sum_{k=1}^{r} b_k \phi_k e^{\omega_k t} = \mathbf{\Phi} \, \mathrm{diag}(e^{\boldsymbol{\omega} t}) \, \mathbf{b}$$

### Musical Interpretation

| DMD Quantity | Musical Meaning |
|---|---|
| Mode $\phi_k$ | Spatial pattern: chord voicing, melodic contour, textural fingerprint |
| $|\lambda_k| = 1$ | Sustained oscillation (loop/ostinato) |
| $|\lambda_k| < 1$ | Decaying mode (dying resonance, cadence) |
| $|\lambda_k| > 1$ | Growing mode (crescendo, build-up) |
| $\arg(\lambda_k) = 2\pi f_k \Delta t$ | Oscillation frequency (rhythmic rate) |
| $b_k$ | Mode amplitude (initial strength) |

## Composition Strategies

1. **Direct reconstruction**: Decompose reference piece, re-synthesize from mode subset (style-aware compression)
2. **Forecasting**: Evolve DMD beyond training window for continuation
3. **Spectral editing**: Rotate $\arg(\lambda_k)$ (tempo shift), scale $|\lambda_k|$ (tension), zero modes (remove components)
4. **Amplitude modulation**: Per-section $b_k^{(s)} = b_k \cdot w_k(s)$ for dynamic arcs
5. **Mode mixing**: Spatial patterns from piece 1, temporal rates from piece 2
6. **Multi-resolution DMD**: Separate fast (ornamentation) from slow (form) modes
7. **DMD with control**: Interactive composition via control signals

## Python Implementation Sketch

```python
import numpy as np
from scipy import linalg

class DMDComposer:
    """Dynamic Mode Decomposition for symbolic music generation."""

    def __init__(self, rank=20):
        self.rank = rank
        self.modes = None        # DMD modes Φ
        self.eigenvalues = None  # DMD eigenvalues Λ
        self.amplitudes = None   # Mode amplitudes b
        self.dt = None           # Snapshot time step

    def fit(self, X, dt=1.0):
        """
        Fit DMD on snapshot matrix X (pitch × time).

        Parameters
        ----------
        X : ndarray, shape (M, N)
            Snapshot matrix: rows = pitch bins, columns = time snapshots
        dt : float
            Time step between snapshots (in beats/seconds/ticks)
        """
        X1 = X[:, :-1]  # first N-1 snapshots
        X2 = X[:, 1:]   # last N-1 snapshots

        # SVD
        U, S, Vh = linalg.svd(X1, full_matrices=False)
        r = min(self.rank, len(S))
        U_r = U[:, :r]
        S_r = np.diag(S[:r])
        V_r = Vh[:r, :].conj().T

        # Reduced Koopman operator
        A_tilde = U_r.conj().T @ X2 @ V_r @ np.linalg.inv(S_r)

        # Eigendecomposition
        eigenvalues, W = linalg.eig(A_tilde)

        # DMD modes
        Phi = U_r @ W

        # Mode amplitudes (initial condition projection)
        b = np.linalg.lstsq(Phi, X[:, 0], rcond=None)[0]

        self.modes = Phi
        self.eigenvalues = eigenvalues
        self.amplitudes = b
        self.dt = dt
        return self

    def reconstruct(self, t):
        """
        Reconstruct the state at continuous time t.

        Parameters
        ----------
        t : float or ndarray
            Time(s) to evaluate

        Returns
        -------
        x_t : ndarray, shape (M,) or (M, len(t))
            Reconstructed snapshot(s)
        """
        omega = np.log(self.eigenvalues) / self.dt
        if np.isscalar(t):
            return (self.modes @ (self.amplitudes * np.exp(omega * t))).real
        else:
            T = np.asarray(t)
            result = np.zeros((self.modes.shape[0], len(T)))
            for i, ti in enumerate(T):
                result[:, i] = (self.modes @ (self.amplitudes *
                    np.exp(omega * ti))).real
            return result

    def forecast(self, n_steps):
        """Forecast n_steps beyond training data."""
        return self.reconstruct(np.arange(n_steps) + self.dt)

    def edit_spectrum(self, eigenvalue_mask=None, amplitude_scale=None,
                      phase_shift=None):
        """
        Create a copy with modified eigenvalues/amplitudes.

        Parameters
        ----------
        eigenvalue_mask : ndarray of bool, shape (r,)
            Keep only selected modes
        amplitude_scale : ndarray, shape (r,)
            Per-mode amplitude scaling
        phase_shift : ndarray, shape (r,)
            Per-mode eigenvalue phase rotation (radians)
        """
        import copy
        new = copy.deepcopy(self)
        if eigenvalue_mask is not None:
            new.modes = new.modes[:, eigenvalue_mask]
            new.eigenvalues = new.eigenvalues[eigenvalue_mask]
            new.amplitudes = new.amplitudes[eigenvalue_mask]
        if amplitude_scale is not None:
            new.amplitudes = new.amplitudes * amplitude_scale
        if phase_shift is not None:
            new.eigenvalues = new.eigenvalues * np.exp(1j * phase_shift)
        return new

    def snapshots_from_roll(self, piano_roll, hop_length=1):
        """
        Build snapshot matrix from a piano roll.

        Parameters
        ----------
        piano_roll : ndarray, shape (M, T)
            Binary or velocity-weighted piano roll
        hop_length : int
            Snapshot stride in time steps

        Returns
        -------
        X : ndarray, shape (M, N)
            Snapshot matrix
        """
        return piano_roll[:, ::hop_length]

    def roll_from_snapshots(self, X, n_frames):
        """
        Reconstruct a piano roll from snapshots.

        Parameters
        ----------
        X : ndarray, shape (M, N)
            Reconstructed snapshot matrix
        n_frames : int
            Number of time frames in the output

        Returns
        -------
        roll : ndarray, shape (M, n_frames)
            Piano roll (velocity-weighted)
        """
        # Interpolate N snapshots to n_frames frames
        from scipy.interpolate import interp1d
        x_old = np.linspace(0, 1, X.shape[1])
        x_new = np.linspace(0, 1, n_frames)
        f = interp1d(x_old, X, axis=1, kind='linear')
        return f(x_new)


def piano_roll_to_events(roll, threshold=0.5, min_duration=1):
    """
    Convert a velocity-weighted piano roll to note events.

    Parameters
    ----------
    roll : ndarray, shape (M, T)
        Velocity-weighted piano roll (rows = MIDI pitches)
    threshold : float
        Velocity threshold for note-on detection
    min_duration : int
        Minimum note duration in frames

    Returns
    -------
    events : list of (pitch, onset, duration, velocity)
    """
    events = []
    in_note = np.zeros(roll.shape[0], dtype=bool)
    onset_frame = np.zeros(roll.shape[0], dtype=int)
    onset_vel = np.zeros(roll.shape[0])

    for t in range(roll.shape[1]):
        for p in range(roll.shape[0]):
            vel = roll[p, t]
            if vel > threshold and not in_note[p]:
                in_note[p] = True
                onset_frame[p] = t
                onset_vel[p] = vel
            elif vel <= threshold and in_note[p]:
                in_note[p] = False
                dur = t - onset_frame[p]
                if dur >= min_duration:
                    events.append((p + 21, onset_frame[p], dur, onset_vel[p]))
                    # MIDI note 0 = C-1, so p+21 maps p=0 to A0

    # Handle notes still on at the end
    for p in range(roll.shape[0]):
        if in_note[p]:
            dur = roll.shape[1] - onset_frame[p]
            if dur >= min_duration:
                events.append((p + 21, onset_frame[p], dur, onset_vel[p]))

    return events


# ====================================================================
# Musicom UnitMatrix integration
# ====================================================================

def dmdc_compose(snapshot_matrix, num_voices=4, num_sections=4,
                 rank=20, bpm=120, ticks_per_beat=480, beats_per_bar=4):
    """
    Compose a piece using DMD mode decomposition and evolution.

    Parameters
    ----------
    snapshot_matrix : ndarray, shape (M, N)
        Reference snapshot data (or designed initial material)
    num_voices : int
        Number of UnitMatrix voices
    num_sections : int
        Number of UnitMatrix sections
    rank : int
        DMD truncation rank
    bpm : int
        Tempo
    ticks_per_beat : int
        MIDI ticks per beat
    beats_per_bar : int
        Beats per bar

    Returns
    -------
    composer : UnitMatrixComposer
        Filled composer ready for validate()+to_midi()
    """
    from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit
    from structures import MidiInstrument

    # Fit DMD
    dmdc = DMDComposer(rank=rank)
    dmdc.fit(snapshot_matrix, dt=1.0)

    # Generate per-section mode amplitude schedules
    sections = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'][:num_sections]
    bars_per_section = 4
    bar_ticks = ticks_per_beat * beats_per_bar

    composer = UnitMatrixComposer(
        bpm=bpm, ticks_per_beat=ticks_per_beat, beats_per_bar=beats_per_bar
    )
    composer.create_matrix(num_voices=num_voices, num_sections=num_sections)

    for v in range(num_voices):
        composer.add_voice(f"Voice{v+1}",
                           program=MidiInstrument.PIANO,
                           channel=v)

    for s_idx, section in enumerate(sections):
        composer.add_section(section, bars=bars_per_section)
        section_len = bars_per_section * bar_ticks
        n_frames = bars_per_section * 16  # 16 frames per bar

        # Per-section amplitude modulation
        theta = s_idx / max(num_sections - 1, 1) * np.pi
        amp_scale = 0.5 + 0.5 * np.sin(theta + np.linspace(
            0, 2 * np.pi, dmdc.amplitudes.shape[0]))
        edited = dmdc.edit_spectrum(amplitude_scale=amp_scale)

        # Generate per-voice material
        for v in range(num_voices):
            t = np.linspace(0, n_frames * dmdc.dt, n_frames)
            x_t = edited.reconstruct(t)

            # Assign voice v a subset of pitch rows
            M = x_t.shape[0]
            voice_rows = slice(v * M // num_voices,
                               (v + 1) * M // num_voices)
            voice_roll = x_t[voice_rows, :]

            # Convert to events
            events = piano_roll_to_events(voice_roll, threshold=0.3)

            # Create MusicUnit from events
            if events:
                from structures import MusicUnit, MusicEvent
                units = []
                for pitch, onset, dur, vel in events:
                    start_tick = int(onset * bar_ticks / n_frames)
                    end_tick = start_tick + int(dur * bar_ticks / n_frames)
                    units.append(MusicEvent(
                        pitch=min(127, max(0, pitch)),
                        velocity=min(127, int(vel * 127)),
                        start_tick=min(start_tick, section_len - 1),
                        end_tick=min(end_tick, section_len)
                    ))
                # Pad to section length
                if units and units[-1].end_tick < section_len:
                    units[-1].end_tick = section_len
                from workflows.unitmatrix_composer import _unit_from_events
                mu = _unit_from_events(units, section_len)
            else:
                from structures import MusicUnit
                mu = MusicUnit(events=[])

            composer.set_unit(v, s_idx, mu)

    return composer
```

## References

- Schmid, P. J. (2010). "Dynamic mode decomposition of numerical and experimental data." *Journal of Fluid Mechanics* 656, 5–28.
- Tu, J. H., Rowley, C. W., Luchtenburg, D. M., Brunton, S. L. & Kutz, J. N. (2014). "On Dynamic Mode Decomposition: Theory and Applications." *Journal of Computational Dynamics* 1(2), 391–421. arXiv:1312.0041.
- Brunton, S. L. & Kutz, J. N. (2019). *Data-Driven Science and Engineering: Machine Learning, Dynamical Systems, and Control.* Cambridge University Press.
- Rowley, C. W., Mezić, I., Bagheri, S., Schlatter, P. & Henningson, D. S. (2009). "Spectral analysis of nonlinear flows." *Journal of Fluid Mechanics* 641, 85–113.
- Kutz, J. N., Brunton, S. L., Brunton, B. W. & Proctor, J. L. (2016). *Dynamic Mode Decomposition: Data-Driven Modeling of Complex Systems.* SIAM.
- Schmid, P. J. & Sesterhenn, J. (2008). "Dynamic mode decomposition of numerical and experimental data." *Bulletin of the American Physical Society* 53(15).
- Jovanović, M. R., Schmid, P. J. & Nichols, J. W. (2014). "Sparsity-promoting dynamic mode decomposition." *Physics of Fluids* 26, 024103.
- Gavish, M. & Donoho, D. L. (2014). "The optimal hard threshold for singular values." *IEEE Transactions on Information Theory* 60(8), 5040–5053.
