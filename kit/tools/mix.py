#!/usr/bin/env python3
"""Gated-RMS level-locked stem mixer: python3 mix.py <voice> <music> <sfx> [--out mix_raw.wav]

Locks music to 50% of the voice's gated RMS (-6.0 dB) and SFX to 50% gated RMS
with peaks capped at 0.7x the voice peak. Writes 48 kHz stereo 16-bit mix_raw.wav.
"""
import argparse
import os
import subprocess
import tempfile
import wave
import numpy as np

SR = 48000


def load_audio(path: str) -> np.ndarray:
    """Decode any audio file via ffmpeg to 48 kHz stereo float32 in [-1, 1]."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(SR), "-ac", "2", "-sample_fmt", "s16", tmp_path],
            check=True,
        )
        with wave.open(tmp_path, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        return data.reshape(-1, 2)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def gated_rms(audio: np.ndarray, gate_db: float = -35.0, frame_ms: int = 20) -> float:
    """Compute RMS over active frames above gate_db relative to peak."""
    mono = audio.mean(axis=1)
    peak = float(np.max(np.abs(mono)))
    if peak < 1e-7:
        return 0.0
    hop = max(1, int(SR * frame_ms / 1000))
    n_frames = len(mono) // hop
    if n_frames == 0:
        return float(np.sqrt(np.mean(mono ** 2)))
    frames = mono[: n_frames * hop].reshape(n_frames, hop)
    frame_rms = np.sqrt(np.mean(frames ** 2, axis=1))
    thresh = peak * (10.0 ** (gate_db / 20.0))
    active = frame_rms[frame_rms >= thresh]
    if len(active) == 0:
        return float(np.sqrt(np.mean(mono ** 2)))
    return float(np.sqrt(np.mean(active ** 2)))


def fit_length(audio: np.ndarray, n: int) -> np.ndarray:
    if len(audio) >= n:
        return audio[:n]
    out = np.zeros((n, 2), dtype=np.float32)
    out[: len(audio)] = audio
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Gated-RMS stem mixer for ToonFacts")
    ap.add_argument("voice", help="Voiceover audio (mp3/wav)")
    ap.add_argument("music", help="Music stem (wav)")
    ap.add_argument("sfx", help="SFX stem (wav)")
    ap.add_argument("--out", default="mix_raw.wav", help="Output WAV path (default: mix_raw.wav)")
    args = ap.parse_args()

    voice = load_audio(args.voice)
    n = len(voice)
    music = fit_length(load_audio(args.music), n)
    sfx = fit_length(load_audio(args.sfx), n)

    v_rms = gated_rms(voice)
    v_peak = float(np.max(np.abs(voice)))
    if v_rms < 1e-7:
        raise SystemExit("Error: voiceover appears silent")

    # Music at 50% of voice gated RMS (-6.0 dB)
    m_rms = gated_rms(music)
    m_gain = (0.5 * v_rms / m_rms) if m_rms > 1e-7 else 0.0
    music_scaled = music * m_gain

    # SFX at 50% of voice gated RMS, with peaks capped at 0.7x voice peak
    s_rms = gated_rms(sfx)
    s_gain = (0.5 * v_rms / s_rms) if s_rms > 1e-7 else 0.0
    sfx_scaled = sfx * s_gain
    s_peak = float(np.max(np.abs(sfx_scaled)))
    s_cap = 0.7 * v_peak
    if s_peak > s_cap and s_peak > 1e-7:
        sfx_scaled = np.clip(sfx_scaled, -s_cap, s_cap)

    mixed = voice + music_scaled + sfx_scaled
    # Soft peak limiter at 0.98 (-0.18 dBFS) to prevent clipping before finish.sh loudnorm
    peak = float(np.max(np.abs(mixed)))
    if peak > 0.98:
        mixed = np.tanh(mixed / peak * 1.5) / np.tanh(1.5) * 0.98

    pcm = np.clip(mixed * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(args.out, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    m_actual_rms = gated_rms(music_scaled)
    db_diff = 20.0 * np.log10(m_actual_rms / v_rms) if m_actual_rms > 1e-7 else -99.0
    print(f"voice gated RMS={v_rms:.4f} peak={v_peak:.4f}")
    print(f"music {db_diff:.1f} dB vs voice (gain={m_gain:.4f})")
    print(f"sfx gain={s_gain:.4f} peak={float(np.max(np.abs(sfx_scaled))):.4f} (cap={s_cap:.4f})")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
