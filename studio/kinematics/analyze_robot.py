import json
import struct
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path.cwd()
SOURCE = ROOT / "assets_vnext/source/WELD-X_final.glb"
OUTPUT = ROOT / ".runtime/kinematics/robot_analysis.json"

with SOURCE.open("rb") as f:
    f.read(12)

    size, kind = struct.unpack("<II", f.read(8))
    d = json.loads(f.read(size))

    size, kind = struct.unpack("<II", f.read(8))
    binary = f.read(size)

nodes = d["nodes"]

def accessor(index):
    a = d["accessors"][index]
    v = d["bufferViews"][a["bufferView"]]

    components = {
        "SCALAR": 1,
        "VEC2": 2,
        "VEC3": 3,
        "VEC4": 4
    }[a["type"]]

    assert a["componentType"] == 5126

    offset = (
        v.get("byteOffset", 0)
        + a.get("byteOffset", 0)
    )

    stride = v.get("byteStride", components * 4)

    return np.array([
        struct.unpack_from(
            "<" + "f" * components,
            binary,
            offset + i * stride
        )
        for i in range(a["count"])
    ])

anim = d["animations"][0]
tracks = {}

for ch in anim["channels"]:
    target = ch["target"]
    sampler = anim["samplers"][ch["sampler"]]

    tracks[
        target["node"], target["path"]
    ] = (
        accessor(sampler["input"]).ravel(),
        accessor(sampler["output"])
    )

ids = [195, 204, 214, 218, 221, 224]

times = tracks[(195, "rotation")][0]
count = len(times)

def values(idx, prop, default):
    if (idx, prop) in tracks:
        t, v = tracks[(idx, prop)]

        if len(t) != count or not np.allclose(t, times):
            raise ValueError("Animation timelines differ")

        return v

    return np.tile(
        nodes[idx].get(prop, default),
        (count, 1)
    )

def transforms(idx):
    if idx is None:
        return np.tile(np.eye(4), (count, 1, 1))

    t = values(idx, "translation", [0, 0, 0])
    q = values(idx, "rotation", [0, 0, 0, 1])

    result = np.tile(np.eye(4), (count, 1, 1))
    result[:, :3, :3] = Rotation.from_quat(q).as_matrix()
    result[:, :3, 3] = t

    return result

report = []

print("=" * 75)
print("WELD-X KINEMATIC RECONSTRUCTION")
print("=" * 75)
print("Samples:", count)

for j, child in enumerate(ids):
    parent = ids[j - 1] if j else None

    P = transforms(parent)
    C = transforms(child)

    relative = np.linalg.inv(P) @ C

    delta = relative @ np.linalg.inv(relative[0])

    rotations = delta[:, :3, :3]
    translations = delta[:, :3, 3]

    vectors = Rotation.from_matrix(
        rotations
    ).as_rotvec()

    moving = np.linalg.norm(vectors, axis=1) > 0.01

    if not np.any(moving):
        print("Joint", j + 1, ": insufficient motion")
        continue

    _, singular, vh = np.linalg.svd(
        vectors[moving],
        full_matrices=False
    )

    axis = vh[0]

    angles = np.unwrap(vectors @ axis)
    degrees = np.degrees(angles)

    axis_error = np.linalg.norm(
        vectors - angles[:, None] * axis,
        axis=1
    )

    A = (np.eye(3) - rotations).reshape(-1, 3)
    b = translations.reshape(-1)

    pivot, _, _, _ = np.linalg.lstsq(
        A, b, rcond=1e-3
    )

    predicted = np.einsum(
        "nij,j->ni",
        np.eye(3) - rotations,
        pivot
    )

    errors = np.linalg.norm(
        predicted - translations,
        axis=1
    )

    rms_mm = float(
        np.sqrt(np.mean(errors ** 2)) * 1000
    )

    max_mm = float(errors.max() * 1000)

    axis_rms_deg = float(np.degrees(
        np.sqrt(np.mean(axis_error ** 2))
    ))

    result = {
        "joint": j + 1,
        "parent": (
            nodes[parent]["name"]
            if parent is not None
            else "robot_root"
        ),
        "child": nodes[child]["name"],
        "axis_candidate": axis.tolist(),
        "pivot_candidate_m": pivot.tolist(),
        "minimum_angle_deg": float(degrees.min()),
        "maximum_angle_deg": float(degrees.max()),
        "axis_rms_error_deg": axis_rms_deg,
        "pivot_rms_error_mm": rms_mm,
        "pivot_max_error_mm": max_mm
    }

    report.append(result)

    print(f"\nJOINT {j + 1}")
    print("Parent:", result["parent"])
    print("Child:", result["child"])
    print("Axis:", np.round(axis, 5))
    print("Pivot:", np.round(pivot, 5), "m")

    print(
        "Angle range:",
        round(degrees.min(), 2),
        "to",
        round(degrees.max(), 2),
        "deg"
    )

    print(
        "Axis RMS error:",
        round(axis_rms_deg, 4), "deg"
    )

    print(
        "Pivot RMS error:",
        round(rms_mm, 3), "mm"
    )

    print(
        "Pivot maximum error:",
        round(max_mm, 3), "mm"
    )

OUTPUT.write_text(json.dumps(report, indent=2))

print("\nAnalysis saved:", OUTPUT)
