"""The brain of the boat: image in, rudder angle out. No Raspberry Pi needed, so it can be tested anywhere."""
import math

import numpy as np

CAMERA_ANGLE = 54          # how wide the camera sees, in degrees (Raspberry Pi camera)
MAX_RUDDER = 35            # the rudder never turns more than this, in degrees


def red_pixels(image, step=2):
    """Rows and columns of the pixels that are clearly red. We only look at 1 pixel out of `step`."""
    small = image[::step, ::step].astype(int)
    r, g, b = small[..., 0], small[..., 1], small[..., 2]
    rows, cols = np.nonzero((r > 110) & (r > 1.6 * g) & (r > 1.6 * b))
    return rows * step, cols * step


def find_target(image, min_pixels=3):
    """The centre of the red pixels (column, row), or None if there is no target."""
    rows, cols = red_pixels(image)
    if len(cols) < min_pixels:
        return None
    return cols.mean(), rows.mean()


def angle_to(column, width):
    """Angle between straight ahead and the target. Negative = left, positive = right."""
    half = width / 2
    return math.degrees(math.atan((column - half) / half * math.tan(math.radians(CAMERA_ANGLE / 2))))


def rudder_for(image, last_angle=0.0):
    """Return (rudder angle, target angle). If the target is lost, turn towards where it was last seen."""
    target = find_target(image)
    if target is None:
        return math.copysign(MAX_RUDDER, last_angle), None
    angle = angle_to(target[0], image.shape[1])
    return max(-MAX_RUDDER, min(MAX_RUDDER, 1.5 * angle)), angle
