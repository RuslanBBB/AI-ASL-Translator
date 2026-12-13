import { accountRequest, openAccount, refreshAccount, watchAccount } from "./account.js";
import { setupCamera } from "./camera.js";
import { alphabet, hashLetter, hasCameraClass, language, names, setupLanguages, showSign, signHint } from "./alphabet.js";

const result = document.getElementById("gesture-result");

const resetTracking = setupCamera((letter) => {
    const matched = letter === selected;
    result.textContent = matched
        ? "Совпало: " + selected + "."
        : "Модель увидела " + letter + ". Попробуй показать " + selected + " ещё раз.";
    result.dataset.matched = String(matched);
    result.hidden = false;
}, () => hasCameraClass(selected));

let storageKey;
const progressNote = document.getElementById("progress-note");
const progressError = document.getElementById("progress-error");
const progressBar = document.getElementById("progress-bar");
const progressValue = document.getElementById("progress-value");
const image = document.getElementById("training-image");
const title = document.getElementById("training-letter");
const description = document.getElementById("training-description");
const select = document.getElementById("select-letter");
const learn = document.getElementById("learn-sign");
const accountLink = document.getElementById("training-account");
let account;
let revision = 0;
let ready = false;
let saving = false;
const guests = { ASL: new Set(), RSL: new Set() };
let guestLearned;
let learned = new Set();
let guestStorageAvailable = true;
let selected;

function renderLanguage() {
    document.title = "Тренировка " + names[language] + " — ASL-T";
    storageKey = language === "ASL" ? "aslt.learned-signs.v1" : "aslt.learned-signs.rsl.v1";
    guestLearned = guests[language];
    try {
        const saved = JSON.parse(localStorage.getItem(storageKey) ?? "[]");
        if (guestStorageAvailable && Array.isArray(saved)) {
            guestLearned.clear();
            saved.filter((letter) => alphabet.includes(letter)).forEach((letter) => guestLearned.add(letter));
        }
    } catch {
        guestStorageAvailable = false;
    }
    progressBar.max = alphabet.length;
    select.replaceChildren();
    for (const letter of alphabet) select.add(new Option(letter, letter));
    selected = alphabet.includes(hashLetter()) ? hashLetter() : alphabet[0];
    history.replaceState(null, "", "#" + selected);
    if (account !== undefined) loadProgress(account);
    renderSign();
}

function renderProgress() {
    const isLearned = learned.has(selected);
    learn.disabled = !ready || saving;
    learn.setAttribute("aria-pressed", String(isLearned));
    learn.textContent = isLearned ? "Снять отметку" : "Отметить как выученную";
    progressBar.value = learned.size;
    progressValue.textContent = learned.size + " из " + alphabet.length;
    accountLink.hidden = Boolean(account);
    progressNote.textContent = account
        ? "Прогресс сохраняется в аккаунте."
        : (guestStorageAvailable ? "Гостевой прогресс хранится в этом браузере." : "Гостевой прогресс хранится до закрытия страницы.");
}

function renderSign() {
    resetTracking();
    result.hidden = true;
    delete result.dataset.matched;
    document.getElementById("training-note").textContent = hasCameraClass(selected)
        ? "Удерживай позу, пока камера не определит букву."
        : "Справочная буква. В модели нет этого класса. Можно изучить рисунок и отметить букву вручную.";
    select.value = selected;
    title.textContent = selected;
    showSign(image, selected);
    document.getElementById("camera-target").textContent = selected;
    description.textContent = signHint(selected);
    description.hidden = !description.textContent;
    renderProgress();
}

function selectLetter(letter) {
    if (letter === selected) return;
    selected = letter;
    history.replaceState(null, "", "#" + letter);
    renderSign();
}

async function loadProgress(value) {
    const current = ++revision;
    account = value;
    ready = !account;
    saving = false;
    learned = account ? new Set() : guestLearned;
    progressError.textContent = "";
    renderProgress();
    if (!account) return;

    try {
        const progress = await accountRequest("progress?language=" + language);
        if (current !== revision) return;
        learned = new Set(progress.learned.filter((letter) => alphabet.includes(letter)));
        ready = true;
    } catch (error) {
        if (current !== revision) return;
        if (error.status === 401) {
            await refreshAccount().catch(() => {});
            return;
        }
        progressError.textContent = "Не удалось загрузить прогресс. Обнови страницу.";
    }
    renderProgress();
}

select.addEventListener("change", () => selectLetter(select.value));
window.addEventListener("hashchange", () => {
    const letter = hashLetter();
    if (alphabet.includes(letter)) selectLetter(letter);
});
document.getElementById("next-sign").addEventListener("click", () => {
    selectLetter(alphabet[(alphabet.indexOf(selected) + 1) % alphabet.length]);
});
accountLink.addEventListener("click", openAccount);
learn.addEventListener("click", async () => {
    if (!ready || saving) return;
    const letter = selected;
    const mark = !learned.has(letter);
    const current = revision;
    progressError.textContent = "";
    if (account) {
        saving = true;
        renderProgress();
        try {
            await accountRequest("progress/" + encodeURIComponent(letter) + "?language=" + language, { method: "PUT", data: { learned: mark } });
        } catch (error) {
            if (current !== revision) return;
            if (error.status === 401) {
                await refreshAccount().catch(() => {});
                progressError.textContent = "Сессия истекла. Войди снова, чтобы сохранить прогресс.";
            } else {
                progressError.textContent = "Не удалось сохранить отметку. Попробуй ещё раз.";
            }
            return;
        } finally {
            if (current === revision) {
                saving = false;
                renderProgress();
            }
        }
        if (current !== revision) return;
    }

    if (mark) learned.add(letter);
    else learned.delete(letter);
    if (!account) {
        try {
            localStorage.setItem(storageKey, JSON.stringify([...learned]));
        } catch {
            guestStorageAvailable = false;
        }
    }
    renderProgress();
});

setupLanguages(renderLanguage);
watchAccount(loadProgress);
