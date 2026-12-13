import { alphabets } from "./alphabet.js";

async function request(path, options = {}, signal) {
    // Works in browsers without AbortSignal.any() or AbortSignal.timeout().
    const controller = new AbortController();
    const abort = () => controller.abort();
    signal?.addEventListener("abort", abort, { once: true });
    if (signal?.aborted) controller.abort();
    let timedOut = false;
    const timeout = setTimeout(() => {
        timedOut = true;
        controller.abort();
    }, 8000);
    try {
        const response = await fetch(path, { ...options, signal: controller.signal, cache: "no-store" });
        if (!response.ok) {
            let payload;
            try { payload = await response.json(); } catch { /* Non-JSON error page. */ }
            const error = new Error(typeof payload?.detail === "string" ? payload.detail
                : response.status === 404 || response.status === 405
                    ? "API недоступен. Открой сайт через http://127.0.0.1:8000."
                    : "Ошибка сервера (" + response.status + "). Проверь терминал с uvicorn.");
            error.status = response.status;
            throw error;
        }
        try {
            return await response.json();
        } catch {
            throw new Error("Сервер вернул страницу вместо ответа API. Открой сайт через http://127.0.0.1:8000.");
        }
    } catch (error) {
        if (signal?.aborted) throw error;
        if (timedOut) throw new Error("Сервер не ответил за 8 секунд. Проверь терминал с uvicorn.");
        if (error instanceof TypeError) {
            throw new Error("Нет связи с сервером. Проверь, запущен ли uvicorn, и открой http://127.0.0.1:8000.");
        }
        throw error;
    } finally {
        clearTimeout(timeout);
        signal?.removeEventListener("abort", abort);
    }
}

export async function predictLetter(landmarks, language, signal) {
    const { label } = await request("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ language, landmarks }),
    }, signal);
    if (typeof label !== "string" || label.length !== 1 || !alphabets[language].includes(label)) {
        throw new Error("Сервер вернул букву другого алфавита. Перезапусти uvicorn и обнови страницу.");
    }
    return label;
}

export async function recognition(language) {
    return await request("/api/recognition?language=" + language);
}
