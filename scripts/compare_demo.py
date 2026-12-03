#!/usr/bin/env python3
"""How the app compares a user's voice with a standard recording, step by step.

    python scripts/compare_demo.py            # prints a results table, writes docs/demo/*.png

Uses the project's own signal-processing code (speech_analysis/signal_analysis) on the
committed test recordings and the generated standard voices (needs `dev.py setup`).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from speech_analysis.audio_processing import decode_audio, prepare_audio  # noqa: E402
from speech_analysis.pipeline import PronunciationAnalyzer, load_words  # noqa: E402
from speech_analysis.scoring.dtw import dtw  # noqa: E402
from speech_analysis.signal_analysis.features import extract  # noqa: E402

FIX = ROOT / "speech_analysis" / "tests" / "fixtures"
OUT = ROOT / "docs" / "demo"


# --------------------------------------------------------------------------------------------
# THE COMPARISON, in four steps
# --------------------------------------------------------------------------------------------
def compare_voice(user_wav: np.ndarray, standard_wav: np.ndarray) -> dict:
    # 1. Same front end for both signals (dsp.py): high-pass filter, 25 ms Hamming frames every
    #    10 ms, FFT -> MFCCs (+ deltas, + loudness), cepstral mean/variance normalisation.
    user, std = extract(user_wav), extract(standard_wav)

    # 2. Vocal-tract-length normalisation: try a few frequency warps of the user's spectrum so a
    #    child's or adult's voice can match; keep the warp with the smallest DTW distance.
    best = None
    for alpha in (0.88, 0.92, 0.96, 1.0, 1.04, 1.08, 1.12):
        X, Y = user.spectral(alpha), std.spectral(1.0)  # (frames x 25 features) each
        # 3. Dynamic time warping: the cheapest frame-to-frame alignment, so speaking faster or
        #    slower is not counted as a difference.
        r = dtw(X, Y)
        local = np.linalg.norm(X[r.path[:, 0]] - Y[r.path[:, 1]], axis=1) / np.sqrt(X.shape[1])
        if best is None or local.mean() < best["distance"]:
            best = {"distance": float(local.mean()), "alpha": alpha, "path": r.path, "X": X, "Y": Y}

    # 4. Distance -> 0-100 similarity with a logistic curve calibrated on unseen voices
    #    (median correct recording -> 95, worst 10% -> 85; speech_analysis/calibration/signal.json).
    mid, scale = 0.9106, 0.0760
    best["similarity"] = 100 / (1 + np.exp((best["distance"] - mid) / scale))
    best["user"], best["std"] = user, std
    return best


def load(name: str) -> np.ndarray:
    y, sr = decode_audio((FIX / name).read_bytes())
    return prepare_audio(y, sr).audio


def main() -> int:
    words = {w["word"]: w for w in load_words()}
    an = PronunciationAnalyzer()
    if not an.references.available_voices():
        sys.exit("Standard voices missing: run `python scripts/dev.py setup` first.")

    tests = [("rabbit", "rabbit_correct.wav", "correct"), ("rabbit", "rabbit_r_as_w.wav", "/w/ for /r/"),
             ("leaf", "leaf_correct.wav", "correct"), ("leaf", "leaf_l_as_w.wav", "/w/ for /l/"),
             ("spoon", "spoon_correct.wav", "correct"), ("spoon", "spoon_cluster_reduced.wav", "'poon'"),
             ("banana", "banana_correct.wav", "correct"), ("banana", "banana_syllable_dropped.wav", "'nana'"),
             ("butterfly", "butterfly_correct_us.wav", "correct"), ("butterfly", "butterfly_vowel_error.wav", "vowel error")]

    print(f"{'word':10} {'recording':12} {'DTW dist':>8} {'similar':>7} {'score':>5}  {'rating':15} closest word   feedback")
    print("-" * 120)
    for word, name, kind in tests:
        audio = load(name)
        std = an.references.references_for_scoring(word, words[word]["variants"])[0].audio  # standard voice 1
        c = compare_voice(audio, std)
        r = an.analyze((FIX / name).read_bytes(), words[word])  # full app result (all standards + checks)
        feedback = r.identified_issues[0].message if r.identified_issues else "-"
        print(f"{word:10} {kind:12} {c['distance']:8.3f} {c['similarity']:7.0f} {r.overall_score:5} "
              f" {r.rating:15} {r.recognized_word or '?':14} {feedback[:60]}")

    # Figure: alignment of "rabbit" (standard) with a correct and a /w/-for-/r/ recording
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    OUT.mkdir(parents=True, exist_ok=True)
    std = an.references.references_for_scoring("rabbit", words["rabbit"]["variants"])[0].audio
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for col, (name, title) in enumerate([("rabbit_correct.wav", "correct 'rabbit'"),
                                         ("rabbit_r_as_w.wav", "'wabbit' (/w/ for /r/)")]):
        c = compare_voice(load(name), std)
        X, Y, p = c["X"], c["Y"], c["path"]
        cost = np.linalg.norm(X[:, None, :] - Y[None, :, :], axis=2) / np.sqrt(X.shape[1])
        ax = axes[0, col]
        ax.imshow(cost.T, origin="lower", aspect="auto", cmap="viridis")
        ax.plot(p[:, 0], p[:, 1], color="white", lw=2)
        ax.set(title=f"{title}: DTW path, distance {c['distance']:.3f}, similarity {c['similarity']:.0f}",
               xlabel="user frame (10 ms)", ylabel="standard frame (10 ms)")
        ax = axes[1, col]
        u, s = c["user"].energy_db, c["std"].energy_db
        t = np.linspace(0, 1, 150)
        first = {int(j): int(i) for i, j in p[::-1]}
        js = np.linspace(0, len(s) - 1, 150).round().astype(int)
        ax.plot(t, s[js] - s.max(), "--", color="#2a78d6", lw=2, label="standard")
        ax.plot(t, u[[first[j] for j in js]] - u.max(), color="#0d9488", lw=2, label="user (aligned)")
        ax.set(ylim=(-60, 3), xlabel="position in word (aligned)", ylabel="loudness (dB)",
               title="loudness envelopes after DTW alignment")
        ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "rabbit_comparison.png", dpi=130)
    print(f"\nfigure: {OUT.relative_to(ROOT) / 'rabbit_comparison.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
