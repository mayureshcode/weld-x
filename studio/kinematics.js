import * as THREE from "three";

export async function installKinematics(
    model, mixer, action, setPlaying
) {
    const response = await fetch("./robot_analysis.json");

    if (!response.ok) {
        throw new Error("Kinematic parameters unavailable");
    }

    const analysis = await response.json();

    const names = [
        "_23", "_27", "_30",
        "_33", "_35", "_36"
    ];

    const root = model.getObjectByName(
        "WELDX_ROBOT_ROOT"
    );

    if (!root) {
        throw new Error("Robot root not found");
    }

    const links = names.map(
        name => root.getObjectByName(name)
    );

    if (
        links.some(link => !link) ||
        links.some(link => link.parent !== root) ||
        analysis.length !== 6
    ) {
        throw new Error("Unexpected robot hierarchy");
    }

    // Capture the first authored reference pose.
    action.reset().play();
    mixer.setTime(0);
    root.updateMatrixWorld(true);

    links.forEach(link => link.updateMatrix());

    const reference = links.map(
        link => link.matrix.clone()
    );

    const relative = reference.map(
        (matrix, i) => i === 0
            ? matrix.clone()
            : reference[i-1].clone()
                .invert().multiply(matrix)
    );

    const angles = Array(6).fill(0);

    let manual = false;

    const panel = document.createElement("div");

    panel.style.cssText = `
        position:absolute;
        left:25px;
        top:120px;
        width:265px;
        padding:18px;
        background:#171b22f0;
        border:1px solid #424952;
        border-radius:10px;
        z-index:25;
        max-height:65vh;
        overflow:auto;
    `;

    panel.innerHTML = `
        <h3 style="color:#ffb526;margin-top:0">
            ROBOT CONTROL
        </h3>

        <div style="display:flex;gap:5px">
            <button id="wx-auto">Auto</button>
            <button id="wx-manual">Manual</button>
        </div>

        <p id="wx-mode" style="color:#ffb526">
            AUTHORED MOTION
        </p>

        <div id="wx-sliders"></div>

        <button id="wx-home"
            style="width:100%;margin-top:12px">
            Return to reference pose
        </button>

        <p style="font-size:11px;color:#aaa">
            Reconstructed forward kinematics.
            Visual control only. Not ROS-controlled
            or collision validated.
        </p>
    `;

    document.body.appendChild(panel);

    const sliderBox = panel.querySelector("#wx-sliders");

    const sliders = [];
    const readouts = [];

    const labels = [
        "Base rotation",
        "Shoulder",
        "Elbow",
        "Forearm",
        "Wrist bend",
        "Wrist rotation"
    ];

    function updateRobot() {
        let parent = new THREE.Matrix4();

        for (let i=0; i<6; i++) {
            const info = analysis[i];

            const axis = new THREE.Vector3(
                ...info.axis_candidate
            ).normalize();

            const pivot = new THREE.Vector3(
                ...info.pivot_candidate_m
            );

            const angle = THREE.MathUtils.degToRad(
                angles[i]
            );

            const translateTo = new THREE.Matrix4()
                .makeTranslation(
                    pivot.x, pivot.y, pivot.z
                );

            const rotation = new THREE.Matrix4()
                .makeRotationAxis(axis, angle);

            const translateBack = new THREE.Matrix4()
                .makeTranslation(
                    -pivot.x, -pivot.y, -pivot.z
                );

            const delta = translateTo
                .multiply(rotation)
                .multiply(translateBack);

            const pose = parent.clone()
                .multiply(delta)
                .multiply(relative[i]);

            pose.decompose(
                links[i].position,
                links[i].quaternion,
                links[i].scale
            );

            links[i].updateMatrix();

            parent = pose;

            readouts[i].textContent =
                angles[i].toFixed(1) + "°";
        }

        root.updateMatrixWorld(true);
    }

    function setManual() {
        manual = true;

        setPlaying(false);
        mixer.stopAllAction();

        angles.fill(0);

        sliders.forEach(s => {
            s.disabled = false;
            s.value = 0;
        });

        document.getElementById("wx-mode")
            .textContent = "MANUAL KINEMATIC CONTROL";

        for (const id of ["play", "restart", "timeline", "speed"]) {
            document.getElementById(id).disabled = true;
        }

        updateRobot();
    }

    function setAuto() {
        manual = false;

        setPlaying(false);

        action.reset().play();
        mixer.setTime(0);

        sliders.forEach(s => {
            s.disabled = true;
            s.value = 0;
        });

        readouts.forEach(r => r.textContent = "—");

        document.getElementById("wx-mode")
            .textContent = "AUTHORED MOTION";

        for (const id of ["play", "restart", "timeline", "speed"]) {
            document.getElementById(id).disabled = false;
        }
    }

    analysis.forEach((info,i) => {
        const row = document.createElement("div");

        row.style.marginTop = "12px";

        row.innerHTML = `
            <div style="font-size:13px">
                J${i+1} — ${labels[i]}
                <span style="float:right;color:#ffb526">
                    —
                </span>
            </div>
            <input type="range" step="0.1"
                min="${Math.floor(Math.min(
                    info.minimum_angle_deg,0
                ))}"
                max="${Math.ceil(Math.max(
                    info.maximum_angle_deg,0
                ))}"
                value="0" disabled>
        `;

        const slider = row.querySelector("input");
        const readout = row.querySelector("span");

        sliders.push(slider);
        readouts.push(readout);

        slider.oninput = () => {
            if (!manual) return;

            angles[i] = Number(slider.value);
            updateRobot();
        };

        sliderBox.appendChild(row);
    });

    panel.querySelector("#wx-auto").onclick = setAuto;

    panel.querySelector("#wx-manual").onclick = setManual;

    panel.querySelector("#wx-home").onclick = () => {
        if (!manual) setManual();

        angles.fill(0);

        sliders.forEach(slider => slider.value = 0);

        updateRobot();
    };

    console.log("WELD-X kinematic controller installed");
}
