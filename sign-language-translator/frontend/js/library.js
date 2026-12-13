import { alphabet, hasCameraClass, linkTo, names, language, showSign, signHint } from "./alphabet.js";

const grid = document.getElementById("alphabet");
const dialog = document.getElementById("sign-dialog");
const title = document.getElementById("sign-title");
const image = document.getElementById("sign-image");
const hint = document.getElementById("sign-hint");
const trainingLink = document.getElementById("sign-training");
const insert = document.getElementById("sign-insert");

dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());

export function renderLibrary(appendLetter) {
    grid.replaceChildren();
    document.getElementById("library-info").textContent =
        names[language] + " · " + alphabet.length + " букв";
    for (const letter of alphabet) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "alphabet-letter";
        button.setAttribute("aria-label", "Показать жест " + letter + (!hasCameraClass(letter) ? ", справочная буква" : ""));
        button.classList.toggle("reference-only", !hasCameraClass(letter));
        const icon = document.createElement("span");
        icon.className = "dactyl";
        icon.setAttribute("aria-hidden", "true");
        icon.textContent = letter;
        button.append(icon, letter);
        button.addEventListener("click", () => {
            title.textContent = names[language] + " · Буква " + letter;
            showSign(image, letter);
            hint.textContent = signHint(letter);
            hint.hidden = !hint.textContent;
            trainingLink.href = linkTo("/training.html", letter);
            insert.textContent = "Вставить «" + letter + "»";
            insert.onclick = () => {
                dialog.close();
                appendLetter(letter);
                document.getElementById("transcript").focus();
            };
            dialog.showModal();
        });
        grid.append(button);
    }
}
