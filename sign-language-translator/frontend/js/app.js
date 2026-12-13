import "./account.js";
import { renderLibrary } from "./library.js";
import { setupCamera } from "./camera.js";
import { language, names, motionLetters, setupLanguages } from "./alphabet.js";

const transcript = document.getElementById("transcript");
const suggestions = document.getElementById("suggestions");
const clearText = document.getElementById("clear-text");
const backspace = document.getElementById("backspace");
const motionKeys = document.getElementById("motion-keys");
const modeButtons = document.querySelectorAll("[data-mode]");
let motion = false;

const words = {
    ASL: "ABOUT ABLE ABOVE ACT ADD AFTER AGAIN ALSO AND APPLE ASK BACK BAD BALL BANANA BE BECAUSE BEST BOOK BOTH BUT CAB CALL CAN CAT CAKE COME COOL GOOD HAND HELLO HELP HOW LEARN LANGUAGE SIGN THANKS TODAY".split(" "),
    RSL: "АЗБУКА АЛФАВИТ БУКВА БУДУ ВАМ ВЕЧЕР ВМЕСТЕ ВОПРОС ВСЁ ВЫ ГДЕ ДА ДЕНЬ ДОБРЫЙ ДОМ ДРУГ ЕСТЬ ЕЩЁ ЖЕСТ ЗАВТРА ЗДРАВСТВУЙТЕ ИМЯ КАК КАМЕРА КНИГА КТО ЛЮБЛЮ МАМА МЕНЯ МИР МОЖНО НЕТ НУЖНО ОТВЕТ ПАПА ПОЖАЛУЙСТА ПОКА ПОМОГИТЕ ПОМОЩЬ ПРИВЕТ РАД РУКА РУССКИЙ СЕГОДНЯ СЛОВО СПАСИБО ТЕБЯ УТРО ХОРОШО ЧТО ЭТО ЯЗЫК".split(" "),
};

function updateTranscript() {
    clearText.disabled = backspace.disabled = !transcript.value;
    const prefix = transcript.value.match(/\p{L}+$/u)?.[0].toUpperCase();
    const matches = prefix
        ? words[language].filter((word) => word.startsWith(prefix) && word !== prefix).slice(0, 3)
        : [];
    suggestions.replaceChildren();
    suggestions.hidden = matches.length === 0;
    for (const word of matches) {
        const choice = document.createElement("button");
        choice.type = "button";
        choice.className = "button button-outline suggestion";
        choice.textContent = word;
        choice.addEventListener("click", () => {
            transcript.value = transcript.value.slice(0, -prefix.length) + word + " ";
            transcript.focus();
            updateTranscript();
        });
        suggestions.append(choice);
    }
}

function appendLetter(letter) {
    transcript.value += letter;
    transcript.scrollTop = transcript.scrollHeight;
    updateTranscript();
}

const resetTracking = setupCamera(appendLetter, () => motion);
function setMode(dynamic) {
    motion = dynamic;
    for (const button of modeButtons) {
        button.setAttribute("aria-pressed", String(motion === (button.dataset.mode === "motion")));
    }
    document.getElementById("mode-help").textContent = motion
        ? "Экспериментальная проверка траектории. Покажи начальную позу и выполни жест по команде «Сейчас!»."
        : "Удерживай жест до появления буквы. Перед следующим жестом убери руку из кадра.";
    document.getElementById("motion-list").textContent = motionLetters[language].split("").join(" · ");
    resetTracking();
}

for (const button of modeButtons) {
    button.addEventListener("click", () => setMode(button.dataset.mode === "motion"));
}

setupLanguages(() => {
    const russian = language === "RSL";
    const title = document.getElementById("translator-title");
    title.lang = russian ? "ru" : "en";
    title.textContent = russian ? "ПЕРЕВОДЧИК РЖЯ" : "ASL TRANSLATOR";
    document.querySelector(".output-language").textContent = russian ? "РЖЯ / RU" : "ASL / EN";
    transcript.lang = russian ? "ru" : "en";
    document.title = names[language] + " — Переводчик жестов";
    motionKeys.replaceChildren();
    for (const letter of motionLetters[language]) {
        const button = document.createElement("button");
        button.className = "button button-outline";
        button.type = "button";
        button.textContent = letter;
        button.setAttribute("aria-label", "Вставить " + letter);
        button.addEventListener("click", () => appendLetter(letter));
        motionKeys.append(button);
    }
    setMode(false);
    renderLibrary(appendLetter);
    updateTranscript();
});

transcript.addEventListener("input", updateTranscript);
document.getElementById("space").addEventListener("click", () => appendLetter(" "));
backspace.addEventListener("click", () => {
    transcript.value = Array.from(transcript.value).slice(0, -1).join("");
    updateTranscript();
});
clearText.addEventListener("click", () => {
    transcript.value = "";
    transcript.focus();
    updateTranscript();
});
