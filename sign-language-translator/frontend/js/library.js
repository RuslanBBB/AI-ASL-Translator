import { alphabet, showSign, signHint } from "./alphabet.js";

const grid = document.getElementById("alphabet");
const dialog = document.getElementById("sign-dialog");
const title = document.getElementById("sign-title");
const image = document.getElementById("sign-image");
const hint = document.getElementById("sign-hint");
const trainingLink = document.getElementById("sign-training");

for (const letter of alphabet) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "alphabet-letter";
    button.textContent = letter;
    button.setAttribute("aria-label", "Показать жест " + letter);
    button.addEventListener("click", () => {
        title.textContent = "Буква " + letter;
        showSign(image, letter);
        hint.textContent = signHint(letter);
        hint.hidden = !hint.textContent;
        trainingLink.href = "/training.html#" + letter;
        dialog.showModal();
    });
    grid.append(button);
}

dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
