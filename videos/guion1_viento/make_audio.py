#!/usr/bin/env python3
"""
Synthesizes a 60.0s editorial soundscape + synced Foley SFX for:
PreVuelo Drone — Guion 1: "El Improvisado vs. El Planificado" (Viento y Deriva)
Exact 48 kHz stereo WAV, mastered to approx -14 LUFS using numpy + ffmpeg.
Pure deterministic generation (seeded RNG).
"""
import os
import subprocess
import wave
import numpy as np

SR = 48000
DUR = 60.0
N = int(SR * DUR)
t = np.arange(N, dtype=np.float64) / SR
rng = np.random.default_rng(20261218)

left = np.zeros(N, dtype=np.float64)
right = np.zeros(N, dtype=np.float64)


def add_stereo(sig, start_s, gain=1.0, pan=0.0):
    """Mix a mono signal at start_s with constant-power pan (-1..+1)."""
    idx = int(start_s * SR)
    if idx >= N:
        return
    end = min(N, idx + len(sig))
    chunk = sig[: end - idx]
    theta = (pan + 1.0) * 0.25 * np.pi
    left[idx:end] += chunk * gain * np.cos(theta)
    right[idx:end] += chunk * gain * np.sin(theta)


def biquad_lowpass(x, cutoff_hz, sr=SR):
    """Fast vectorized one-pole/two-pass lowpass using FFT for clean offline sound."""
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    spec = np.fft.rfft(x)
    h = 1.0 / (1.0 + (freqs / cutoff_hz) ** 4)
    return np.fft.irfft(spec * h, n=len(x))


def biquad_bandpass(x, low_hz, high_hz, sr=SR):
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    spec = np.fft.rfft(x)
    hp = (freqs / low_hz) ** 2 / (1.0 + (freqs / low_hz) ** 2)
    lp = 1.0 / (1.0 + (freqs / high_hz) ** 4)
    return np.fft.irfft(spec * hp * lp, n=len(x))


# ---------------------------------------------------------------------------
# 1. Campo wind bed (filtered noise with gust modulation synced to scenes)
# ---------------------------------------------------------------------------
white_l = rng.standard_normal(N)
white_r = rng.standard_normal(N)
wind_raw_l = biquad_bandpass(white_l, 160, 620)
wind_raw_r = biquad_bandpass(white_r, 180, 680)
wind_whistle_l = biquad_bandpass(rng.standard_normal(N), 550, 1450)
wind_whistle_r = biquad_bandpass(rng.standard_normal(N), 580, 1520)

# Gust amplitude envelope across 60s
env_pts_t = [0, 0.5, 4.8, 5.2, 12.5, 13.5, 19.5, 20.5, 24.0, 27.5, 28.2, 32.3, 33.0, 36.8, 37.5, 44.5, 50.0, 54.5, 59.0, 60.0]
env_pts_v = [0.28, 0.72, 0.65, 0.85, 0.78, 0.22, 0.20, 0.45, 0.90, 0.72, 0.82, 0.75, 0.26, 0.22, 0.30, 0.16, 0.12, 0.10, 0.08, 0.0]
wind_env = np.interp(t, env_pts_t, env_pts_v)
# Slow organic gust wobble
gust = 0.78 + 0.22 * np.sin(2 * np.pi * 0.37 * t + 0.4) * np.cos(2 * np.pi * 0.19 * t)
wind_gain = wind_env * gust

left += (wind_raw_l * 0.32 + wind_whistle_l * 0.08) * wind_gain
right += (wind_raw_r * 0.32 + wind_whistle_r * 0.08) * wind_gain


# ---------------------------------------------------------------------------
# 2. Minimal editorial 120 BPM pulse (beat = 0.5s, warm plucked bass + dry tick)
# ---------------------------------------------------------------------------
def make_kick(dur=0.18, f0=118.0, f1=44.0):
    nt = np.arange(int(SR * dur)) / SR
    phase = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (nt / dur)) / SR
    env = np.exp(-nt * 22.0) * (1.0 - np.exp(-nt * 450.0))
    return np.sin(phase) * env


def make_tick(dur=0.045, fc=1900.0):
    nt = np.arange(int(SR * dur)) / SR
    nz = rng.standard_normal(len(nt))
    env = np.exp(-nt * 130.0)
    sig = biquad_bandpass(nz, fc * 0.65, fc * 1.45) * env
    return sig / (np.max(np.abs(sig)) + 1e-9)


def make_bass_note(freq, dur=0.45):
    nt = np.arange(int(SR * dur)) / SR
    env = (1.0 - np.exp(-nt * 80.0)) * np.exp(-nt * 4.8)
    s = np.sin(2 * np.pi * freq * nt) + 0.30 * np.sin(4 * np.pi * freq * nt)
    return biquad_lowpass(s, 520) * env


def make_pad_chord(freqs, dur=4.0):
    nt = np.arange(int(SR * dur)) / SR
    fade_in = np.clip(nt / 0.35, 0.0, 1.0)
    fade_out = np.clip((dur - nt) / 0.45, 0.0, 1.0)
    env = fade_in * fade_out
    s = np.zeros_like(nt)
    for f in freqs:
        s += np.sin(2 * np.pi * f * nt) + 0.18 * np.sin(2 * np.pi * (f * 2.001) * nt)
    return (s / len(freqs)) * env


kick = make_kick()
tick_hi = make_tick(0.04, 2400.0)
tick_lo = make_tick(0.05, 1300.0)

# Harmonic progression: tense D minor (0..32.5s) -> focused G/A sus (32.5..37s) -> warm D major (37..60s)
chords = [
    (0.0, 5.0, [146.83, 220.00, 261.63]),    # Dm7
    (5.0, 8.0, [146.83, 174.61, 220.00]),    # Dm
    (13.0, 7.0, [130.81, 196.00, 246.94]),   # Cmaj7
    (20.0, 8.0, [116.54, 174.61, 220.00]),   # Bbmaj7 (tension!)
    (28.0, 4.5, [110.00, 164.81, 220.00]),   # Asus/Am
    (32.5, 4.5, [146.83, 220.00, 293.66]),   # D5 resolve
    (37.0, 7.5, [146.83, 185.00, 220.00]),   # D major (calm plan!)
    (44.5, 5.5, [164.81, 220.00, 277.18]),   # A/E bright
    (50.0, 4.5, [196.00, 246.94, 293.66]),   # G major
    (54.5, 5.5, [146.83, 185.00, 220.00, 293.66]),  # D major final
]
for cs, cd, cf in chords:
    pad = make_pad_chord(cf, cd)
    add_stereo(pad, cs, gain=0.11, pan=0.0)

# Beat grid (120 BPM = 0.5s)
for i in range(120):
    bt = i * 0.5
    if bt >= 58.8:
        break
    # Pause beat during the dramatic stamp hold (23.7..24.6) and slight drop before CTA (54.0..54.5)
    if 23.7 <= bt <= 24.6:
        continue
    if 54.0 <= bt <= 54.4:
        continue

    in_bar = i % 4
    # Softer intro, slightly driving conflict, open confident resolution
    if bt < 5.0:
        if in_bar in (0, 2):
            add_stereo(kick, bt, gain=0.16, pan=0.0)
        add_stereo(tick_hi if in_bar % 2 == 1 else tick_lo, bt, gain=0.06, pan=0.12 if in_bar % 2 else -0.12)
    elif bt < 28.0:
        if in_bar in (0, 2):
            add_stereo(kick, bt, gain=0.20, pan=0.0)
        add_stereo(tick_hi if in_bar in (1, 3) else tick_lo, bt, gain=0.07, pan=0.15 if in_bar % 2 else -0.15)
        if in_bar == 0:
            freq = 73.42 if bt < 13.0 else (65.41 if bt < 20.0 else 58.27)
            add_stereo(make_bass_note(freq), bt, gain=0.19, pan=0.0)
    elif bt < 54.0:
        if in_bar in (0, 2):
            add_stereo(kick, bt, gain=0.18, pan=0.0)
        add_stereo(tick_hi if in_bar in (1, 3) else tick_lo, bt, gain=0.065, pan=0.18 if in_bar % 2 else -0.18)
        if in_bar in (0, 3):
            freq = 73.42 if (bt < 32.5 or bt >= 37.0) else 82.41
            if bt >= 44.5 and bt < 50.0:
                freq = 82.41
            elif bt >= 50.0:
                freq = 98.00
            add_stereo(make_bass_note(freq, 0.36), bt, gain=0.16, pan=0.0)
    else:
        if in_bar == 0:
            add_stereo(kick, bt, gain=0.18, pan=0.0)
            add_stereo(make_bass_note(73.42, 0.9), bt, gain=0.16, pan=0.0)


# ---------------------------------------------------------------------------
# 3. Tactile Foley SFX (rubber stamp, paper slide, slider ratchet, drone hum)
# ---------------------------------------------------------------------------
def make_stamp_thud(heavy=True):
    dur = 0.28
    nt = np.arange(int(SR * dur)) / SR
    f0 = 135.0 if heavy else 165.0
    body = np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-nt * 12.0)) / SR) * np.exp(-nt * 16.0)
    snap = biquad_bandpass(rng.standard_normal(len(nt)), 900, 3200) * np.exp(-nt * 68.0)
    return body * 0.78 + snap * 0.48


def make_paper_slide(dur=0.22):
    nt = np.arange(int(SR * dur)) / SR
    env = np.sin(np.pi * nt / dur) ** 1.4
    nz = biquad_bandpass(rng.standard_normal(len(nt)), 1100, 4200)
    nz = nz / (np.max(np.abs(nz)) + 1e-9)
    return nz * env


def make_slider_click(pitch=1.0):
    dur = 0.032
    nt = np.arange(int(SR * dur)) / SR
    tone = np.sin(2 * np.pi * 1200.0 * pitch * nt) * np.exp(-nt * 190.0)
    click = biquad_bandpass(rng.standard_normal(len(nt)), 1600, 4800) * np.exp(-nt * 220.0)
    return tone * 0.32 + click * 0.42


def make_chime_ok():
    dur = 0.65
    nt = np.arange(int(SR * dur)) / SR
    env = (1.0 - np.exp(-nt * 220.0)) * np.exp(-nt * 5.5)
    s = 0.6 * np.sin(2 * np.pi * 587.33 * nt) + 0.4 * np.sin(2 * np.pi * 880.0 * nt)
    return s * env


def make_drone_hum(dur=4.2):
    nt = np.arange(int(SR * dur)) / SR
    env = np.clip(nt / 0.45, 0, 1) * np.clip((dur - nt) / 0.55, 0, 1)
    # Soft coaxial ag-drone harmonic buzz around 112 Hz + slight wobble
    f_mod = 112.0 + 4.0 * np.sin(2 * np.pi * 0.9 * nt)
    ph = 2 * np.pi * np.cumsum(f_mod) / SR
    s = 0.55 * np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    s += 0.08 * biquad_bandpass(rng.standard_normal(len(nt)), 280, 900)
    return s * env


# Stamp slams synced to timeline
add_stereo(make_stamp_thud(heavy=False), 0.35, gain=0.45, pan=0.05)   # VIENTO 9 M/S poster stamp
add_stereo(make_stamp_thud(heavy=True), 24.00, gain=0.72, pan=0.0)    # NO APLICAR slam!
add_stereo(make_stamp_thud(heavy=False), 32.50, gain=0.38, pan=0.0)   # Switch to 400um physics
add_stereo(make_stamp_thud(heavy=True), 39.85, gain=0.58, pan=0.0)    # APLICAR stamp!
add_stereo(make_chime_ok(), 39.88, gain=0.14, pan=0.0)                # subtle confirmation tone
add_stereo(make_stamp_thud(heavy=True), 55.00, gain=0.60, pan=0.0)    # 15 DÍAS GRATIS final stamp
add_stereo(make_chime_ok(), 55.04, gain=0.16, pan=0.0)

# Scene paper slides
for st in [5.0, 13.0, 20.0, 28.0, 37.0, 44.5, 50.0, 54.5]:
    add_stereo(make_paper_slide(0.24), st - 0.05, gain=0.14, pan=-0.12)

# Wind slider ticks (4 -> 9 m/s between 20.8s and 23.6s)
for k, ts in enumerate(np.linspace(20.85, 23.55, 6)):
    add_stereo(make_slider_click(pitch=0.85 + k * 0.08), ts, gain=0.28, pan=0.10)

# Wind slider ticks (9 -> 5 m/s between 37.7s and 39.4s)
for k, ts in enumerate(np.linspace(37.75, 39.35, 5)):
    add_stereo(make_slider_click(pitch=1.25 - k * 0.08), ts, gain=0.25, pan=0.10)

# Drone pass hum during KML map sweep (45.0..49.2s)
add_stereo(make_drone_hum(4.2), 45.0, gain=0.13, pan=0.0)

# Soft master fade out last 0.8s
fade_len = int(0.8 * SR)
fade_curve = np.linspace(1.0, 0.0, fade_len)
left[-fade_len:] *= fade_curve
right[-fade_len:] *= fade_curve

# Normalize safely before loudness pass
peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
left = (left / peak) * 0.85
right = (right / peak) * 0.85

out_dir = "/home/lucio/datos/Drone/videos/guion1_viento/assets/audio"
os.makedirs(out_dir, exist_ok=True)
raw_wav = os.path.join(out_dir, "mix_raw.wav")
final_wav = os.path.join(out_dir, "mix_60s.wav")

interleaved = np.empty(N * 2, dtype=np.int16)
interleaved[0::2] = np.clip(left * 32767.0, -32768, 32767).astype(np.int16)
interleaved[1::2] = np.clip(right * 32767.0, -32768, 32767).astype(np.int16)

with wave.open(raw_wav, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(interleaved.tobytes())

# Loudness normalize to -14 LUFS / -1.5 dBTP with ffmpeg
cmd = [
    "ffmpeg", "-y", "-i", raw_wav,
    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
    "-ar", str(SR), "-ac", "2",
    final_wav,
]
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.remove(raw_wav)
print(f"Wrote {final_wav} ({DUR:.1f}s @ {SR}Hz)")
