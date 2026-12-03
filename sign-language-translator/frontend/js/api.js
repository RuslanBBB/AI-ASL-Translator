export async function predictLetter(landmarks, signal) {
    const response = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ landmarks }),
        signal: AbortSignal.any([signal, AbortSignal.timeout(3000)]),
    });
    if (!response.ok) {
        throw new Error("Prediction failed: " + response.status);
    }
    const { label } = await response.json();
    if (typeof label !== "string" || !/^[A-Z]$/.test(label)) {
        throw new Error("Invalid prediction response");
    }
    return label;
}
