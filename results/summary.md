# Measurements (from file sizes on disk)

Worst file = the image with the highest RMSE at that setting.

## all 20 photos - method

| step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|
| 2 | 2.425 | 0.707 | lowlight-03.png | 0.714 |
| 4 | 3.196 | 1.223 | outdoor-03.png | 1.246 |
| 8 | 4.151 | 2.341 | lowlight-02.png | 2.423 |
| 16 | 5.208 | 4.600 | outdoor-01.png | 4.738 |
| 32 | 6.206 | 9.003 | indoor-04.png | 9.818 |

## all 20 photos - baseline

| k | step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|---|
| 1 | 128 | 7.998 | 37.745 | outdoor-02.png | 50.683 |
| 2 | 64 | 4.000 | 18.361 | outdoor-02.png | 21.845 |
| 3 | 32 | 2.666 | 9.519 | lowlight-01.png | 11.091 |
| 4 | 16 | 2.000 | 4.673 | lowlight-01.png | 5.031 |
| 5 | 8 | 1.600 | 2.345 | lowlight-01.png | 2.391 |
| 6 | 4 | 1.333 | 1.225 | lowlight-02.png | 1.248 |
| 7 | 2 | 1.143 | 0.708 | lowlight-03.png | 0.715 |

## type: indoor - method

| step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|
| 2 | 2.465 | 0.707 | indoor-07.png | 0.710 |
| 4 | 3.272 | 1.223 | indoor-07.png | 1.226 |
| 8 | 4.291 | 2.341 | indoor-03.png | 2.365 |
| 16 | 5.384 | 4.610 | indoor-02.png | 4.642 |
| 32 | 6.358 | 9.198 | indoor-04.png | 9.818 |

## type: indoor - baseline

| k | step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|---|
| 1 | 128 | 7.998 | 37.415 | indoor-07.png | 49.141 |
| 2 | 64 | 4.000 | 19.159 | indoor-07.png | 21.001 |
| 3 | 32 | 2.666 | 9.316 | indoor-03.png | 9.932 |
| 4 | 16 | 2.000 | 4.663 | indoor-01.png | 4.716 |
| 5 | 8 | 1.600 | 2.346 | indoor-07.png | 2.372 |
| 6 | 4 | 1.333 | 1.225 | indoor-03.png | 1.231 |
| 7 | 2 | 1.143 | 0.706 | indoor-01.png | 0.708 |

## type: outdoor - method

| step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|
| 2 | 2.580 | 0.705 | outdoor-01.png | 0.706 |
| 4 | 3.423 | 1.229 | outdoor-03.png | 1.246 |
| 8 | 4.439 | 2.346 | outdoor-03.png | 2.368 |
| 16 | 5.499 | 4.665 | outdoor-01.png | 4.738 |
| 32 | 6.440 | 9.119 | outdoor-01.png | 9.363 |

## type: outdoor - baseline

| k | step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|---|
| 1 | 128 | 7.998 | 41.649 | outdoor-02.png | 50.683 |
| 2 | 64 | 4.000 | 19.378 | outdoor-02.png | 21.845 |
| 3 | 32 | 2.666 | 9.362 | outdoor-03.png | 9.688 |
| 4 | 16 | 2.000 | 4.606 | outdoor-02.png | 4.711 |
| 5 | 8 | 1.600 | 2.341 | outdoor-02.png | 2.365 |
| 6 | 4 | 1.333 | 1.223 | outdoor-02.png | 1.231 |
| 7 | 2 | 1.143 | 0.709 | outdoor-03.png | 0.713 |

## type: lowlight - method

| step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|
| 2 | 2.888 | 0.712 | lowlight-03.png | 0.714 |
| 4 | 3.833 | 1.220 | lowlight-01.png | 1.230 |
| 8 | 4.907 | 2.342 | lowlight-02.png | 2.423 |
| 16 | 5.939 | 4.486 | lowlight-02.png | 4.703 |
| 32 | 6.799 | 8.409 | lowlight-02.png | 9.161 |

## type: lowlight - baseline

| k | step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|---|
| 1 | 128 | 7.998 | 34.294 | lowlight-02.png | 37.033 |
| 2 | 64 | 4.000 | 17.035 | lowlight-03.png | 19.411 |
| 3 | 32 | 2.666 | 10.134 | lowlight-01.png | 11.091 |
| 4 | 16 | 2.000 | 4.767 | lowlight-01.png | 5.031 |
| 5 | 8 | 1.600 | 2.334 | lowlight-01.png | 2.391 |
| 6 | 4 | 1.333 | 1.224 | lowlight-02.png | 1.248 |
| 7 | 2 | 1.143 | 0.712 | lowlight-03.png | 0.715 |

## type: text - method

| step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|
| 2 | 2.144 | 0.707 | text-01.png | 0.708 |
| 4 | 2.789 | 1.223 | text-04.png | 1.227 |
| 8 | 3.603 | 2.340 | text-04.png | 2.364 |
| 16 | 4.606 | 4.612 | text-02.png | 4.661 |
| 32 | 5.679 | 8.982 | text-01.png | 9.372 |

## type: text - baseline

| k | step | CR | RMSE | worst file | worst RMSE |
|---|---|---|---|---|---|
| 1 | 128 | 7.998 | 37.939 | text-03.png | 45.369 |
| 2 | 64 | 4.000 | 17.428 | text-02.png | 20.695 |
| 3 | 32 | 2.666 | 9.532 | text-04.png | 9.917 |
| 4 | 16 | 2.000 | 4.668 | text-03.png | 4.775 |
| 5 | 8 | 1.600 | 2.352 | text-03.png | 2.390 |
| 6 | 4 | 1.333 | 1.226 | text-03.png | 1.232 |
| 7 | 2 | 1.143 | 0.707 | text-06.png | 0.708 |
