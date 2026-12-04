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

## Positioner indexing and workpiece frames

The Position workpiece slider samples only the positioner's authored transform channels, plus external assemblies that are identified as rigidly associated with a named positioner group. It does not replay robot motion. Select a pose, then pick both seam endpoints on the same surface or recognized moving assembly. Endpoints and optional held link orientation are stored in that local frame; changing the positioner pose transforms them into world coordinates and invalidates the program and recommendation. Regenerate before running. Synthetic world-space example lines are cleared when indexing the table.

The slider represents authored animation time, not an independently commanded or calibrated physical positioner angle. This is index-and-weld: the table is stationary during generated seam playback. Continuous coordinated robot/positioner planning remains future work. External workpiece mapping requires visual verification against the actual GLB; independently moving or unclassified objects are not automatically bound to the positioner.

Verification: module syntax parsed; a synthetic 90-degree quaternion track using the repository's Three.js math classes rotated both local-frame seam endpoints correctly, preserved the robot position, invalidated the previous program, and restored the endpoints at reference pose. The actual GLB and browser UI still require local verification.

## Torch orientation constraint

Surface alignment is the default for manually selected seams. Select a tip on J6 or a mapped J6 attachment, then a second point behind the tip on the same straight nozzle axis. The resulting tip-to-rear vector is stored in the link frame. The planner aligns it to the selected surface normal, with optional ±20-degree travel tilt, leaving roll free. Normals are stored in the selected assembly frame and transformed after indexing the positioner. The two endpoint normals must agree within 20 degrees and the straight line must be sufficiently tangent to the surface. This is a planar geometric model; curved or fillet seams require additional surface/angle definitions. The chosen points are approximate and there is no calibrated stickout, standoff, collision, or process qualification. Hold-current-orientation and position-only are separate modes. Generated test lines use position-only when surface alignment was selected because they have no surface normals.

The constrained numerical solver checks position and angular error; angular tolerance is 0.035 rad (about 2 degrees), including the sampled interpolation checks. Synthetic test using repository reconstruction data, approximate first-frame transforms and a synthetic TCP/axis: 3/3 waypoints passed, maximum residual 0.035 mm and 0.004 degrees; reversed orientation was rejected and a perturbed seed converged. Actual torch calibration and browser integration remain unverified.

## Surface-bound recovery examples (supersedes earlier free-space examples)

Select workpiece surface in 3D and click the intended part mesh before defining a seam or generating an example. Both endpoints must belong to the selected mesh. Straight lines are checked with surface probes at intervals no greater than 4 mm, with a 1.5 mm proximity tolerance. Automatic examples generate candidate segments inside mesh triangles (12–75 mm), preserve the selected orientation mode, and test their feasibility. Recovery examples require an initial failure and a passing bounded relocation for the same fixed seam; no free-space fallback is used. Candidate generation is limited and may not discover a recovery. Selected mesh identity is user-confirmed, not semantic CAD weld detection. Surface probes are sampled checks, not continuous geometric certification. The workpiece frame and local normals remain attached when indexing the positioner. Synthetic Three.js checks passed for a valid surface segment, rejection of a segment crossing a gap, rejection of a line floating 20 mm off the surface, and generated candidate containment. Actual mesh selection and a successful on-part recovery must be tested locally.

## Engineering dashboard integration

The commissioning page now includes camera presets, a workflow stage, exact configuration inspection, evaluated placement map (yaw slices), candidate inspection, initial/current/recommended comparison, constraint diagnostics, local engineer approval, separate apply and revalidate actions, cancellation between search/trial batches, uncertainty sensitivity, audit events and JSON evidence export. The ROS engineering dashboard remains accessible separately on port 8765; these browser results are not ROS execution evidence and do not unlock its backend.

Search evaluates up to 32 absolute-grid candidates with a 30-second soft deadline checked between candidate evaluations. The 75-location grid includes the current placement, which is excluded. If the automatic surface example found a valid recovery placement, it is tested first to avoid losing that witness to the search budget. Recommendation minimizes displacement cost among the passing evaluated candidates, not the complete continuous space. Changes to the job invalidate previous authorization and evidence. Applying a recommendation clears the current plan; fresh validation is required before kinematic playback. Approval is bound to the exact local configuration and is a self-declared identity, not authentication.

Optional sensitivity checks run 8 corner combinations and 20 seeded randomized scenarios per source (84 total): base X/Y ±2 mm and yaw ±0.01 rad; fixture world XYZ translations ±2 mm; TCP link-frame XYZ translations ±1 mm. These are separate-source kinematic replanning checks, not the original backend's complete uncertainty model, observed executions, statistical safety certification, or mandatory robustness gate. No fixture rotation, TCP orientation uncertainty or combined-source tests are claimed. Cancellation is cooperative between evaluations; it cannot interrupt a synchronous numerical solve.

Verification: JS syntax parsed; all literal UI IDs resolved, with no duplicate IDs. Synthetic Three.js regression checks passed for nominal directional seam planning, TCP-offset replanning, distant-target rejection, absolute placement grid bounds (74 alternatives from a grid location), stale plan blocking, approval required for application, approval not enabling playback, fresh validation required after application, and stale approval blocking. Actual GLB/browser UI and complete local ROS/Gazebo integration still require local verification.

## Unified presentation workstation (current entry point)

Run `./start_weldx.sh --demo` (or `./start_studio.sh`) and open http://127.0.0.1:8767/. No ROS/Gazebo launch is required for this offline demonstration. The old /commissioning.html route serves the same workstation. The original native ROS launcher remains unchanged when --demo is not supplied; it is not coupled to this demo. The historical animation-only page is retained at /legacy-animation.html for development backup, not linked in the demo UI.

One shared 3D scene and one in-memory job state support six ribbon workspaces: Home (authored demo and new job), Setup (positioner indexing, tool calibration, joint jogging), Path & Program (surface selection, manual seam, reachable and recovery examples, orientation and generation), Simulation (validation, play/pause/stop, speed, progress, joint and TCP values, joint sample table and CSV), Optimization (candidate search, map, approval, application, mandatory revalidation), Analysis & Report (diagnostics, sensitivity, exact configuration and JSON evidence). Switching ribbon workspaces does not reset the job; explicit New commissioning job or Authored demo resets the active program. Joint CSV is numerical kinematic samples, not ABB RAPID or executable controller code.

Presentation sequence: Home → Play animation → New commissioning job → Setup (tip and axis, table pose) → Path & Program (select actual part, choose seam or find recovery example) → Simulation (run only after a pass) or Optimization (search, enter engineer, approve, apply, revalidate) → Simulation → Analysis & Report. For a short presentation, uncertainty trials are optional; they do not certify a placement. No collision or actual ROS/MoveIt execution has been added to this workstation.

Verification at this checkpoint: module syntax parsed, no missing literal UI IDs or duplicate IDs. Mock-DOM regression checks passed for workspace visibility, preservation of the current job during navigation, authored-to-engineering transition, stale playback/CSV blocking, separate approval/application and mandatory revalidation gates. Actual GLB/browser and physical integration are still unverified in this environment. Existing earlier synthetic numerical solver tests remain the evidence for the underlying planner.

## Sampled collision screening (current demonstration)

Simulation and Optimization include an enabled-by-default collision screen. The planner transforms sampled edges from up to 32 triangles per moving robot mesh, including mapped external torch attachments, using the same forward kinematics as the visible robot. AABB broad-phase and double-sided ray/triangle intersection checks test those edges against the selected workpiece and positioner meshes. It screens solved waypoints and quarter-point joint interpolations; if a waypoint intersects, additional IK seeds are tried subject to joint continuity. A detected intersection blocks the program and is included in the placement evaluation and evidence. A 3 mm intended-contact exception applies only to J6 intersections near the selected TCP on the selected workpiece. Manual pose screening is available under Setup after selecting a workpiece. Toggling screening invalidates the prior program. Disabling it is for position/kinematic diagnosis only.

This is a sampled mesh-edge screen, not a complete collision detector: it can miss intersections, containment, unsampled motion, self-collision, enclosure or other unlisted obstacles. It does not prove clearance, assess the unplanned approach/retreat, or validate physical safety. Uncertainty trials screen against the nominal visible obstacle geometry, not a perturbed fixture mesh. Contact exception is approximate and assumes the TCP was correctly selected. Actual GLB runtime, collision coverage, performance, and recovery remain unverified. Synthetic Three.js checks passed for a segment crossing a plane, a nonintersecting segment, the selected TCP contact exception and rejection of upstream-link contact; JS syntax and literal UI identifier checks passed.
