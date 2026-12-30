#!/usr/bin/env python3
"""Generate 5 additional original stereo OPL4 arcade BGM tracks for Stages 1-5..1-8 + Final Alien Core Boss!
Run with conda python3 (numpy) + ffmpeg libvorbis.
"""
import os
import subprocess
import tempfile
import wave
import numpy as np

SR = 44100
OUT_DIR = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/bgm"
os.makedirs(OUT_DIR, exist_ok=True)


def m2f(midi):
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def fm_brass(t, freq, dur):
    env = np.minimum(1.0, t / 0.012) * np.exp(-t / max(0.18, dur * 1.4))
    mod = 2.6 * np.sin(2.0 * np.pi * freq * 2.0 * t) * np.exp(-t * 5.0)
    sig = np.sin(2.0 * np.pi * freq * t + mod) + 0.35 * np.sin(2.0 * np.pi * freq * 0.5 * t)
    return sig * env


def fm_bass(t, freq, dur):
    env = np.minimum(1.0, t / 0.005) * np.exp(-t / max(0.09, dur * 0.75))
    mod = 3.2 * np.sin(2.0 * np.pi * freq * 1.0 * t) * np.exp(-t * 14.0)
    return np.sin(2.0 * np.pi * freq * t + mod) * env


def fm_lead(t, freq, dur):
    env = np.minimum(1.0, t / 0.008) * np.exp(-t / max(0.14, dur * 1.1))
    mod = 1.9 * np.sin(2.0 * np.pi * freq * 3.0 * t) * np.exp(-t * 6.0)
    vib = 1.0 + 0.004 * np.sin(2.0 * np.pi * 6.2 * t)
    return np.sin(2.0 * np.pi * freq * vib * t + mod) * env


def synth_track(name, bpm, root_midi, lead_pat, bass_pat, chord_roots, bars=8):
    step_s = 60.0 / bpm / 4.0  # 16th note
    total_steps = bars * 16
    n_samples = int(round(total_steps * step_s * SR))
    L = np.zeros(n_samples, dtype=np.float64)
    R = np.zeros(n_samples, dtype=np.float64)
    rng = np.random.default_rng(abs(hash(name)) % (2**31))

    for s in range(total_steps):
        i0 = int(round(s * step_s * SR))
        # Kick on 0, 4, 8, 12 (+ syncopation)
        if s % 4 == 0 or s % 16 == 10:
            kn = min(int(0.12 * SR), n_samples - i0)
            kt = np.arange(kn) / SR
            kf = 145.0 * np.exp(-kt * 26.0) + 46.0
            k_sig = np.sin(2.0 * np.pi * np.cumsum(kf) / SR) * np.exp(-kt * 16.0) * 0.42
            L[i0:i0 + kn] += k_sig
            R[i0:i0 + kn] += k_sig
        # Crisp arcade snare on 4, 12
        if s % 8 == 4:
            sn = min(int(0.10 * SR), n_samples - i0)
            st = np.arange(sn) / SR
            noise = rng.uniform(-1.0, 1.0, sn)
            s_sig = (noise * 0.65 + np.sin(2.0 * np.pi * 195.0 * st) * 0.35) * np.exp(-st * 22.0) * 0.28
            L[i0:i0 + sn] += s_sig * 0.92
            R[i0:i0 + sn] += s_sig * 1.08
        # Driving 16th hi-hat
        hn = min(int(0.032 * SR), n_samples - i0)
        ht = np.arange(hn) / SR
        h_amp = 0.09 if (s % 2 == 0) else 0.045
        h_sig = rng.uniform(-1.0, 1.0, hn) * np.exp(-ht * 65.0) * h_amp
        L[i0:i0 + hn] += h_sig * 1.15
        R[i0:i0 + hn] += h_sig * 0.85

        # Bassline
        b_off = bass_pat[s % len(bass_pat)]
        if b_off is not None:
            bn = min(int(step_s * 1.5 * SR), n_samples - i0)
            bt = np.arange(bn) / SR
            bs = fm_bass(bt, m2f(root_midi - 12 + b_off), step_s) * 0.30
            L[i0:i0 + bn] += bs
            R[i0:i0 + bn] += bs

        # FM Brass power-chord stab every bar
        if s % 8 == 0:
            bar_i = (s // 16) % len(chord_roots)
            cr = root_midi + chord_roots[bar_i]
            cn = min(int(step_s * 6.5 * SR), n_samples - i0)
            ct = np.arange(cn) / SR
            c_sig = (fm_brass(ct, m2f(cr), step_s * 5) + 0.75 * fm_brass(ct, m2f(cr + 7), step_s * 5)) * 0.14
            L[i0:i0 + cn] += c_sig * 0.82
            R[i0:i0 + cn] += c_sig * 1.18

        # Heroic FM Lead Melody
        l_off = lead_pat[s % len(lead_pat)]
        if l_off is not None:
            ln = min(int(step_s * 2.2 * SR), n_samples - i0)
            lt = np.arange(ln) / SR
            ls = fm_lead(lt, m2f(root_midi + 12 + l_off), step_s * 1.8) * 0.24
            L[i0:i0 + ln] += ls * 1.14
            R[i0:i0 + ln] += ls * 0.86

    stereo = np.stack([L, R], axis=1)
    peak = max(1e-6, np.max(np.abs(stereo)))
    stereo = np.tanh(stereo / peak * 1.15) * 0.86
    pcm = (stereo * 32767.0).astype(np.int16)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_p = tf.name
    with wave.open(wav_p, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    ogg_p = os.path.join(OUT_DIR, f"{name}.ogg")
    subprocess.run(["ffmpeg", "-y", "-i", wav_p, "-c:a", "libvorbis", "-q:a", "5", ogg_p, "-loglevel", "error"], check=True)
    os.remove(wav_p)
    print(f"Synthesized {ogg_p} ({n_samples/SR:.2f}s, {os.path.getsize(ogg_p)//1024} KB)")


synth_track("bgm_stage5", 156, 57,
            [0, None, 3, 5, 7, None, 10, 7, 5, None, 3, 2, 0, None, -2, 0,
             7, None, 10, 12, 10, None, 7, 5, 3, None, 5, 7, 5, None, 3, 2],
            [0, 0, 12, 0, 0, 12, 0, 10, 8, 8, 20, 8, 7, 7, 19, 7],
            [0, -2, -4, -5], bars=8)

synth_track("bgm_stage6", 160, 59,
            [0, 2, 3, 7, 10, None, 7, 5, 3, 2, 0, -2, 0, None, 3, 5,
             7, 10, 12, 10, 7, None, 5, 3, 5, 7, 10, 12, 14, None, 12, 10],
            [0, 12, 0, 12, 3, 15, 3, 15, 5, 17, 5, 17, 7, 19, 5, 17],
            [0, 3, 5, 7], bars=8)

synth_track("bgm_stage7", 152, 61,
            [0, None, 0, 1, 3, None, 7, 6, 3, None, 1, 0, -1, None, 0, None,
             7, None, 6, 7, 10, None, 7, 6, 3, None, 6, 3, 1, None, 0, -1],
            [0, 0, 0, 12, 0, 0, 1, 13, 3, 3, 3, 15, -1, -1, 0, 12],
            [0, 1, 3, -1], bars=8)

synth_track("bgm_stage8", 168, 62,
            [0, 7, 10, 12, 14, None, 12, 10, 7, 10, 12, 15, 14, None, 12, 10,
             12, 14, 15, 17, 19, None, 17, 15, 14, 12, 10, 7, 10, 12, 14, None],
            [0, 12, 0, 12, -2, 10, -2, 10, -4, 8, -4, 8, -5, 7, -2, 10],
            [0, -2, -4, -5], bars=8)

synth_track("bgm_final_boss", 176, 56,
            [0, 1, 4, 7, 6, 7, 12, 11, 7, 6, 4, 1, 0, 4, 7, 12,
             13, 12, 11, 7, 6, 4, 6, 7, 12, 13, 16, 13, 12, 11, 7, 6],
            [0, 0, 12, 1, 0, 0, 12, 6, 0, 0, 12, 7, 1, 1, 13, 7],
            [0, 1, 6, 7], bars=4)
