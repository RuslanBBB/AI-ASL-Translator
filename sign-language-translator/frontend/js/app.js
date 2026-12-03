import "./account.js";
import "./library.js";
import { setupCamera } from "./camera.js";

const transcript = document.getElementById("transcript");
const suggestions = document.getElementById("suggestions");
const clearText = document.getElementById("clear-text");

// Словарь подсказок при вводе текста.
const suggestionWords = [
    "ABOUT", "ABLE", "ABOVE", "ACT", "ADD", "AFTER", "AGAIN", "ALSO", "AND", "APPLE", "ASK",
    "BACK", "BAD", "BALL", "BANANA", "BE", "BECAUSE", "BEST", "BOOK", "BOTH", "BUT",
    "CAB", "CALL", "CAN", "CAT", "CAKE", "COME", "COOL",
    "GOOD", "HAND", "HELLO", "HELP", "HOW", "LEARN", "LANGUAGE", "SIGN", "THANKS", "TODAY",
];

function updateTranscript() {
    clearText.disabled = transcript.value.length === 0;
    const prefix = transcript.value.match(/\b[a-z]+$/i)?.[0].toUpperCase();
    const matches = prefix
        ? suggestionWords.filter((word) => word.startsWith(prefix) && word !== prefix).slice(0, 3)
        : [];

    suggestions.replaceChildren();
    suggestions.hidden = matches.length === 0;

    for (const word of matches) {
        const choice = document.createElement("button");
        choice.type = "button";
        choice.className = "button button-outline suggestion";
        choice.textContent = word;
        choice.addEventListener("click", () => {
            transcript.value = transcript.value.replace(/\b[a-z]+$/i, word + " ");
            transcript.focus();
            updateTranscript();
        });
        suggestions.append(choice);
    }
}

function appendLetter(letter) {
    transcript.value += letter;
    updateTranscript();
}

setupCamera(appendLetter);
transcript.addEventListener("input", updateTranscript);
clearText.addEventListener("click", () => {
    transcript.value = "";
    transcript.focus();
    updateTranscript();
});
updateTranscript();
