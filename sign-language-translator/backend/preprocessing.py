import math
import numpy as np


def normalize_landmarks(hand):
    wrist = hand[0]
    middle_base = hand[9]

    dx = middle_base.x - wrist.x
    dy = middle_base.y - wrist.y
    dz = middle_base.z - wrist.z

    scale = math.sqrt(dx**2 + dy**2)

    if scale < 1e-6:
        return None

    features = []

    for point in hand:
        x = (point.x - wrist.x) / scale
        y = (point.y - wrist.y) / scale
        z = (point.z - wrist.z) / scale

        features.append(x)
        features.append(y)
        features.append(z)

    return features



COORDINATE_COLUMNS = [
    f"{axis}{point}"
    for point in range(21)
    for axis in ("x", "y", "z")
]


def landmark_distance(frame, a, b):
    dx = frame[f"x{a}"] - frame[f"x{b}"]
    dy = frame[f"y{a}"] - frame[f"y{b}"]
    dz = frame[f"z{a}"] - frame[f"z{b}"]
    return np.sqrt(dx**2 + dy**2 + dz**2)


def finger_straightness(frame, mcp, pip, dip, tip):
    direct = landmark_distance(frame, mcp, tip)
    length = (
        landmark_distance(frame, mcp, pip)
        + landmark_distance(frame, pip, dip)
        + landmark_distance(frame, dip, tip)
    )
    return direct / (length + 1e-8)


def build_features(frame):
    features = frame[COORDINATE_COLUMNS].copy()

    features["index_middle_distance"] = landmark_distance(features, 8, 12)
    features["tip_dx"] = features["x8"] - features["x12"]
    features["middle_dx"] = features["x7"] - features["x11"]
    features["fingers_crossed"] = (
        features["tip_dx"] * features["middle_dx"] < 0
    ).astype(int)

    features["index_straightness"] = finger_straightness(features, 5, 6, 7, 8)
    features["middle_straightness"] = finger_straightness(features, 9, 10, 11, 12)
    features["pinky_straightness"] = finger_straightness(features, 17, 18, 19, 20)

    return features