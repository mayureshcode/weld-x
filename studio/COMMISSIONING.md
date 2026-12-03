# WELD-X kinematic commissioning demonstrator

Run `./start_studio.sh`, then visit http://127.0.0.1:8767/commissioning.html.
The original authored animation remains available at the root URL.
The source GLB must already exist locally at assets_vnext/source/WELD-X_final.glb.

## Presentation flow

1. Play authored demo, then select New program.
2. Select the visible torch tip on a moving link. Verify the chosen TCP. The wrist marker is only an illustrative fallback.
3. Pick two points on the workpiece, or use Reachable example for a generated numerical test line.
4. Generate program; inspect sampled waypoint validation and tracking residual.
5. Run program only if it passes. Calculated joint angles and TCP come from the same forward model as the displayed robot.
6. Find recovery example to discover a numerical test case with initial failure and a passing relocated base. Generate program again, then Find recommended position.
7. Approve & revalidate; run only after a fresh pass. The world-space seam is unchanged.

The examples are generated test lines, not certified workpiece weld seams. A numerical search failure means no solution was found within the tested bounds and solver budget; it is not a mathematical proof of unreachable geometry.

## Validation scope

- Six reconstructed revolute joints; observed animation angle ranges only.
- Sampled Cartesian positions, optional held link orientation, joint continuity, and interpolated seam error checks.
- Search over absolute original-installation offsets of up to 0.2 m in X/Y and 0.3 rad in yaw. Candidates tested in displacement-cost order; first passing candidate is recommended, not a globally optimized result.
- No collision geometry checks, approach/retreat planning, physics, ROS actuation, physical welding, calibrated torch orientation, robustness certification, or production safety claims. This separate browser mode does not modify the existing backend execution authorization.
- Playback starts at the first solved seam pose; it is not a validated approach trajectory.

## Verification at this checkpoint

JavaScript module syntax was parsed. The actual solver functions were exercised with the repository's Three.js r160 math classes, stored reconstruction data, rounded first-frame transforms from the development logs, and a synthetic TCP (not the physical torch tip). A nominal three-waypoint path passed with 0.046 mm maximum residual, an intentionally distant target failed, and a six-waypoint recovery test passed after a +0.2 m X relocation (0/6 before, 6/6 after; 0.037 mm maximum residual). An optional orientation-hold example also passed. These are synthetic numerical checks, not end-to-end browser or Gazebo validation. The actual GLB and local browser rendering must still be verified on the developer's laptop.
