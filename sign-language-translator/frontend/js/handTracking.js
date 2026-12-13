import { predictLetter } from "./api.js";

const visionUrl = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.21";
const stableSamples = 3;

export function startHandTracking(video, onLetter, onStatus, language) {
    // Ignore pending responses when the language or training target changes.
    // Keep the loaded MediaPipe instance for the next prediction.
    let capture = new AbortController();
    let stopped = false;

    async function track() {
        let landmarker;
        try {
            onStatus("Загружаем распознавание жестов…");
            const { FilesetResolver, HandLandmarker } = await import(visionUrl + "/vision_bundle.mjs");
            const vision = await FilesetResolver.forVisionTasks(visionUrl + "/wasm");
            if (stopped) return;
            landmarker = await HandLandmarker.createFromOptions(vision, {
                baseOptions: { modelAssetPath: "/hand-landmarker.task" },
                runningMode: "VIDEO",
                numHands: 2,
            });

            const canvas = document.createElement("canvas");
            const context = canvas.getContext("2d");
            let lastCapture;
            let lastVideoTime = -1;
            let candidate = null;
            let consecutive = 0;
            let submitted = false;
            let emptySamples = 0;

            while (!stopped) {
                await new Promise((resolve) => setTimeout(resolve, 180));
                if (stopped) return;
                if (capture !== lastCapture) {
                    candidate = null;
                    consecutive = 0;
                    emptySamples = 0;
                    submitted = false;
                    lastCapture = capture;
                }
                const { signal } = capture;
                if (video.readyState < 2 || video.currentTime === lastVideoTime) continue;
                lastVideoTime = video.currentTime;
                if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                }
                // Mirror landmarks just like the preview and the Python collector.
                context.setTransform(-1, 0, 0, 1, canvas.width, 0);
                context.drawImage(video, 0, 0);
                const { landmarks } = landmarker.detectForVideo(canvas, performance.now());
                if (landmarks.length !== 1) {
                    candidate = null;
                    consecutive = 0;
                    emptySamples = landmarks.length === 0 ? emptySamples + 1 : 0;
                    if (emptySamples >= 2) submitted = false;
                    onStatus(landmarks.length > 1 ? "Оставь в кадре одну руку." : "Покажи руку в центре кадра.");
                    continue;
                }
                emptySamples = 0;
                if (submitted) continue;
                const points = landmarks[0].map(({ x, y, z }) => ({ x, y, z }));
                try {
                    const label = await predictLetter(points, language, signal);
                    if (signal.aborted) continue;
                    consecutive = label === candidate ? consecutive + 1 : 1;
                    candidate = label;
                    if (consecutive >= stableSamples) {
                        submitted = true;
                        onLetter(label);
                        onStatus("Распознано «" + label + "». Убери руку для следующей буквы.", label);
                    } else {
                        onStatus("Удерживай жест.");
                    }
                } catch (error) {
                    if (signal.aborted) continue;
                    candidate = null;
                    consecutive = 0;
                    onStatus(error.message || "Не удалось получить ответ от сервера.");
                }
            }
        } catch {
            if (!stopped) {
                onStatus("Распознавание не запустилось. Проверь интернет и включи камеру заново.");
            }
        } finally {
            landmarker?.close();
        }
    }

    track();
    return {
        reset(nextLanguage) {
            capture.abort();
            capture = new AbortController();
            language = nextLanguage;
        },
        stop() {
            stopped = true;
            capture.abort();
        },
    };
}
