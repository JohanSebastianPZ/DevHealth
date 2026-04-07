const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const statusText = document.getElementById("status");

let calibracion = 0;

// 🎥 Activar cámara
navigator.mediaDevices.getUserMedia({ video: true }).then((stream) => {
    video.srcObject = stream;
});

// 🧠 Configurar MediaPipe
const pose = new Pose({
    locateFile: (file) => {
        return `https://cdn.jsdelivr.net/npm/@mediapipe/pose/${file}`;
    },
});

pose.setOptions({
    modelComplexity: 0,
    smoothLandmarks: true,
    minDetectionConfidence: 0.5,
    minTrackingConfidence: 0.5,
});

// 🎯 Procesamiento
pose.onResults((results) => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    if (results.poseLandmarks) {
        drawConnectors(ctx, results.poseLandmarks, POSE_CONNECTIONS);
        drawLandmarks(ctx, results.poseLandmarks);

        const nariz = results.poseLandmarks[0];
        const hombroIzq = results.poseLandmarks[11];
        const hombroDer = results.poseLandmarks[12];

        const hombrosY = (hombroIzq.y + hombroDer.y) / 2;
        const distancia = hombrosY - nariz.y;

        let estado = "BUENA POSTURA 🟢";

        if (calibracion > 0 && distancia < calibracion * 0.75) {
            estado = "MALA POSTURA 🔴";
        }

        statusText.innerText = estado;
    }
});

// 🔄 Loop
async function detectar() {
    await pose.send({ image: video });
    requestAnimationFrame(detectar);
}

video.onloadeddata = () => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    detectar();
};

// ⌨️ Calibración con tecla C
document.addEventListener("keydown", (e) => {
    if (e.key === "c") {
        calibracion = 0.15; // valor base inicial (se ajustará dinámicamente)
        console.log("📏 Calibrado");
    }
});
