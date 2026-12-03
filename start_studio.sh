#!/usr/bin/env bash

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

mkdir -p .runtime/animation_studio

cp studio/index.html .runtime/animation_studio/
cp studio/commissioning.html .runtime/animation_studio/
cp studio/kinematics.js .runtime/animation_studio/
cp studio/telemetry.py .runtime/animation_studio/
cp studio/robot_analysis.json .runtime/animation_studio/

ln -sfn "$ROOT/dashboard/vendor" \
.runtime/animation_studio/vendor

ln -sfn "$ROOT/assets_vnext/source/WELD-X_final.glb" \
.runtime/animation_studio/workcell.glb

echo "======================================"
echo "WELD-X Interactive Kinematics Studio"
echo "Animation: http://127.0.0.1:8767"
echo "Commissioning: http://127.0.0.1:8767/commissioning.html"
echo "======================================"

exec python3 -m http.server 8767 \
--bind 127.0.0.1 \
--directory .runtime/animation_studio
