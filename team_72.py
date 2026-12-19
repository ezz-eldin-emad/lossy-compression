"""Team 72 - Problem 1: predictive coding (DPCM) + Exp-Golomb, photos.

Single submission file. Everything the decoder needs is stored in the
compressed file itself; the compressed bits are written to a real file and the
compression ratio is computed from the file size on disk.

Dataset (Drive): https://drive.google.com/drive/folders/1gshPdXOtlPTbtBLZQW_wZMhEucwHRkTc?usp=sharing

File format (all bits, written with write_bits):
    header  = width (16 bits) + height (16 bits) + step (16 bits)
              + k (8 bits) + number of data bits (32 bits)
    payload = Exp-Golomb codes of to_unsigned(q), in row-major order

Prediction uses the reconstructed pixel: (0, 0) from 128, first column
from the pixel above, other pixels from the pixel on the left.

Limitation: width, height and step are stored in 16-bit fields, so values
above 65535 are not representable (irrelevant for photos up to 512 px).

Run it with:  python team_72.py   (encodes/decodes every photo of DATA for
every value of SETTINGS and prints CR and RMSE).
"""

from pathlib import Path

import numpy as np

# ---------------------------------------------------------------- constants
TEAM = 72
PROBLEM = 1
DATA = "photos"
SETTINGS = [2, 4, 8, 16, 32]  # step of the quantizer


# ------------------------------------------------ Section 1: bitstream and coding primitives
def write_bits(bits: str, path: str | Path) -> int:
    """Write a string of bits, zero-padding its final byte; return disk bits.

    Bits are packed most-significant-bit first. The returned count is the
    physical file size in bits, so it is always a multiple of eight.
    """
    if not isinstance(bits, str) or any(bit not in "01" for bit in bits):
        raise ValueError("bits must be a string containing only '0' and '1'")
    padded = bits + "0" * ((-len(bits)) % 8)
    data = bytes(int(padded[i:i + 8], 2) for i in range(0, len(padded), 8))
    Path(path).write_bytes(data)
    return len(data) * 8


def read_bits(path: str | Path) -> str:
    """Read every on-disk bit, including any zero padding in the final byte."""
    return "".join(f"{byte:08b}" for byte in Path(path).read_bytes())


def quantize(d: int | float | np.ndarray, step: int | float) -> int | np.ndarray:
    """Apply the midtread quantizer ``floor(d / step + 0.5)`` elementwise."""
    if step <= 0:
        raise ValueError("step must be positive")
    result = np.floor(np.asarray(d) / step + 0.5).astype(np.int64)
    return int(result) if result.ndim == 0 else result


def to_unsigned(q: int | np.ndarray) -> int | np.ndarray:
    """Map signed integers to unsigned zigzag integers, elementwise."""
    values = np.asarray(q)
    result = np.where(values >= 0, 2 * values, -2 * values - 1).astype(np.int64)
    return int(result) if result.ndim == 0 else result


def to_signed(u: int | np.ndarray) -> int | np.ndarray:
    """Invert :func:`to_unsigned`, elementwise."""
    values = np.asarray(u)
    if np.any(values < 0):
        raise ValueError("unsigned values must be nonnegative")
    result = np.where(values % 2 == 0, values // 2, -(values // 2) - 1).astype(np.int64)
    return int(result) if result.ndim == 0 else result


def exp_golomb_encode(n: int, k: int) -> str:
    """Encode nonnegative ``n`` using order-``k`` Exp-Golomb coding."""
    if not isinstance(n, (int, np.integer)) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    if not isinstance(k, (int, np.integer)) or k < 0:
        raise ValueError("k must be a nonnegative integer")
    value = int(n) + (1 << int(k))
    binary = format(value, "b")
    return "0" * (len(binary) - 1 - int(k)) + binary


def exp_golomb_decode(bits: str, pos: int, k: int) -> tuple[int, int]:
    """Decode one order-``k`` Exp-Golomb value, returning value and next index."""
    if not isinstance(bits, str):
        raise ValueError("bits must be a string containing only '0' and '1'")
    if not isinstance(pos, int) or pos < 0 or pos > len(bits):
        raise ValueError("pos must be a valid bit-string index")
    if not isinstance(k, int) or k < 0:
        raise ValueError("k must be a nonnegative integer")
    zeros = 0
    cursor = pos
    while cursor < len(bits) and bits[cursor] == "0":
        zeros += 1
        cursor += 1
    if cursor == len(bits):
        raise EOFError("incomplete Exp-Golomb prefix")
    suffix_length = zeros + k
    end = cursor + 1 + suffix_length
    if end > len(bits):
        raise EOFError("incomplete Exp-Golomb suffix")
    if any(bit not in "01" for bit in bits[pos:end]):
        raise ValueError("bits must be a string containing only '0' and '1'")
    code_value = int("1" + bits[cursor + 1:end], 2)
    return code_value - (1 << k), end



# ------------------------------------------------ Section 2: image codec (DPCM + Exp-Golomb)
def _prediction(recon, r, c):
    if r == 0 and c == 0:
        return 128
    if c == 0:
        return int(recon[r - 1, 0])
    return int(recon[r, c - 1])


def dpcm_encode(img, step):
    img = np.asarray(img)
    if img.ndim != 2:
        raise ValueError("img must be a 2-D array")
    if step <= 0:
        raise ValueError("step must be positive")

    h, w = img.shape
    q = np.zeros((h, w), dtype=np.int64)
    recon = np.zeros((h, w), dtype=np.uint8)

    for r in range(h):
        for c in range(w):
            pred = _prediction(recon, r, c)
            d = int(img[r, c]) - pred
            q[r, c] = quantize(d, step)
            recon[r, c] = min(255, max(0, pred + int(q[r, c]) * step))

    return q, recon


def dpcm_decode(q, step):
    q = np.asarray(q)
    if q.ndim != 2:
        raise ValueError("q must be a 2-D array")
    if step <= 0:
        raise ValueError("step must be positive")

    h, w = q.shape
    recon = np.zeros((h, w), dtype=np.uint8)

    for r in range(h):
        for c in range(w):
            pred = _prediction(recon, r, c)
            recon[r, c] = min(255, max(0, pred + int(q[r, c]) * step))

    return recon


def encode_image(img, path, setting):
    step = int(setting)
    if step != setting or step <= 0:
        raise ValueError("setting (step) must be a positive integer")

    q, _recon = dpcm_encode(img, step)
    h, w = q.shape
    values = to_unsigned(q).ravel()

    best_bits = None
    best_k = 0
    for k in range(4):
        bits = "".join(exp_golomb_encode(int(v), k) for v in values)
        if best_bits is None or len(bits) < len(best_bits):
            best_bits = bits
            best_k = k

    header = (
        format(w, "016b")
        + format(h, "016b")
        + format(step, "016b")
        + format(best_k, "08b")
        + format(len(best_bits), "032b")
    )
    write_bits(header + best_bits, path)


def decode_image(path):
    bits = read_bits(path)
    if len(bits) < 88:
        raise ValueError("file is too short to contain a header")

    w = int(bits[0:16], 2)
    h = int(bits[16:32], 2)
    step = int(bits[32:48], 2)
    k = int(bits[48:56], 2)

    pos = 88
    values = []
    for _ in range(w * h):
        u, pos = exp_golomb_decode(bits, pos, k)
        values.append(u)

    q = to_signed(np.array(values, dtype=np.int64)).reshape(h, w)
    return dpcm_decode(q, step)


# ---------------------------------------------------------------- demo / measurement
def _find_photos():
    here = Path(__file__).resolve().parent
    for folder in (here / "data" / DATA, here / DATA, Path(DATA)):
        if folder.is_dir():
            return sorted(folder.glob("*.png"))
    raise SystemExit("photo folder not found: put the '%s' folder next to this file" % DATA)


if __name__ == "__main__":
    import os
    import tempfile

    from PIL import Image  # only used to READ the photos

    files = _find_photos()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "out.bin")
        for step in SETTINGS:
            pixels = file_bits = 0
            sse = 0.0
            for f in files:
                img = np.array(Image.open(f).convert("L"), dtype=np.uint8)
                encode_image(img, path, step)
                dec = decode_image(path)
                pixels += img.size
                file_bits += os.path.getsize(path) * 8
                sse += float(np.sum((img.astype(np.float64) - dec.astype(np.float64)) ** 2))
            print("step %2d: CR = %.3f  RMSE = %.3f  (%d images)"
                  % (step, 8 * pixels / file_bits, (sse / pixels) ** 0.5, len(files)))
