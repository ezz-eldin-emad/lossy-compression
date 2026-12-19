"""Section 4: uniform-quantizer baseline (k = 1..7 bits per pixel).

step = 256 / 2^k. Every pixel is quantized independently:
    q = floor(pixel / step)            (an index in 0 .. 2^k - 1)
and reconstructed at the middle of its cell:
    recon = q * step + step / 2

File format (all bits, written with write_bits):
    header  = width (16 bits) + height (16 bits) + k (8 bits)
    payload = q of every pixel, k bits each, row-major order
"""

import numpy as np

from primitives import read_bits, write_bits

BASELINE_KS = [1, 2, 3, 4, 5, 6, 7]


def baseline_step(k):
    return 256 // (2 ** k)


def baseline_encode(img, path, k):
    img = np.asarray(img)
    if img.ndim != 2:
        raise ValueError("img must be a 2-D array")
    if not 1 <= k <= 8:
        raise ValueError("k must be between 1 and 8")
    h, w = img.shape
    step = baseline_step(k)
    q = (img.astype(np.int64) // step).ravel()
    payload = "".join(format(int(v), "0%db" % k) for v in q)
    header = format(w, "016b") + format(h, "016b") + format(k, "08b")
    write_bits(header + payload, path)


def baseline_decode(path):
    bits = read_bits(path)
    w = int(bits[0:16], 2)
    h = int(bits[16:32], 2)
    k = int(bits[32:40], 2)
    step = baseline_step(k)
    pos = 40
    q = np.array(
        [int(bits[pos + i * k: pos + (i + 1) * k], 2) for i in range(w * h)],
        dtype=np.int64,
    ).reshape(h, w)
    return np.clip(q * step + step // 2, 0, 255).astype(np.uint8)
