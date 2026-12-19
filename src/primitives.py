"""Bitstream and coding primitives required by Section 1."""

from pathlib import Path

import numpy as np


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
