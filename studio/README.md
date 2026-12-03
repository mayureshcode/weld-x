# WELD-X Interactive Kinematics Studio

## Development checkpoint — December 3, 2026

### Implemented features

- Interactive visualization of the latest WELD-X workcell.
- Original 113.92-second authored welding animation.
- Robot and positioner animation playback.
- Timeline control and adjustable playback speed.
- Read-only ROS 2 joint telemetry and TCP feedback.
- Automatic kinematic reconstruction from GLB animation.
- Analysis of 2711 animation samples.
- Six candidate revolute joint axes and pivots.
- Interactive forward kinematics and manual joint control.

### Reconstruction results

| Joint | RMS positional residual |
|-------|-------------------------|
| J1 | 0.000 mm |
| J2 | 0.014 mm |
| J3 | 0.031 mm |
| J4 | 0.042 mm |
| J5 | 0.079 mm |
| J6 | 0.081 mm |

These are animation reconstruction residuals,
not measurements of physical robot accuracy.

### Launch

Run from the repository root:

    ./start_studio.sh

Open http://127.0.0.1:8767

The original GLB must be available at:

    assets_vnext/source/WELD-X_final.glb

For optional reference robot telemetry, source
the ROS 2 Jazzy and WELD-X workspace environments,
set ROS_DOMAIN_ID=189, and run:

    python3 studio/telemetry.py

### Current limitations

- Manual visual joint control requires local verification.
- Custom robot is not yet driven by ROS 2 joint states.
- Reference robot telemetry is independent of GLB animation.
- Custom URDF and collision geometry remain pending.
- Physical welding and industrial safety are not validated.

### Next milestone

Integrate reconstructed custom robot kinematics into
ROS 2, Gazebo Harmonic and MoveIt 2.
