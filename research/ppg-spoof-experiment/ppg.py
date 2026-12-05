"""Window-level signal processing and simulation for the BIDMC experiment."""

import numpy as np
import neurokit2 as nk
from scipy import signal


SOURCE_HZ = 125
HZ = 100
SECONDS = 60
CUE_HZ = 4
MIN_PEAKS = 26
MIN_COVERAGE_SECONDS = 54
MAX_IBI_SECONDS = 2
FEATURES = (
    "Mean pulse rate (bpm)",
    "SDNN (ms)",
    "RMSSD (ms)",
    "Poincaré SD1 (ms)",
    "Poincaré SD2 (ms)",
    "Poincaré SD1/SD2",
    "Sample entropy",
    "DFA alpha1",
    "Template correlation variance",
    "RIAV relative RMS",
    "RIFV relative RMS",
    "RIIV relative RMS",
    "Mean respiratory coherence",
    "Residual flatness",
)

PULSE_FILTER = signal.butter(2, [0.45, 8], fs=HZ, btype="bandpass", output="sos")
LOWPASS = signal.butter(2, 8, fs=HZ, output="sos")
RESP_BAND = (0.10, 0.50)
RESP_FILTER = signal.butter(2, RESP_BAND, fs=CUE_HZ, btype="bandpass", output="sos")
CUE_TIME = np.arange(SECONDS * CUE_HZ) / CUE_HZ


def resample_recording(values):
    """Apply the same anti-aliasing path to all classes."""
    return signal.resample_poly(values, 4, 5, padtype="line")


def detect_peaks(values):
    """Return one peak per candidate pulse or None for an unusable window."""
    if not np.isfinite(values).all():
        return None
    filtered = signal.sosfiltfilt(PULSE_FILTER, values)
    span = np.diff(np.percentile(filtered, [10, 90]))[0]
    if span <= np.finfo(float).eps:
        return None
    peaks, _ = signal.find_peaks(filtered, distance=0.30 * HZ, prominence=0.32 * span)
    peaks = peaks[(peaks >= HZ // 4) & (peaks < len(values) - HZ // 4)]
    if len(peaks) < MIN_PEAKS or peaks[-1] - peaks[0] < MIN_COVERAGE_SECONDS * HZ:
        return None
    if np.any(np.diff(peaks) > MAX_IBI_SECONDS * HZ):
        return None
    return peaks


def sample_entropy(ibi):
    # Count distinct template pairs from the same start indices at m=2 and m=3.
    blocks = np.lib.stride_tricks.sliding_window_view(ibi, 3)
    tolerance = 0.2 * np.std(ibi, ddof=1)
    first, second = np.triu_indices(len(blocks), k=1)
    delta = np.abs(blocks[first] - blocks[second])
    matching_two = np.max(delta[:, :2], axis=1) <= tolerance
    matching_three = np.count_nonzero(matching_two & (delta[:, 2] <= tolerance))
    if matching_three == 0:
        return np.nan
    return -np.log(matching_three / np.count_nonzero(matching_two))


def dfa_alpha1(ibi):
    if np.ptp(ibi) <= 1e-12:
        return np.nan
    profile = np.cumsum(ibi - np.mean(ibi))
    scales = np.arange(4, 17)
    fluctuations = []
    for scale in scales:
        count = len(profile) // scale
        forward = profile[:count * scale].reshape(count, scale)
        backward = profile[-count * scale:].reshape(count, scale)
        blocks = np.vstack((forward, backward))
        time = np.arange(scale) - (scale - 1) / 2
        slope = (blocks @ time) / (time @ time)
        residual = blocks - blocks.mean(axis=1, keepdims=True) - slope[:, None] * time
        fluctuations.append(np.sqrt(np.mean(residual**2)))
    if min(fluctuations) <= 1e-12:
        return np.nan
    return np.polyfit(np.log(scales), np.log(fluctuations), 1)[0]


def morph_and_resp(ppg, peaks, ibi):
    # Phase-normalize beats around the detected peak and build a leave-one-out template.
    smooth = signal.sosfiltfilt(LOWPASS, ppg)
    edges = (peaks[:-1] + peaks[1:]) // 2
    grid = np.linspace(0, 1, 16, endpoint=False)
    starts = edges[:-1, None]
    ends = edges[1:, None]
    centers = peaks[1:-1, None]
    phase = np.concatenate((starts + (centers - starts) * grid,
                            centers + (ends - centers) * grid), axis=1)
    beats = np.interp(phase, np.arange(len(ppg)), smooth)
    beats -= beats.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(beats, axis=1)
    beats = beats[norms > 1e-12] / norms[norms > 1e-12, None]
    if len(beats) >= 3:
        templates = beats.sum(axis=0) - beats
        norms = np.linalg.norm(templates, axis=1)
        valid = norms > 1e-12
        corr = np.sum(beats[valid] * templates[valid], axis=1) / norms[valid]
        morph = np.var(np.clip(corr, -1, 1), ddof=1) if len(corr) >= 2 else np.nan
    else:
        morph = np.nan

    troughs = np.array([smooth[left:right].min() for left, right in zip(peaks, peaks[1:])])
    intensity = smooth[peaks[1:]]
    amplitude = intensity - troughs
    peak_time = peaks / HZ
    midpoints = (peak_time[1:] + peak_time[:-1]) / 2
    pulse_rate = 60 / ibi
    scale = np.median(amplitude)
    if scale <= 1e-12:
        return morph, np.nan, np.nan, np.nan, np.nan
    channels = (
        np.interp(CUE_TIME, peak_time[1:], amplitude) / scale,
        np.interp(CUE_TIME, midpoints, pulse_rate) / np.median(pulse_rate),
        np.interp(CUE_TIME, peak_time[1:], intensity - np.median(intensity)) / scale,
    )
    resp = signal.sosfiltfilt(RESP_FILTER, np.asarray(channels), axis=1)[:, 8:-8]
    rms = np.sqrt(np.mean(resp**2, axis=1))
    coherence = []
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if min(rms[i], rms[j]) <= 1e-10:
            continue
        with np.errstate(divide="ignore", invalid="ignore"):
            freq, values = signal.coherence(resp[i], resp[j], fs=CUE_HZ, nperseg=64)
        band = (freq >= RESP_BAND[0]) & (freq <= RESP_BAND[1])
        values = values[band]
        if np.isfinite(values).all():
            coherence.append(np.mean(values))
    mutual = np.mean(coherence) if len(coherence) == 3 else np.nan
    return morph, *rms, mutual


def extract_features(ppg, peaks):
    ibi = np.diff(peaks) / HZ
    ibi_ms = ibi * 1000
    differences = np.diff(ibi_ms)
    sd1 = np.std(differences, ddof=1) / np.sqrt(2)
    sd2 = np.std(ibi_ms[1:] + ibi_ms[:-1], ddof=1) / np.sqrt(2)
    residual = ppg - signal.sosfiltfilt(LOWPASS, ppg)
    freq, psd = signal.welch(residual, fs=HZ, nperseg=256)
    band = psd[(freq >= 10) & (freq <= 35)]
    mean_power = np.mean(band)
    if mean_power > 0:
        flatness = np.exp(np.mean(np.log(np.maximum(band, np.finfo(float).tiny)))) / mean_power
        flatness = np.clip(flatness, 0, 1)
    else:
        flatness = np.nan
    return np.array((
        60 / np.mean(ibi), np.std(ibi_ms, ddof=1), np.sqrt(np.mean(differences**2)),
        sd1, sd2, sd1 / sd2 if sd2 > 0 else np.nan, sample_entropy(ibi_ms), dfa_alpha1(ibi),
        *morph_and_resp(ppg, peaks, ibi), flatness,
    ))


def fixed_template(intervals, noise, rng):
    # Place identical pulses at scheduled centers, preserving interval order and duration.
    cycles = int(np.ceil((SECONDS + 4) / np.sum(intervals))) + 1
    centers = np.cumsum(np.tile(intervals, cycles)) - rng.uniform(0, intervals[0])
    centers = np.rint(centers * SOURCE_HZ).astype(int)
    impulses = np.zeros(SECONDS * SOURCE_HZ + SOURCE_HZ)
    centers = centers[centers < len(impulses)]
    impulses[centers] = 1
    offsets = np.arange(-50, 51) / SOURCE_HZ
    template = np.exp(-0.5 * (offsets / 0.040)**2)
    template += 0.27 * np.exp(-0.5 * ((offsets - 0.155) / 0.057)**2)
    clean = np.convolve(impulses, template, mode="same")[:SECONDS * SOURCE_HZ]
    return resample_recording(clean + rng.normal(0, noise, len(clean)))


def parametric_ppg(bpm, rng):
    # Inject 50 Hz noise upstream, then apply anti-aliasing before going to 100 Hz.
    oversampling = 8
    max_modulation = min(0.32, 1 - 0.30 * bpm / 60)
    values = nk.ppg_simulate(
        duration=SECONDS, sampling_rate=SOURCE_HZ * oversampling, heart_rate=bpm,
        frequency_modulation=rng.uniform(0.06, max_modulation), ibi_randomness=rng.uniform(0.02, 0.10),
        motion_amplitude=rng.uniform(0.03, 0.25), powerline_amplitude=rng.uniform(0.015, 0.12),
        random_state=int(rng.integers(2**31)),
    )
    return resample_recording(signal.resample_poly(values, 1, oversampling, padtype="line"))


def pulse_trace(peaks):
    ibi = np.diff(peaks) / HZ
    midpoints = (peaks[1:] + peaks[:-1]) / (2 * HZ)
    return signal.sosfiltfilt(RESP_FILTER, np.interp(CUE_TIME, midpoints, 60 / ibi))


def respiration_trace(recording):
    if not np.isfinite(recording).all():
        return None
    downsampled = signal.resample_poly(recording, CUE_HZ, HZ, padtype="line")
    return signal.sosfiltfilt(RESP_FILTER, downsampled)


def random_cue(rng):
    knots = np.r_[0, np.cumsum(rng.uniform(7, 12, SECONDS // 7 + 1))]
    rate = np.interp(CUE_TIME, knots, rng.uniform(0.14, 0.38, len(knots)))
    phase = rng.uniform(0, 2 * np.pi) + 2 * np.pi * np.cumsum(rate) / CUE_HZ
    return signal.sosfiltfilt(RESP_FILTER, np.sin(phase))


def lag_score(pulse, cue):
    if cue is None:
        return np.nan
    # Use the same HR samples at every lag, with no wraparound or extrapolation.
    samples = np.arange(6 * CUE_HZ, (SECONDS - 2) * CUE_HZ)
    pulse = pulse[samples] - np.mean(pulse[samples])
    cues = cue[samples - np.arange(4 * CUE_HZ + 1)[:, None]]
    cues -= cues.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(pulse) * np.linalg.norm(cues, axis=1)
    if min(norms) <= 1e-10:
        return np.nan
    return np.clip(np.max(np.abs(cues @ pulse / norms)), 0, 1)
