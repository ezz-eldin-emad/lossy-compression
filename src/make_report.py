"""Build docs/report.pdf from the measurements in results/ (run from the repo root)."""

import csv
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

sys.path.insert(0, str(Path(__file__).parent))
from image_codec import dpcm_encode  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES, PHOTOS = ROOT / "results", ROOT / "data" / "photos"
TYPES = ["indoor", "outdoor", "lowlight", "text"]
DRIVE = "https://drive.google.com/drive/folders/1gshPdXOtlPTbtBLZQW_wZMhEucwHRkTc?usp=sharing"

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontSize=9.5, leading=13, spaceAfter=5)
small = ParagraphStyle("small", parent=body, fontSize=8, leading=10, textColor=colors.HexColor("#444444"))
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=14, spaceBefore=6, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11, spaceBefore=8, spaceAfter=4)
title = ParagraphStyle("title", parent=ss["Title"], fontSize=18, leading=22, spaceAfter=4)
cell = ParagraphStyle("cell", parent=body, fontSize=8, leading=10, spaceAfter=0)


def P(t, s=body):
    return Paragraph(t, s)


def table(data, widths, header_rows=1):
    t = Table(data, colWidths=widths, repeatRows=header_rows)
    t.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, header_rows - 1), colors.HexColor("#e6ecf5")),
        ("FONTNAME", (0, 0), (-1, header_rows - 1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


# ------------------------------------------------------------------ data
summ = {}
for r in csv.DictReader(open(RES / "summary.csv", newline="")):
    summ[(r["scope"], r["method"], int(r["setting"]))] = r
inv = [(r["file"], r["type"]) for r in csv.DictReader(open(ROOT / "data" / "inventory.csv", newline=""))]
raw = {}
for r in csv.DictReader(open(RES / "raw_method.csv", newline="")):
    raw[(r["file"], int(r["setting"]))] = 8 * int(r["pixels"]) / int(r["file_bits"])
steps = [2, 4, 8, 16, 32]
ks = [1, 2, 3, 4, 5, 6, 7]

cr32 = sorted(((raw[(f, 32)], f, t) for f, t in inv), reverse=True)
picked = cr32[:3] + cr32[-3:]
zero = {}
for _, f, _t in picked:
    img = np.array(Image.open(PHOTOS / f).convert("L"), dtype=np.uint8)
    q, _ = dpcm_encode(img, 32)
    zero[f] = float((q == 0).mean())

tmp = tempfile.mkdtemp()
story = []

# ------------------------------------------------------------------ page 1
story += [P("Lossy Image Compression - Problem 1", title),
          P("Predictive coding (DPCM) + Exp-Golomb on the Photos dataset &nbsp;|&nbsp; <b>Team 72</b>",
            ParagraphStyle("c", parent=body, alignment=1, fontSize=10.5)),
          Spacer(1, 4), P("1. Summary", h1)]
m2, m32 = summ[("all", "method", 2)], summ[("all", "method", 32)]
b7, b3 = summ[("all", "baseline", 7)], summ[("all", "baseline", 3)]
story.append(P(
    f"On all 20 photos the method goes from CR {float(m2['CR']):.3f} at RMSE {float(m2['RMSE']):.3f} "
    f"(step 2) to CR {float(m32['CR']):.3f} at RMSE {float(m32['RMSE']):.3f} (step 32). The uniform-quantizer "
    f"baseline needs k = 7 (CR {float(b7['CR']):.3f}) to reach the same RMSE {float(b7['RMSE']):.3f}, and "
    f"k = 3 (CR {float(b3['CR']):.3f}) for RMSE {float(b3['RMSE']):.3f}. The method's rate-distortion curve is "
    f"therefore below the baseline's, for the whole dataset and for every type. All CR values come from the "
    f"real files on disk (header included): CR = 8 x pixels / file bits."))
story.append(P("2. Method and measurement", h1))
story.append(P(
    "<b>Method.</b> Each pixel is predicted from the reconstructed left neighbour (first column: the pixel above; "
    "first pixel: 128). The prediction error d is quantized with step s: q = floor(d / s + 0.5), mapped to an "
    "unsigned number (zigzag) and written with an Exp-Golomb code. The Exp-Golomb order k (0 to 3) is chosen per "
    "image as the one giving the smallest file. The header is 88 bits: width, height and step (16 bits each), "
    "k (8 bits) and the number of payload bits (32 bits). Everything is written with our own bit writer; the "
    "decoder uses only the file."))
story.append(P(
    "<b>Baseline.</b> Uniform quantizer from the lecture: every pixel independently, q = floor(p / step) with "
    "step = 256 / 2^k, k = 1..7 bits per pixel, reconstructed at the middle of its cell. Header 40 bits (width, "
    "height, k). It is written to real files with the same bit writer, so both methods are measured identically."))
story.append(P(
    "<b>Measuring.</b> For every setting the whole dataset is encoded and decoded. Total CR = all original bits / "
    "all file bits (file sizes on disk); RMSE over all pixels; the <i>worst file</i> is the image with the highest "
    "RMSE at that setting (recorded in the repository before measuring). Settings: step in {2, 4, 8, 16, 32}."))
story.append(P("3. The data", h1))
story.append(P(
    "20 photos taken by the team, converted to 8-bit grayscale, long side at most 512 px: indoor (8), outdoor (3), "
    "low light (3) and text/documents (6). Dataset on Drive: " + f'<link href="{DRIVE}" color="blue">{DRIVE}</link>'))
cells = []
for f, t in inv:
    im = Image.open(PHOTOS / f).convert("L")
    im.thumbnail((190, 190))
    p = Path(tmp) / f
    im.save(p)
    w, h = im.size
    sc = min(2.1 * cm / w, 2.1 * cm / h)
    cells.append([RLImage(str(p), width=w * sc, height=h * sc), Paragraph(f.replace(".png", ""), small)])
rows = []
for i in range(0, 20, 7):
    row = [[c[0], c[1]] for c in cells[i:i + 7]]
    row += [""] * (7 - len(row))
    rows.append(row)
tt = Table(rows, colWidths=[2.45 * cm] * 7, rowHeights=[2.9 * cm] * 3)
tt.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
story += [tt, PageBreak()]

# ------------------------------------------------------------------ page 2: whole dataset
story.append(P("4. Rate-distortion curve: whole dataset", h1))
story.append(RLImage(str(RES / "rd_all.png"), width=12.5 * cm, height=12.5 * cm * 4.5 / 6))
story.append(P("The lower curve is the better method: for the same RMSE the method needs far fewer bits.", small))
story.append(P("Whole dataset - method (DPCM + Exp-Golomb)", h2))
d = [["step", "CR", "RMSE", "worst file (highest RMSE)", "worst RMSE"]]
for s in steps:
    r = summ[("all", "method", s)]
    d.append([s, f"{float(r['CR']):.3f}", f"{float(r['RMSE']):.3f}", r["worst_file"], f"{float(r['worst_RMSE']):.3f}"])
story.append(table(d, [2 * cm, 2.6 * cm, 2.6 * cm, 5.5 * cm, 2.8 * cm]))
story.append(P("Whole dataset - baseline (uniform quantizer)", h2))
d = [["k", "step", "CR", "RMSE", "worst file (highest RMSE)", "worst RMSE"]]
for k in ks:
    r = summ[("all", "baseline", k)]
    d.append([k, 256 // 2 ** k, f"{float(r['CR']):.3f}", f"{float(r['RMSE']):.3f}", r["worst_file"],
              f"{float(r['worst_RMSE']):.3f}"])
story.append(table(d, [1.4 * cm, 1.6 * cm, 2.4 * cm, 2.4 * cm, 5.2 * cm, 2.5 * cm]))
story.append(PageBreak())

# ------------------------------------------------------------------ page 3: per type
story.append(P("5. Rate-distortion curves per type", h1))
story.append(RLImage(str(RES / "rd_per_type.png"), width=15.5 * cm, height=15.5 * cm * 7.5 / 10))
story.append(P("Per-type CR / RMSE - method", h2))
d = [["step"] + [f"{t}  (CR / RMSE)" for t in TYPES]]
for s in steps:
    d.append([s] + [f"{float(summ[(t, 'method', s)]['CR']):.2f} / {float(summ[(t, 'method', s)]['RMSE']):.2f}"
                    for t in TYPES])
story.append(table(d, [1.6 * cm] + [3.6 * cm] * 4))
story.append(P("Per-type CR / RMSE - baseline", h2))
d = [["k (step)"] + [f"{t}  (CR / RMSE)" for t in TYPES]]
for k in ks:
    d.append([f"{k} ({256 // 2 ** k})"] +
             [f"{float(summ[(t, 'baseline', k)]['CR']):.2f} / {float(summ[(t, 'baseline', k)]['RMSE']):.2f}"
              for t in TYPES])
story.append(table(d, [1.6 * cm] + [3.6 * cm] * 4))
story.append(PageBreak())

# ------------------------------------------------------------------ page 4: questions
story.append(P("6. Report questions", h1))
story.append(P("Which images compressed best, and why?", h2))
tm = {t: float(np.mean([raw[(f, 32)] for f, tt_ in inv if tt_ == t])) for t in TYPES}
best_t = sorted(tm.items(), key=lambda kv: -kv[1])
d = [["image", "type", "CR at step 32", "zero symbols"]]
typ = dict(inv)
for c, f, t in picked:
    d.append([f.replace(".png", ""), t, f"{c:.2f}", f"{100 * zero[f]:.1f} %"])
story.append(P(
    f"At step 32 the best images are <b>{picked[0][1][:-4]}</b> (CR {picked[0][0]:.2f}), "
    f"<b>{picked[1][1][:-4]}</b> ({picked[1][0]:.2f}) and <b>{picked[2][1][:-4]}</b> ({picked[2][0]:.2f}); "
    f"the worst is <b>{picked[5][1][:-4]}</b> ({picked[5][0]:.2f}). By type (mean CR at step 32): "
    + ", ".join(f"{t} {v:.2f}" for t, v in best_t) + ". The table lists the three best and three worst images "
    "and the share of prediction errors that quantize to zero."))
story.append(table(d, [3.6 * cm, 2.6 * cm, 3.4 * cm, 3.4 * cm]))
story.append(Spacer(1, 5))
story.append(P(
    "<b>Why.</b> The coder spends bits on the quantized difference between a pixel and its left neighbour. "
    "Where neighbouring pixels are close (smooth areas such as sky, walls, dark regions) the difference is "
    "smaller than half a step, so it quantizes to 0, which costs the shortest code word (1 bit). The best images "
    "have the largest share of zero symbols in the table. Sharp transitions, such as black text strokes on a "
    "white page or fine texture, produce large differences, which become non-zero symbols with longer "
    "Exp-Golomb codes; the worst image has the smallest share of zeros. What matters is local smoothness, "
    "not global contrast. The gap between types is also modest compared with the spread inside a type "
    "(for example the indoor images range from about 5.7 to 7.1 at step 32), and the outdoor and low-light "
    "groups have only 3 images each, so the type ranking should be read with care."))
story.append(P("What limits the CR at large steps?", h2))
story.append(P(
    "<b>The cost of one symbol cannot go below 1 bit.</b> The Exp-Golomb code word for 0 is the single bit '1', "
    "and every pixel is coded, so the payload is at least 1 bit per pixel and CR cannot exceed about 8 "
    "(8 bits / 1 bit), whatever the step. Even if the step were so large that every prediction error "
    "quantized to 0, the file would still be about 1 bit per pixel. This is visible in the results: at step 32 "
    "the files take 1.06 to 1.73 bits per pixel, and the best images (CR about 7.5) are already within roughly "
    "5 % of that ceiling, so increasing the step further gains very little CR while the RMSE keeps growing "
    "(from step 16 to 32 the whole-dataset CR rises only from 5.21 to 6.21 while the RMSE doubles from 4.60 to 9.00). "
    "Besides this floor, the remaining non-zero symbols (edges, noise, text) cost 3 bits or more each, "
    "which is why the harder images stay lower. Going past this limit would need a coder that can spend "
    "less than 1 bit per pixel on a zero (for example run-length or arithmetic coding), which is outside "
    "Problem 1."))
story.append(PageBreak())

# ------------------------------------------------------------------ page 5
story.append(P("7. Limitations", h1))
story.append(P(
    "- The header stores width, height and step in 16-bit fields, so images or steps larger than 65535 are "
    "not representable. This is irrelevant for this dataset (long side at most 512 px) but it is a limitation "
    "of the file format.<br/>"
    "- The step is a positive integer and is the same for the whole image; the Exp-Golomb order is limited to "
    "0..3 and chosen once per image.<br/>"
    "- The codec is plain Python loops, so encoding and decoding the 20 photos for 5 settings takes about "
    "100 seconds."))
story.append(P("8. Who did what", h1))
d = [["Section", "Work", "Done by"],
     ["1", "Bitstream I/O: writing and reading bits (write_bits, read_bits)", "Youssef Alaa Mostafa"],
     ["2", "Quantizer and Exp-Golomb: quantization, signed/unsigned mapping, Exp-Golomb codes", "Ali Ahmed"],
     ["3", "Image codec (DPCM) and the file header", "Abdallah Mohamed"],
     ["4", "Dataset: preparing the 20 photos, the inventory and the Drive link", "Ezz El-din Emad"],
     ["5", "Baseline and measurement: uniform-quantizer baseline, CR/RMSE measurements and plots", "Adel Maher Hakim"],
     ["6", "Results and analysis: analysis of the results and writing the report", "Youssef Essam El-Rewainy"]]
d = [[Paragraph(str(c), cell) for c in row] for row in d]
story.append(table(d, [1.7 * cm, 10.3 * cm, 5 * cm]))
story.append(P("9. Submission contents", h1))
story.append(P(
    "team_72.py (single file, runs standalone: <font face='Courier'>python team_72.py</font>), this report, and the "
    "dataset on Drive: " + f'<link href="{DRIVE}" color="blue">{DRIVE}</link>. '
    "Measurement code and results: src/measure.py, src/baseline.py, results/ (raw per-image numbers, "
    "summary tables, plots)."))

doc = SimpleDocTemplate(str(ROOT / "docs" / "report.pdf"), pagesize=A4, leftMargin=1.9 * cm,
                        rightMargin=1.9 * cm, topMargin=1.7 * cm, bottomMargin=1.6 * cm,
                        title="Team 72 - Problem 1 report", author="Team 72")
doc.build(story)
print("ok")
