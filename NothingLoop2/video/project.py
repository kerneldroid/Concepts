import numpy as np
from scipy.spatial.transform import Rotation

from sequence import index, pose


def project(f, j, points):
    w, _st, items = pose(f, index(f))
    _name, angles, foff, offset = items[j]
    obj = (
        Rotation.from_euler("xyz", angles, degrees=True).apply(
            np.asarray(points) - foff
        )
        + offset
    )
    dist = w * (83 if w > 185 else 64) / 36
    return np.array([960.0, 540.0]) + obj[:, :2] * [1920 / w, -1920 / w] / (
        1 - obj[:, 2:] / dist
    )
