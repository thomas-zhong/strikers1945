#!/usr/bin/env python3
"""Synthesize 6 original Psikyo/OPL4-inspired stereo arcade BGM tracks (.ogg) + warning SFX (.wav).
100% original compositions inspired by measured striker2.mp4 tempos & moods; sample-exact seamless loops."""
import math
import os
import subprocess
import tempfile
import wave
import numpy as np

SR = 44100
BGM_DIR = "strikers1945-godot/assets/bgm"
SFX_DIR = "strikers1945-godot/assets/sfx"
os.makedirs(BGM_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)

NOTE_BASE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4,
             "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}

def note_hz(name: str) -> float:
    if not name or name == "-":
        return 0.0
    if len(name) >= 3 and name[1] in "#b":
        pc, octv = name[:2], int(name[2:])
    else:
        pc, octv = name[0], int(name[1:])
    midi = 12 * (octv + 1) + NOTE_BASE[pc]
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))

def synth_fm_brass(freq: float, dur_s: float, vol: float = 0.24, bright: float = 2.6) -> np.ndarray:
    n = int(round(dur_s * SR))
    if n <= 0 or freq <= 0.0:
        return np.zeros(max(0, n), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    vib = 1.0 + 0.0045 * np.sin(2.0 * np.pi * 6.0 * t) * np.minimum(1.0, t / 0.14)
    phase = 2.0 * np.pi * np.cumsum(freq * vib) / SR
    # OPL4-style FM brass: carrier + 2x/3x harmonic modulator with punchy attack decay
    mod_env = bright * (0.35 + 0.65 * np.exp(-t * 9.0))
    sig = 0.65 * np.sin(phase + mod_env * np.sin(phase * 1.0)) + 0.35 * np.sin(phase * 1.0035 + 0.5 * mod_env * np.sin(phase * 2.0))
    env = np.minimum(1.0, t / 0.012) * np.minimum(1.0, np.maximum(0.0, (dur_s - t) / 0.025))
    return (sig * env * vol).astype(np.float32)

def synth_arp_bell(freq: float, dur_s: float, vol: float = 0.13) -> np.ndarray:
    n = int(round(dur_s * SR))
    if n <= 0 or freq <= 0.0:
        return np.zeros(max(0, n), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    ph = 2.0 * np.pi * freq * t
    mod = 1.8 * np.exp(-t * 16.0) * np.sin(ph * 2.0)
    sig = np.sin(ph + mod)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 11.0)
    return (sig * env * vol).astype(np.float32)

def synth_bass(freq: float, dur_s: float, vol: float = 0.28) -> np.ndarray:
    n = int(round(dur_s * SR))
    if n <= 0 or freq <= 0.0:
        return np.zeros(max(0, n), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    ph = 2.0 * np.pi * freq * t
    # Punchy FM slap/octave arcade bass
    mod = 2.2 * np.exp(-t * 18.0) * np.sin(ph * 2.0)
    sig = 0.72 * np.sin(ph + mod) + 0.28 * np.tanh(1.8 * np.sin(ph))
    env = np.minimum(1.0, t / 0.005) * np.exp(-t * 5.5) * np.minimum(1.0, np.maximum(0.0, (dur_s - t) / 0.015))
    return (sig * env * vol).astype(np.float32)

def synth_kick(vol: float = 0.42) -> np.ndarray:
    n = int(0.14 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 44.0 + 135.0 * np.exp(-t * 36.0)
    ph = 2.0 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-t * 20.0) + 0.25 * np.sin(2.0 * np.pi * 420.0 * t) * np.exp(-t * 95.0)
    return (np.tanh(sig * 1.4) * vol).astype(np.float32)

def synth_snare(rng: np.random.Generator, vol: float = 0.30) -> np.ndarray:
    n = int(0.15 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    noise = rng.uniform(-1.0, 1.0, n).astype(np.float32)
    # Crisp high-mid snap via simple diff + low body
    hp = noise - np.roll(noise, 1) * 0.55
    body = np.sin(2.0 * np.pi * (195.0 - 55.0 * t) * t) * np.exp(-t * 26.0)
    sig = hp * np.exp(-t * 22.0) * 0.75 + body * 0.55
    return (np.tanh(sig * 1.2) * vol).astype(np.float32)

def synth_hat(rng: np.random.Generator, open_hat: bool = False, vol: float = 0.11) -> np.ndarray:
    dur = 0.11 if open_hat else 0.042
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    noise = rng.uniform(-1.0, 1.0, n).astype(np.float32)
    hp = noise - np.roll(noise, 1) * 0.85
    decay = 24.0 if open_hat else 72.0
    return (hp * np.exp(-t * decay) * vol).astype(np.float32)

def add_stereo(buf_l: np.ndarray, buf_r: np.ndarray, sig: np.ndarray, start_idx: int, pan: float = 0.0, wrap: bool = True) -> None:
    """Mix mono signal into stereo buffer with wrap-around for 100% clickless seamless loops."""
    n_total = buf_l.shape[0]
    lg = math.sqrt(0.5 * (1.0 - pan))
    rg = math.sqrt(0.5 * (1.0 + pan))
    n = sig.shape[0]
    end_idx = start_idx + n
    if end_idx <= n_total:
        buf_l[start_idx:end_idx] += sig * lg
        buf_r[start_idx:end_idx] += sig * rg
    elif wrap:
        part1 = n_total - start_idx
        buf_l[start_idx:] += sig[:part1] * lg
        buf_r[start_idx:] += sig[:part1] * rg
        rem = min(n - part1, n_total)
        buf_l[:rem] += sig[part1:part1 + rem] * lg
        buf_r[:rem] += sig[part1:part1 + rem] * rg
    else:
        part1 = max(0, n_total - start_idx)
        if part1 > 0:
            buf_l[start_idx:start_idx + part1] += sig[:part1] * lg
            buf_r[start_idx:start_idx + part1] += sig[:part1] * rg

def render_track(spec: dict) -> None:
    bpm = spec["bpm"]
    step_s = 60.0 / bpm / 4.0  # 16th-note duration
    n_steps = spec["bars"] * 16
    total_samples = int(round(n_steps * step_s * SR))
    wrap = spec.get("loop", True)
    buf_l = np.zeros(total_samples, dtype=np.float32)
    buf_r = np.zeros(total_samples, dtype=np.float32)
    rng = np.random.default_rng(spec["seed"])

    kick = synth_kick(spec.get("kick_vol", 0.42))
    snare = synth_snare(rng, spec.get("snare_vol", 0.30))
    hat_c = synth_hat(rng, False, 0.10)
    hat_o = synth_hat(rng, True, 0.13)

    chords = spec["chords"]       # list of chord note lists, 1 chord per bar (or half-bar)
    lead = spec["lead"]           # list of (step_idx, note_name, len_steps)
    bass_pat = spec["bass_pat"]   # 16-step octave/rest pattern per bar: 0=root, 1=oct, -1=rest, 2=fifth
    drum_style = spec["drum_style"]
    bright = spec.get("bright", 2.6)

    # 1. Drums + Bass + 16th FM Arpeggio per bar
    for bar in range(spec["bars"]):
        chord = chords[bar % len(chords)]
        root_hz = note_hz(chord[0]) * 0.5
        fifth_hz = note_hz(chord[2]) * 0.5
        for st in range(16):
            g_step = bar * 16 + st
            s_idx = int(round(g_step * step_s * SR)) % total_samples

            # Bassline
            bp = bass_pat[st]
            if bp >= 0:
                bf = root_hz * (2.0 if bp == 1 else (1.0 if bp == 0 else fifth_hz / root_hz))
                add_stereo(buf_l, buf_r, synth_bass(bf, step_s * 1.45, 0.27), s_idx, pan=-0.05, wrap=wrap)

            # 16th FM arpeggio shimmer (alternating stereo width)
            if spec.get("use_arp", True):
                anote = chord[st % len(chord)]
                af = note_hz(anote) * (2.0 if (st % 8 >= 4) else 1.0)
                pan_a = -0.45 if (st & 1) == 0 else 0.45
                add_stereo(buf_l, buf_r, synth_arp_bell(af, step_s * 1.15, 0.11), s_idx, pan=pan_a, wrap=wrap)

            # Drums
            if drum_style == "rock":
                if st in (0, 6, 8, 10) or (bar % 4 == 3 and st == 14):
                    add_stereo(buf_l, buf_r, kick, s_idx, 0.0, wrap)
                if st in (4, 12) or (bar % 4 == 3 and st == 15):
                    add_stereo(buf_l, buf_r, snare, s_idx, 0.08, wrap)
                add_stereo(buf_l, buf_r, hat_o if st in (2, 10) else hat_c, s_idx, -0.22, wrap)
            elif drum_style == "march":
                if st in (0, 4, 8, 12):
                    add_stereo(buf_l, buf_r, kick, s_idx, 0.0, wrap)
                if st in (4, 12, 14, 15) or (st == 7 and bar % 2 == 1):
                    add_stereo(buf_l, buf_r, snare, s_idx, 0.06, wrap)
                if st % 2 == 0:
                    add_stereo(buf_l, buf_r, hat_c, s_idx, -0.25, wrap)
            elif drum_style == "boss":
                if st in (0, 2, 6, 8, 10, 14):
                    add_stereo(buf_l, buf_r, kick, s_idx, 0.0, wrap)
                if st in (4, 12) or (bar % 2 == 1 and st in (11, 15)):
                    add_stereo(buf_l, buf_r, snare, s_idx, 0.10, wrap)
                add_stereo(buf_l, buf_r, hat_o if st % 4 == 2 else hat_c, s_idx, -0.28, wrap)
            elif drum_style == "fanfare":
                if st in (0, 8):
                    add_stereo(buf_l, buf_r, kick, s_idx, 0.0, wrap)
                if st in (4, 12, 14):
                    add_stereo(buf_l, buf_r, snare, s_idx, 0.05, wrap)

    # 2. Heroic Lead Melody + Stereo Echo (3/16th delay)
    echo_delay = int(round(3.0 * step_s * SR))
    for st_idx, nname, nlen in lead:
        if st_idx >= n_steps:
            continue
        hz = note_hz(nname)
        sig = synth_fm_brass(hz, nlen * step_s * 0.96, vol=0.25, bright=bright)
        s0 = int(round(st_idx * step_s * SR)) % total_samples
        add_stereo(buf_l, buf_r, sig, s0, pan=0.14, wrap=wrap)
        # Subtle stereo arcade echo
        s_echo = (s0 + echo_delay) % total_samples
        if wrap or (s0 + echo_delay < total_samples):
            add_stereo(buf_l, buf_r, sig * 0.24, s_echo, pan=-0.38, wrap=wrap)

    # Gentle soft-clip mastering to -1.5 dBFS
    peak = max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-5)
    gain = 0.84 / peak
    stereo = np.stack([np.tanh(buf_l * gain * 1.15) * 0.88, np.tanh(buf_r * gain * 1.15) * 0.88], axis=1)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    out_ogg = os.path.join(BGM_DIR, spec["file"])
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_wav = tf.name
    try:
        with wave.open(tmp_wav, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        subprocess.run([
            "ffmpeg", "-y", "-i", tmp_wav, "-c:a", "libvorbis", "-q:a", "5", out_ogg, "-v", "error"
        ], check=True)
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)
    sz = os.path.getsize(out_ogg) / 1024.0
    print(f"Rendered {out_ogg:44s} ({n_steps*step_s:5.2f}s @ {bpm} BPM, {sz:5.1f} KB)")

# ---------------------------------------------------------------------------
# 6 Original Psikyo-Inspired Arcade Tracks (16-bar seamless loops / 4-bar fanfare)
# ---------------------------------------------------------------------------
TRACKS = [
    {
        "file": "bgm_stage1.ogg", "bpm": 154, "bars": 16, "seed": 19451, "drum_style": "rock", "bright": 2.7,
        "chords": [
            ["D3", "F3", "A3"], ["Bb2", "D3", "F3"], ["C3", "E3", "G3"], ["A2", "C#3", "E3"],
            ["D3", "F3", "A3"], ["G2", "Bb2", "D3"], ["C3", "E3", "G3"], ["A2", "E3", "A3"],
            ["F3", "A3", "C4"], ["C3", "E3", "G3"], ["Bb2", "D3", "F3"], ["A2", "C#3", "E3"],
            ["G2", "Bb2", "D3"], ["A2", "C#3", "E3"], ["Bb2", "D3", "F3"], ["A2", "C#3", "E3"],
        ],
        "bass_pat": [0, 1, 0, 1, 0, 1, 2, 1, 0, 1, 0, 1, 2, 1, 0, 1],
        "lead": [
            # Phrase A: Heroic soaring Sky Strike motif (D minor)
            (0,"D5",3),(3,"F5",3),(6,"A5",4),(10,"G5",2),(12,"F5",2),(14,"E5",2),
            (16,"D5",4),(20,"Bb4",2),(22,"D5",2),(24,"F5",4),(28,"E5",4),
            (32,"E5",3),(35,"G5",3),(38,"C6",4),(42,"Bb5",2),(44,"A5",2),(46,"G5",2),
            (48,"A5",6),(54,"G5",2),(56,"F5",4),(60,"E5",4),
            # Phrase B: Driving counter-rise
            (64,"D5",2),(66,"E5",2),(68,"F5",2),(70,"A5",4),(74,"D6",6),
            (80,"Bb5",4),(84,"A5",2),(86,"G5",2),(88,"F5",4),(92,"G5",4),
            (96,"E5",3),(99,"G5",3),(102,"C6",4),(106,"G5",2),(108,"E5",4),
            (112,"A5",8),(120,"A5",2),(122,"G5",2),(124,"F5",2),(126,"E5",2),
            # Phrase C: F Major heroic lift (classic Psikyo Stage 1 chorus!)
            (128,"F5",4),(132,"A5",2),(134,"C6",4),(138,"D6",2),(140,"C6",4),
            (144,"G5",4),(148,"C6",2),(150,"E6",4),(154,"D6",2),(156,"C6",4),
            (160,"Bb5",3),(163,"A5",3),(166,"G5",4),(170,"F5",2),(172,"G5",4),
            (176,"A5",8),(184,"E5",4),(188,"A5",4),
            # Phrase D: Turnaround back to D5 seamlessly
            (192,"G5",3),(195,"Bb5",3),(198,"D6",4),(202,"C6",2),(204,"Bb5",4),
            (208,"A5",3),(211,"G5",3),(214,"F5",4),(218,"E5",2),(220,"D5",4),
            (224,"F5",4),(228,"G5",4),(232,"A5",4),(236,"Bb5",4),
            (240,"A5",6),(246,"G5",2),(248,"F5",4),(252,"E5",4),
        ],
    },
    {
        "file": "bgm_stage2.ogg", "bpm": 158, "bars": 16, "seed": 19452, "drum_style": "rock", "bright": 2.3,
        "chords": [
            ["E3", "G3", "B3"], ["C3", "E3", "G3"], ["D3", "F#3", "A3"], ["B2", "D#3", "F#3"],
            ["E3", "G3", "B3"], ["A2", "C3", "E3"], ["D3", "F#3", "A3"], ["B2", "F#3", "B3"],
            ["G3", "B3", "D4"], ["D3", "F#3", "A3"], ["C3", "E3", "G3"], ["B2", "D#3", "F#3"],
            ["A2", "C3", "E3"], ["B2", "D#3", "F#3"], ["C3", "E3", "G3"], ["B2", "D#3", "F#3"],
        ],
        "bass_pat": [0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 1, 0, 2, 1, 0, 1],
        "lead": [
            # Cold urgent Arctic Fleet theme (E minor)
            (0,"E5",2),(2,"B4",2),(4,"E5",2),(6,"G5",4),(10,"F#5",2),(12,"E5",4),
            (16,"C5",3),(19,"E5",3),(22,"G5",4),(26,"A5",2),(28,"G5",4),
            (32,"F#5",3),(35,"A5",3),(38,"D6",4),(42,"C6",2),(44,"B5",4),
            (48,"B5",6),(54,"A5",2),(56,"G5",4),(60,"F#5",4),
            (64,"E5",2),(66,"F#5",2),(68,"G5",2),(70,"B5",4),(74,"E6",6),
            (80,"C6",4),(84,"B5",2),(86,"A5",2),(88,"G5",4),(92,"A5",4),
            (96,"F#5",4),(100,"A5",2),(102,"D6",4),(106,"C6",2),(108,"B5",4),
            (112,"B5",8),(120,"F#5",4),(124,"B5",4),
            (128,"G5",3),(131,"B5",3),(134,"D6",4),(138,"E6",2),(140,"D6",4),
            (144,"A5",3),(147,"D6",3),(150,"F#6",4),(154,"E6",2),(156,"D6",4),
            (160,"C6",3),(163,"B5",3),(166,"A5",4),(170,"G5",2),(172,"A5",4),
            (176,"B5",8),(184,"A5",4),(188,"F#5",4),
            (192,"A5",4),(196,"C6",4),(200,"E6",4),(204,"D6",4),
            (208,"B5",4),(212,"A5",4),(216,"G5",4),(220,"F#5",4),
            (224,"G5",4),(228,"A5",4),(232,"B5",4),(236,"C6",4),
            (240,"B5",6),(246,"A5",2),(248,"G5",4),(252,"F#5",4),
        ],
    },
    {
        "file": "bgm_stage3.ogg", "bpm": 146, "bars": 16, "seed": 19453, "drum_style": "march", "bright": 3.2,
        "chords": [
            ["A2", "C3", "E3"], ["F2", "A2", "C3"], ["G2", "B2", "D3"], ["E2", "G#2", "B2"],
            ["A2", "C3", "E3"], ["D3", "F3", "A3"], ["G2", "B2", "D3"], ["E2", "B2", "E3"],
            ["F2", "A2", "C3"], ["G2", "B2", "D3"], ["A2", "C3", "E3"], ["E2", "G#2", "B2"],
            ["D3", "F3", "A3"], ["E2", "G#2", "B2"], ["F2", "A2", "C3"], ["E2", "G#2", "B2"],
        ],
        "bass_pat": [0, -1, 0, 1, 0, -1, 2, 1, 0, -1, 0, 1, 2, 0, 1, -1],
        "lead": [
            # Heavy Armored Train march (A minor)
            (0,"A4",4),(4,"A4",2),(6,"C5",2),(8,"E5",4),(12,"D5",2),(14,"C5",2),
            (16,"F5",4),(20,"E5",2),(22,"C5",2),(24,"A4",8),
            (32,"G4",4),(36,"B4",2),(38,"D5",2),(40,"G5",4),(44,"F5",2),(46,"E5",2),
            (48,"E5",8),(56,"B4",4),(60,"E5",4),
            (64,"A5",4),(68,"G5",2),(70,"E5",2),(72,"C5",4),(76,"E5",4),
            (80,"F5",3),(83,"A5",3),(86,"D6",4),(90,"C6",2),(92,"A5",4),
            (96,"G5",3),(99,"B5",3),(102,"D6",4),(106,"C6",2),(108,"B5",4),
            (112,"E5",8),(120,"G#5",4),(124,"B5",4),
            (128,"C6",4),(132,"A5",2),(134,"F5",2),(136,"C6",4),(140,"A5",4),
            (144,"B5",4),(148,"G5",2),(150,"D5",2),(152,"B5",4),(156,"G5",4),
            (160,"A5",3),(163,"C6",3),(166,"E6",4),(170,"D6",2),(172,"C6",4),
            (176,"B5",8),(184,"G#5",4),(188,"E5",4),
            (192,"D5",4),(196,"F5",4),(200,"A5",4),(204,"F5",4),
            (208,"E5",4),(212,"G#5",4),(216,"B5",4),(220,"E5",4),
            (224,"F5",4),(228,"A5",4),(232,"C6",4),(236,"B5",4),
            (240,"A5",4),(244,"G#5",4),(248,"E5",4),(252,"B4",4),
        ],
    },
    {
        "file": "bgm_stage4.ogg", "bpm": 162, "bars": 16, "seed": 19454, "drum_style": "boss", "bright": 3.0,
        "chords": [
            ["C3", "Eb3", "G3"], ["Db3", "F3", "Ab3"], ["C3", "Eb3", "G3"], ["G2", "B2", "D3"],
            ["C3", "Eb3", "G3"], ["Ab2", "C3", "Eb3"], ["Bb2", "D3", "F3"], ["G2", "B2", "D3"],
            ["F3", "Ab3", "C4"], ["C3", "Eb3", "G3"], ["Db3", "F3", "Ab3"], ["G2", "B2", "D3"],
            ["Ab2", "C3", "Eb3"], ["Bb2", "D3", "F3"], ["Db3", "F3", "Ab3"], ["G2", "B2", "D3"],
        ],
        "bass_pat": [0, 1, 0, 1, 0, 1, 0, 2, 0, 1, 0, 1, 2, 1, 0, 1],
        "lead": [
            # Desert Super-Tank Phrygian Storm (C minor / Phrygian)
            (0,"C5",2),(2,"Db5",2),(4,"E5",4),(8,"G5",4),(12,"F5",2),(14,"E5",2),
            (16,"Db5",4),(20,"F5",2),(22,"Ab5",4),(26,"G5",2),(28,"F5",4),
            (32,"E5",2),(34,"G5",2),(36,"C6",4),(40,"Bb5",2),(42,"Ab5",2),(44,"G5",4),
            (48,"G5",6),(54,"F5",2),(56,"E5",4),(60,"Db5",4),
            (64,"C5",3),(67,"Eb5",3),(70,"G5",4),(74,"C6",6),
            (80,"Ab5",3),(83,"G5",3),(86,"F5",4),(90,"Eb5",2),(92,"F5",4),
            (96,"Bb5",3),(99,"Ab5",3),(102,"G5",4),(106,"F5",2),(108,"Eb5",4),
            (112,"G5",8),(120,"D5",4),(124,"G5",4),
            (128,"F5",3),(131,"Ab5",3),(134,"C6",4),(138,"Db6",2),(140,"C6",4),
            (144,"G5",3),(147,"C6",3),(150,"Eb6",4),(154,"D6",2),(156,"C6",4),
            (160,"Db6",3),(163,"C6",3),(166,"Bb5",4),(170,"Ab5",2),(172,"G5",4),
            (176,"G5",8),(184,"F5",4),(188,"E5",4),
            (192,"Ab5",4),(196,"G5",4),(200,"F5",4),(204,"Eb5",4),
            (208,"Bb5",4),(212,"Ab5",4),(216,"G5",4),(220,"F5",4),
            (224,"Db5",4),(228,"F5",4),(232,"Ab5",4),(236,"G5",4),
            (240,"G5",4),(244,"F5",4),(248,"E5",4),(252,"Db5",4),
        ],
    },
    {
        "file": "bgm_boss.ogg", "bpm": 170, "bars": 8, "seed": 19455, "drum_style": "boss", "bright": 3.5,
        "chords": [
            ["D3", "F3", "A3"], ["Eb3", "G3", "Bb3"], ["D3", "F3", "A3"], ["C3", "E3", "G3"],
            ["Bb2", "D3", "F3"], ["A2", "C#3", "E3"], ["G2", "Bb2", "D3"], ["A2", "C#3", "E3"],
        ],
        "bass_pat": [0, 0, 1, 0, 0, 1, 0, 2, 0, 0, 1, 0, 2, 1, 0, 1],
        "lead": [
            # High-BPM urgent Psikyo Boss shred riff (D minor / Neapolitan tension!)
            (0,"D5",2),(2,"D5",1),(3,"F5",1),(4,"A5",2),(6,"G5",2),(8,"F5",2),(10,"E5",2),(12,"D5",2),(14,"A4",2),
            (16,"Eb5",2),(18,"Eb5",1),(19,"G5",1),(20,"Bb5",2),(22,"A5",2),(24,"G5",2),(26,"F5",2),(28,"Eb5",4),
            (32,"D5",2),(34,"F5",2),(36,"A5",2),(38,"D6",4),(42,"C6",2),(44,"Bb5",2),(46,"A5",2),
            (48,"C6",4),(52,"G5",2),(54,"E5",2),(56,"C6",4),(60,"Bb5",4),
            (64,"Bb5",3),(67,"A5",3),(70,"G5",2),(72,"F5",3),(75,"G5",3),(78,"A5",2),
            (80,"A5",4),(84,"E5",2),(86,"C#5",2),(88,"A5",4),(92,"G5",4),
            (96,"G5",2),(98,"Bb5",2),(100,"D6",4),(104,"C6",2),(106,"Bb5",2),(108,"A5",2),(110,"G5",2),
            (112,"A5",4),(116,"C#6",4),(120,"E6",4),(124,"A5",4),
        ],
    },
    {
        "file": "bgm_clear.ogg", "bpm": 150, "bars": 4, "seed": 19456, "drum_style": "fanfare", "bright": 2.4, "loop": False,
        "chords": [
            ["C3", "E3", "G3"], ["F3", "A3", "C4"], ["G3", "B3", "D4"], ["C3", "E3", "G3"],
        ],
        "bass_pat": [0, -1, 0, -1, 2, -1, 1, -1, 0, -1, 0, -1, 1, -1, 2, -1],
        "lead": [
            # Triumphant Stage Clear Arcade Fanfare (C Major)
            (0,"C5",2),(2,"E5",2),(4,"G5",4),(8,"C6",4),(12,"G5",4),
            (16,"A5",3),(19,"G5",1),(20,"F5",4),(24,"A5",4),(28,"C6",4),
            (32,"B5",2),(34,"A5",2),(36,"G5",4),(40,"B5",4),(44,"D6",4),
            (48,"C6",16),
        ],
    },
]

for tr in TRACKS:
    render_track(tr)

# Also synthesize urgent Boss Warning Klaxon SFX (sfx_warning.wav)
n_warn = int(1.4 * 22050)
tw = np.arange(n_warn, dtype=np.float32) / 22050.0
cycle = (tw % 0.35) / 0.35
freq_w = 520.0 + 360.0 * np.sin(np.pi * cycle)
klaxon = (np.sign(np.sin(2.0 * np.pi * np.cumsum(freq_w) / 22050.0)) * 0.32
          + np.sin(2.0 * np.pi * np.cumsum(freq_w * 0.5) / 22050.0) * 0.25)
env_w = np.where(cycle < 0.78, 1.0, 0.15) * np.minimum(1.0, (1.4 - tw) / 0.08)
pcm_w = (np.clip(klaxon * env_w, -1.0, 1.0) * 32767.0).astype(np.int16)
warn_path = os.path.join(SFX_DIR, "warning.wav")
with wave.open(warn_path, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(22050); wf.writeframes(pcm_w.tobytes())
print(f"Rendered {warn_path} (1.40s)")
