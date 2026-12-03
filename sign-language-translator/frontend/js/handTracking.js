import { predictLetter } from "./api.js";

const visionUrl = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.21";
const sampleInterval = 180;
const stableSamples = 3;

export function startHandTracking(video, onLetter, onStatus) {
    const controller = new AbortController();
    const { signal } = controller;

    async function track() {
        let landmarker;
        try {
            onStatus("Загружаем распознавание жестов…");
            const { FilesetResolver, HandLandmarker } = await import(visionUrl + "/vision_bundle.mjs");
            const vision = await FilesetResolver.forVisionTasks(visionUrl + "/wasm");
            if (signal.aborted) return;
            landmarker = await HandLandmarker.createFromOptions(vision, {
                baseOptions: { modelAssetPath: "/hand-landmarker.task" },
                runningMode: "VIDEO",
                numHands: 2,
            });

            const canvas = document.createElement("canvas");
            const context = canvas.getContext("2d");
            let lastVideoTime = -1;
            let candidate = null;
            let consecutive = 0;
            let submitted = false;
            let emptySamples = 0;

            while (!signal.aborted) {
                if (video.readyState >= 2 && video.currentTime !== lastVideoTime) {
                    lastVideoTime = video.currentTime;
                    if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
                        canvas.width = video.videoWidth;
                        canvas.height = video.videoHeight;
                    }
                    // Match the horizontal flip used when recording the training data.
                    context.setTransform(-1, 0, 0, 1, canvas.width, 0);
                    context.drawImage(video, 0, 0);
                    const { landmarks } = landmarker.detectForVideo(canvas, performance.now());

                    if (landmarks.length === 1) {
                        emptySamples = 0;
                    }
                    if (landmarks.length === 1 && !submitted) {
                        try {
                            const points = landmarks[0].map(({ x, y, z }) => ({ x, y, z }));
                            const label = await predictLetter(points, signal);
                            if (signal.aborted) return;

                            consecutive = label === candidate ? consecutive + 1 : 1;
                            candidate = label;
                            if (consecutive >= stableSamples) {
                                submitted = true;
                                onLetter(label);
                            }
                            onStatus(consecutive >= stableSamples
                                ? "Добавлено: " + label + ". Убери руку для следующей буквы."
                                : "Удерживай жест.");
                        } catch {
                            if (signal.aborted) return;
                            candidate = null;
                            consecutive = 0;
                            onStatus("Не удалось получить ответ от сервера. Повторяем…");
                        }
                    } else if (landmarks.length !== 1) {
                        candidate = null;
                        consecutive = 0;
                        emptySamples = landmarks.length === 0 ? emptySamples + 1 : 0;
                        if (emptySamples >= 2) submitted = false;
                        onStatus(landmarks.length === 0
                            ? "Покажи руку в центре кадра."
                            : "Оставь в кадре одну руку.");
                    }
                }
                await new Promise((resolve) => setTimeout(resolve, sampleInterval));
            }
        } catch {
            if (!signal.aborted) {
                onStatus("Распознавание не запустилось. Проверь интернет и включи камеру заново.");
            }
        } finally {
            landmarker?.close();
        }
    }

    track();
    return () => controller.abort();
}
