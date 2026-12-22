"""How much faster is numpy? The same 2024 method, with loops and with numpy, on the same image.

Run:  python compare_speed.py
"""
import time

import numpy as np

from simulate import camera_image
from steering import rudder_for


# --- 2024: go through every pixel, one by one ---------------------------------------------------
def centre_with_loops(T):
    total = 0
    for i in range(len(T)):
        for j in range(len(T[i])):
            total += int(T[i][j][0])        # int(): newer numpy versions overflow here without it
    mean = total / (len(T) * len(T[0]))
    points = []
    for i in range(len(T)):
        for j in range(len(T[i])):
            if abs(int(T[i][j][0]) - mean) > 65:
                points.append([i, j])
    return sum(p[1] for p in points) / len(points), sum(p[0] for p in points) / len(points)


# --- 2026: numpy does the whole image at once ----------------------------------------------------
def centre_with_numpy(T):
    red = T[..., 0].astype(int)
    rows, cols = np.nonzero(abs(red - red.mean()) > 65)
    return cols.mean(), rows.mean()


def milliseconds(function, image, times):
    start = time.perf_counter()
    for _ in range(times):
        result = function(image)
    return (time.perf_counter() - start) / times * 1000, result


if __name__ == "__main__":
    small = camera_image(0, 0, 0, (6, 1), np.random.default_rng(0))          # 320 x 240
    big = small.repeat(3, axis=0)[:720].repeat(4, axis=1)[:, :1080]          # 1080 x 720, as in 2024
    slow, a = milliseconds(centre_with_loops, big, 3)
    fast, b = milliseconds(centre_with_numpy, big, 50)
    new, _ = milliseconds(rudder_for, small, 500)
    assert np.allclose(a, b), "the two versions must find the same point"
    print(f"2024 method with loops, 1080 x 720:  {slow:8.1f} ms")
    print(f"same method with numpy, 1080 x 720:  {fast:8.1f} ms   ({slow / fast:.0f} times faster, same result)")
    print(f"new steering.py, 320 x 240:          {new:8.1f} ms   ({slow / new:.0f} times faster)")
