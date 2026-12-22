"""A small pool on the computer, to test steering.py without the boat.

Run:  python simulate.py          -> tests many starts at 5, 10, 15 and 20 m, saves simulation.png
"""
import math

import numpy as np

from steering import CAMERA_ANGLE, rudder_for

W, H = 320, 240                    # size of the camera image, in pixels
FOCAL = W / 2 / math.tan(math.radians(CAMERA_ANGLE / 2))
CAMERA_HEIGHT = 0.3                # metres above the water
TARGET = 0.6                         # width of the red target, in metres
SPEED = 1.0                        # metres per second: the speed I aimed for in 2024
TURN = 1.0                         # how fast the boat turns for a given rudder angle (a guess)
CLOSE_ENOUGH = 0.5                 # metres, from my 2024 requirements


def camera_image(x, y, heading, target, rng):
    """What the boat sees: green water, white reflections, noise and a red target."""
    image = np.empty((H, W, 3))
    image[:] = (30, 140, 125)
    image[: H // 2] = (200, 205, 200)                                  # wall above the water
    for _ in range(12):                                                # reflections on the water
        r, c = rng.integers(H // 2, H - 4), rng.integers(0, W - 12)
        image[r:r + 2, c:c + 10] = (240, 245, 240)
    dx, dy = target[0] - x, target[1] - y
    ahead = dx * math.cos(heading) + dy * math.sin(heading)
    right = dx * math.sin(heading) - dy * math.cos(heading)
    if ahead > 0.2:
        size = FOCAL * TARGET / ahead
        col, row = W / 2 + FOCAL * right / ahead, H / 2 + FOCAL * CAMERA_HEIGHT / ahead
        rr, cc = np.mgrid[0:H, 0:W]
        far = np.hypot(cc - col, (rr - row) * 1.6)                     # the target looks flat on the water
        image[(far < size / 2) & (far > size / 4)] = (205, 45, 35)
    return np.clip(image + rng.normal(0, 8, image.shape), 0, 255).astype(np.uint8)


def trip(distance, seed, dt=0.2):
    """One trip. Return (closest distance to the target, list of positions)."""
    rng = np.random.default_rng(seed)
    x = y = 0.0
    heading = math.radians(rng.uniform(-90, 90))                       # often the target is out of sight at first
    target, last, path = (distance, 0.0), 0.0, [(0.0, 0.0)]
    best = distance
    for _ in range(int(3 * distance / SPEED / dt)):
        rudder, angle = rudder_for(camera_image(x, y, heading, target, rng), last)
        if angle is not None:
            last = angle
        push = rng.normal(0, 0.05)                                     # small waves
        heading -= (TURN * math.radians(rudder) + push) * dt
        x, y = x + SPEED * math.cos(heading) * dt, y + SPEED * math.sin(heading) * dt
        path.append((x, y))
        best = min(best, math.hypot(target[0] - x, target[1] - y))
        if best < CLOSE_ENOUGH:
            break
    return best, path


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, distance in zip(axes.flat, (5, 10, 15, 20)):
        trips = [trip(distance, seed) for seed in range(50)]
        ok = sum(best < CLOSE_ENOUGH for best, _ in trips)
        print(f"{distance:2} m: {ok}/50 trips reach the target (less than {CLOSE_ENOUGH} m away)")
        for _, path in trips:
            ax.plot(*zip(*path), color="tab:blue", alpha=0.35, lw=1)
        ax.plot(distance, 0, "o", color="red", ms=9)
        ax.set_title(f"Target at {distance} m: {ok}/50 trips")
        ax.set_xlabel("metres")
        ax.set_ylabel("metres")
        ax.set_aspect("equal", "datalim")
    fig.tight_layout()
    fig.savefig("images/simulation.png", dpi=110)
