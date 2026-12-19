# Section 4 decisions (recorded BEFORE measuring)

## SETTINGS (step of the DPCM quantizer)

SETTINGS = [2, 4, 8, 16, 32]

- Each value is a positive integer step (required by `encode_image`).
- Small step = high quality, low CR. Large step = lower quality, high CR.
- Five values, doubling each time, to cover high quality to strong compression.

## Worst-file criterion

For every setting, the worst file is the image with the **highest RMSE**
(the image most distorted by compression at that step).

## Baseline

Uniform quantizer from the lecture, k = 1..7 bits per pixel,
step = 256 / 2^k (128, 64, 32, 16, 8, 4, 2).
Its CR is computed from real files written with the same bit writer as the method
(file size on disk, header included), so both are measured the same way.
