"""승주의 트렌드노트 릴스용 배경음악 생성기.

샘플이나 외부 음원을 쓰지 않고 사인파·노이즈만으로 직접 합성한다.
그래서 저작권 문제가 없다.
실행: python3 make_bgm.py  →  같은 폴더에 tn_bgm_XX.mp3 생성 (ffmpeg 필요)
"""
import subprocess
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).parent
LENGTH = 20.0  # 초 (릴스는 15초를 쓰고, 여유분을 둔다)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5,
        "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def chord(root, octave, kind):
    iv = {"maj7": [0, 4, 7, 11], "min7": [0, 3, 7, 10], "maj": [0, 4, 7, 12],
          "min": [0, 3, 7, 12], "dom7": [0, 4, 7, 10], "sus2": [0, 2, 7, 12]}[kind]
    base = hz(root, octave)
    return [base * 2 ** (i / 12) for i in iv]


def env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4))
    rel = np.clip((n / SR - t) / max(r, 1e-4), 0, 1)
    return e * rel


def tone(f, dur, timbre="soft", a=0.01, r=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if timbre == "soft":      # 부드러운 패드
        w = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    elif timbre == "pluck":   # 기타·피아노 느낌의 짧은 음
        w = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t)
             + 0.2 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 4)
    elif timbre == "bell":    # 겨울용 종소리
        w = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)
             + 0.2 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 2.5)
    else:                     # bass
        w = np.sin(2 * np.pi * f * t) + 0.1 * np.sin(4 * np.pi * f * t)
    return w * env(n, a, r)


def kick(dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat(dur=0.06, seed=0):
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)  # 고역만 남기기
    return x * np.exp(-np.arange(n) / SR * 60) * 0.3


def snare(dur=0.18, seed=1):
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 22) * 0.5


def place(buf, sig, start, gain=1.0):
    i = int(start * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def render(spec):
    total = int(LENGTH * SR)
    mix = np.zeros(total)
    beat = 60.0 / spec["bpm"]
    bar = beat * 4
    prog = spec["prog"]
    rng = np.random.default_rng(spec["seed"])
    t = 0.0
    k = 0
    while t < LENGTH:
        root, octv, kind = prog[k % len(prog)]
        notes = chord(root, octv, kind)
        # 패드
        for f in notes:
            place(mix, tone(f, bar + 0.4, spec["pad"], a=0.3, r=0.6), t, 0.10)
        # 베이스
        for b in range(4 if spec["busy"] else 2):
            step = bar / (4 if spec["busy"] else 2)
            place(mix, tone(notes[0] / 2, step * 0.9, "bass", a=0.01, r=0.1), t + b * step, 0.30)
        # 아르페지오 멜로디
        steps = spec["arp_steps"]
        for s in range(steps):
            if rng.random() < spec["arp_density"]:
                f = notes[(s * spec["arp_jump"]) % len(notes)] * 2
                place(mix, tone(f, bar / steps * 1.8, spec["lead"], a=0.005, r=0.25),
                      t + s * bar / steps, 0.12)
        # 드럼
        if spec["drums"]:
            for b in range(4):
                bt = t + b * beat
                if b in (0, 2) or (spec["busy"] and b == 3 and rng.random() < 0.4):
                    place(mix, kick(), bt, 0.55)
                if b in (1, 3):
                    place(mix, snare(seed=k * 4 + b), bt, 0.35 if spec["busy"] else 0.22)
                for h in range(2):
                    place(mix, hat(seed=k * 8 + b * 2 + h), bt + h * beat / 2 + spec["swing"] * h, 0.5)
        t += bar
        k += 1
    # 마스터: 페이드 인/아웃, 노멀라이즈
    fade = int(1.5 * SR)
    mix[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.2)
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.8
    # 살짝 좌우 넓히기
    d = int(0.012 * SR)
    left = mix
    right = np.concatenate([np.zeros(d), mix[:-d]])
    return np.stack([left, right], axis=1)


TRACKS = {
    # id: 분위기, 계절/요일 용도
    "tn_bgm_01": dict(mood="밝은 팝 (월요일 시작)", bpm=112, seed=11, pad="soft", lead="pluck",
                      prog=[("C", 4, "maj"), ("G", 3, "maj"), ("A", 3, "min"), ("F", 3, "maj")],
                      arp_steps=8, arp_density=0.85, arp_jump=1, drums=True, busy=True, swing=0.0),
    "tn_bgm_02": dict(mood="잔잔한 로파이 (화·수)", bpm=82, seed=22, pad="soft", lead="pluck",
                      prog=[("D", 4, "min7"), ("G", 3, "dom7"), ("C", 4, "maj7"), ("A", 3, "min7")],
                      arp_steps=8, arp_density=0.55, arp_jump=2, drums=True, busy=False, swing=0.04),
    "tn_bgm_03": dict(mood="경쾌한 퀴즈 (토요일)", bpm=124, seed=33, pad="soft", lead="pluck",
                      prog=[("F", 3, "maj"), ("G", 3, "maj"), ("E", 3, "min"), ("A", 3, "min")],
                      arp_steps=16, arp_density=0.7, arp_jump=3, drums=True, busy=True, swing=0.0),
    "tn_bgm_04": dict(mood="따뜻한 정리 (일요일)", bpm=76, seed=44, pad="soft", lead="pluck",
                      prog=[("A", 3, "maj7"), ("F#", 3, "min7"), ("D", 3, "maj7"), ("E", 3, "sus2")],
                      arp_steps=8, arp_density=0.6, arp_jump=1, drums=False, busy=False, swing=0.0),
    "tn_bgm_05": dict(mood="겨울 종소리 (12~2월)", bpm=96, seed=55, pad="soft", lead="bell",
                      prog=[("G", 3, "maj"), ("E", 3, "min"), ("C", 3, "maj"), ("D", 3, "maj")],
                      arp_steps=8, arp_density=0.75, arp_jump=1, drums=True, busy=False, swing=0.02),
    "tn_bgm_06": dict(mood="산뜻한 봄·여름 (3~8월)", bpm=104, seed=66, pad="soft", lead="pluck",
                      prog=[("E", 3, "maj"), ("B", 3, "maj"), ("C#", 3, "min"), ("A", 3, "maj")],
                      arp_steps=8, arp_density=0.8, arp_jump=2, drums=True, busy=True, swing=0.03),
}


def main():
    for tid, spec in TRACKS.items():
        pcm = (render(spec) * 32767).astype("<i2").tobytes()
        out = OUT / f"{tid}.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2",
                        "-i", "-", "-b:a", "128k", str(out)], input=pcm, check=True)
        print(tid, spec["mood"], out.stat().st_size)


if __name__ == "__main__":
    main()
