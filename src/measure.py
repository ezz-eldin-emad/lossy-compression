"""Section 4 measurements.

Usage (from the repository root):
    python src/measure.py method      # encode/decode every photo for every SETTING
    python src/measure.py baseline    # same for the uniform quantizer, k = 1..7
    python src/measure.py report      # tables and rate-distortion plots

Everything is computed from real files: the compressed size is the size of
the file on disk (os.path.getsize * 8), the RMSE compares the decoded image
with the original grayscale photo.
"""

import csv
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from baseline import BASELINE_KS, baseline_decode, baseline_encode, baseline_step  # noqa: E402
from image_codec import decode_image, encode_image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "data" / "photos"
RESULTS = ROOT / "results"
SETTINGS = [2, 4, 8, 16, 32]
TYPES = ["indoor", "outdoor", "lowlight", "text"]


def load_inventory():
    with open(ROOT / "data" / "inventory.csv", newline="") as f:
        return [(r["file"], r["type"]) for r in csv.DictReader(f)]


def load(name):
    return np.array(Image.open(PHOTOS / name).convert("L"), dtype=np.uint8)


def run(kind):
    rows = []
    params = SETTINGS if kind == "method" else BASELINE_KS
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "out.bin")
        for p in params:
            for name, typ in load_inventory():
                img = load(name)
                if kind == "method":
                    encode_image(img, path, p)
                    dec = decode_image(path)
                    label = p
                else:
                    baseline_encode(img, path, p)
                    dec = baseline_decode(path)
                    label = p
                assert dec.shape == img.shape
                sse = float(np.sum((img.astype(np.float64) - dec.astype(np.float64)) ** 2))
                rows.append([kind, label, name, typ, img.size,
                             os.path.getsize(path) * 8, sse])
            print(kind, "setting", p, "done", flush=True)
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / f"raw_{kind}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "setting", "file", "type", "pixels", "file_bits", "sse"])
        w.writerows(rows)


def read_raw(kind):
    out = []
    with open(RESULTS / f"raw_{kind}.csv", newline="") as f:
        for r in csv.DictReader(f):
            out.append((int(r["setting"]), r["file"], r["type"], int(r["pixels"]),
                        int(r["file_bits"]), float(r["sse"])))
    return out


def aggregate(rows, keep=lambda typ: True):
    """Return {setting: (CR, RMSE, worst_file, worst_rmse)} over the kept files."""
    groups = defaultdict(list)
    for s, name, typ, px, bits, sse in rows:
        if keep(typ):
            groups[s].append((name, px, bits, sse))
    res = {}
    for s, items in sorted(groups.items()):
        px = sum(i[1] for i in items)
        bits = sum(i[2] for i in items)
        sse = sum(i[3] for i in items)
        worst = max(items, key=lambda i: i[3] / i[1])
        res[s] = (8 * px / bits, (sse / px) ** 0.5, worst[0], (worst[3] / worst[1]) ** 0.5)
    return res


def report():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    method, base = read_raw("method"), read_raw("baseline")
    scopes = [("all", lambda t: True)] + [(t, (lambda t0: lambda t: t == t0)(t)) for t in TYPES]

    lines = ["# Measurements (from file sizes on disk)", "",
             "Worst file = the image with the highest RMSE at that setting.", ""]
    csv_rows = [["scope", "method", "setting", "CR", "RMSE", "worst_file", "worst_RMSE"]]
    for scope, keep in scopes:
        for label, rows, names in (("method", method, "step"), ("baseline", base, "k")):
            agg = aggregate(rows, keep)
            title = "all 20 photos" if scope == "all" else f"type: {scope}"
            lines += [f"## {title} - {label}", "",
                      (f"| {names} | step | CR | RMSE | worst file | worst RMSE |" if label == "baseline"
                       else "| step | CR | RMSE | worst file | worst RMSE |"),
                      "|---|---|---|---|---|---|" if label == "baseline" else "|---|---|---|---|---|"]
            for s, (cr, rmse, wf, wr) in agg.items():
                lead = f"{s} | {baseline_step(s)}" if label == "baseline" else f"{s}"
                lines.append(f"| {lead} | {cr:.3f} | {rmse:.3f} | {wf} | {wr:.3f} |")
                csv_rows.append([scope, label, s, f"{cr:.4f}", f"{rmse:.4f}", wf, f"{wr:.4f}"])
            lines.append("")
    (RESULTS / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    with open(RESULTS / "summary.csv", "w", newline="") as f:
        csv.writer(f).writerows(csv_rows)

    def draw(ax, keep, title):
        for label, rows, style in (("method (DPCM + Exp-Golomb)", method, "o-"),
                                   ("baseline (uniform quantizer)", base, "s--")):
            agg = aggregate(rows, keep)
            pts = sorted((v[0], v[1]) for v in agg.values())
            ax.plot([p[0] for p in pts], [p[1] for p in pts], style, label=label)
        ax.set_xlabel("CR (compression ratio)")
        ax.set_ylabel("RMSE")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)

    fig, ax = plt.subplots(figsize=(6, 4.5))
    draw(ax, lambda t: True, "Rate-distortion, whole dataset (lower is better)")
    fig.tight_layout()
    fig.savefig(RESULTS / "rd_all.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10, 7.5))
    for ax, t in zip(axes.ravel(), TYPES):
        draw(ax, (lambda t0: lambda x: x == t0)(t), f"Type: {t}")
    fig.tight_layout()
    fig.savefig(RESULTS / "rd_per_type.png", dpi=150)
    plt.close(fig)
    print("report written to", RESULTS)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode in ("method", "baseline"):
        run(mode)
    elif mode == "report":
        report()
    else:
        sys.exit(__doc__)
