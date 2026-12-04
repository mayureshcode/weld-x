#!/usr/bin/env bash
# Single-workstation demonstration. No ROS process or physical motion commanded.
set -Eeuo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
SOURCE="$ROOT/assets_vnext/source/WELD-X_final.glb"
[[ -s "$SOURCE" ]] || { echo "Missing workcell GLB: $SOURCE" >&2; exit 2; }
[[ -s "$ROOT/studio/robot_analysis.json" ]] || { echo "Missing reconstructed robot parameters" >&2; exit 2; }
[[ -s "$ROOT/dashboard/vendor/three.module.min.js" ]] || { echo "Missing bundled Three.js" >&2; exit 2; }
PORT="${WELDX_DEMO_PORT:-8767}"
RUNTIME="$ROOT/.runtime/animation_studio"
mkdir -p "$RUNTIME"
cp studio/commissioning.html "$RUNTIME/index.html"
cp studio/commissioning.html "$RUNTIME/commissioning.html"
# Keep historical animation viewer available as a backup, not the default UI.
cp studio/index.html "$RUNTIME/legacy-animation.html"
cp studio/kinematics.js studio/telemetry.py studio/robot_analysis.json "$RUNTIME/"
ln -sfn "$ROOT/dashboard/vendor" "$RUNTIME/vendor"
ln -sfn "$SOURCE" "$RUNTIME/workcell.glb"
echo "WELD-X | Unified offline commissioning workstation"
echo "Open http://127.0.0.1:$PORT/"
echo "Kinematic simulation only. Original ROS launcher is unchanged."
exec python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$RUNTIME"
