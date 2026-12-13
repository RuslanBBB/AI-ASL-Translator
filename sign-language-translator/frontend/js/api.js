import { alphabets, motionLetters } from "./alphabet.js";

export async function predict(input, language, motion, signal) {
    const body = motion ? { language, frames: input } : { language, landmarks: input };
    const response = await fetch(motion ? "/predict/motion" : "/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
        signal: AbortSignal.any([signal, AbortSignal.timeout(3000)]),
    });
    if (!response.ok) throw new Error("Prediction failed: " + response.status);
    const { label } = await response.json();
    if (motion && label === null) return null;
    if (typeof label !== "string" || label.length !== 1 || !alphabets[language].includes(label)
        || motionLetters[language].includes(label) !== motion) {
        throw new Error("Invalid prediction response");
    }
    return label;
}
