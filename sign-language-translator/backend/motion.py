"""Small trajectory recognizer for letters missing from the single-frame CSVs.

The browser sends a short, mirrored clip of one hand. Directions are in
preview coordinates, with positive y downwards. This is a geometric heuristic,
not a trained sequence classifier. Reject unclear shapes or insufficient motion.
"""
import numpy as np

from backend.alphabets import Language
from backend.schemas import Landmark


def _zigzag(x, y):
    """Two horizontal strokes separated by a change of direction and a drop."""
    if np.ptp(y) < 0.42 or np.ptp(x) < 0.26:
        return False
    # Both mirrored and unmirrored drawings are accepted.
    for direction in (x, -x):
        for i in range(1, len(x) - 2):
            if direction[i] - min(direction[:i]) < 0.18:
                continue
            for j in range(i + 1, len(x) - 1):
                if (direction[i] - direction[j] > 0.16
                        and max(direction[j + 1:]) - direction[j] > 0.18
                        and y[j] - y[i] > 0.12):
                    return True
    return False


def _turn(points):
    """Rotation of the palm in the image plane or about its long axis."""
    axis = points[:, 9] - points[:, 0]
    across = points[:, 5] - points[:, 17]
    roll = np.unwrap(np.arctan2(axis[:, 0], -axis[:, 1]))
    twist = np.unwrap(np.arctan2(across[:, 2], across[:, 0]))
    return max(np.ptp(roll), np.ptp(twist))


def predict_motion(language: Language, frames: list[list[Landmark]]) -> str | None:
    points = np.array([[(p.x, p.y, p.z) for p in hand] for hand in frames])
    if not np.isfinite(points).all() or np.abs(points).max() > 5:
        return None
    # Smooth tracking jitter and measure displacement in palm lengths.
    points = (points[:-2] + 2 * points[1:-1] + points[2:]) / 4
    sizes = np.linalg.norm(points[:, 9] - points[:, 0], axis=1)
    scale = np.median(sizes)
    if scale < 0.015 or sizes.min() < 0.45 * scale or sizes.max() > 2 * scale:
        return None
    points /= scale
    start = points[:max(2, len(points) // 4)].mean(axis=0)
    # Determine extended fingers at the beginning, before the wrist moves.
    tips = start[[8, 12, 16, 20]]
    bases = start[[5, 9, 13, 17]]
    index, middle, ring, pinky = (bases[:, 1] - tips[:, 1] > 0.32)
    x, y = points[:, 8, :2].T
    dx = x[-2:].mean() - x[:2].mean()
    dy = y[-2:].mean() - y[:2].mean()

    if language == "ASL":
        if index and not (middle or ring or pinky) and _zigzag(x, y):
            return "Z"
        if pinky and not (index or middle or ring):
            # Descend with the little finger, then curve up to finish J.
            u, v = points[:, 20, :2].T
            bottom = int(np.argmax(v))
            if (v[bottom] - v[0] > 0.38 and v[bottom] - v[-1] > 0.12
                    and np.ptp(u) > 0.22):
                return "J"
        return None

    if index and not (middle or ring or pinky):
        if _zigzag(x, y):
            return "З"
        # The thumb is extended for the hard and soft signs.
        if (np.linalg.norm(start[4] - start[5]) > 0.52
                and abs(dx) > 0.38 and abs(dx) > abs(dy)):
            return "Ъ" if dx > 0 else "Ь"
    if index and middle and not pinky:
        if not ring:
            # For К the fingers dip relative to the wrist. For Ц the whole
            # hand moves down with two fingers held upright.
            relative = y - points[:, 0, 1]
            if relative.max() - relative[0] > 0.36:
                return "К"
        if dy > 0.4 and dy > abs(dx) and points[-1, 0, 1] - points[0, 0, 1] > 0.25:
            return "Щ" if ring else "Ц"
    if not (index or middle) and _turn(points) > 0.42:
        if ring and pinky:
            return "Й"
        if not (ring or pinky):
            return "Ё"
    return None
