export const alphabets = {
    ASL: "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    RSL: "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
};
// These letters can be studied and entered manually, but have no class
// in the user's single-frame models.
const referenceOnly = { ASL: "JZ", RSL: "ЁЗЙКЦЩЪЬ" };
export const names = { ASL: "ASL", RSL: "РЖЯ" };
const storageKey = "aslt.language";
const url = new URL(location.href);
let saved;
try { saved = localStorage.getItem(storageKey); } catch { /* Private mode. */ }

export function hashLetter() {
    try {
        const letter = decodeURIComponent(location.hash.slice(1)).toUpperCase();
        if (letter.length === 1) return letter;
    } catch { /* Invalid percent encoding. */ }
    return "";
}

const query = url.searchParams.get("lang")?.toUpperCase();
const linkedLetter = hashLetter();
const linkedLanguage = linkedLetter && Object.keys(alphabets).find((key) => alphabets[key].includes(linkedLetter));
export let language = [query, linkedLanguage, saved, "ASL"].find((key) => Object.hasOwn(alphabets, key));
export let alphabet = Array.from(alphabets[language]);

export function hasCameraClass(letter) {
    return alphabets[language].includes(letter) && !referenceOnly[language].includes(letter);
}

export function linkTo(path, letter = "") {
    const link = new URL(path, location.origin);
    link.searchParams.set("lang", language);
    if (letter) link.hash = letter;
    return link.pathname + link.search + link.hash;
}

// Keep plain links usable even when localStorage is disabled. Switching is
// synchronous so active camera requests can be cancelled before the next frame.
export function setupLanguages(render) {
    const switches = document.querySelectorAll("[data-lang]");
    function apply(key) {
        language = key;
        alphabet = Array.from(alphabets[key]);
        try { localStorage.setItem(storageKey, key); } catch { /* URL still works. */ }
        for (const button of switches) {
            button.setAttribute("aria-pressed", String(button.dataset.lang === key));
        }
        for (const anchor of document.querySelectorAll(".nav a, a.logo")) {
            anchor.href = linkTo(anchor.getAttribute("href"));
        }
        history.replaceState(null, "", linkTo(location.pathname + location.hash));
        render();
    }

    for (const button of switches) {
        button.addEventListener("click", () => {
            if (button.dataset.lang !== language) apply(button.dataset.lang);
        });
    }
    apply(language);
}

export function showSign(container, letter) {
    const alt = "Жест " + names[language] + " для буквы " + letter;
    if (language === "RSL") {
        const glyph = document.createElement("span");
        glyph.className = "dactyl";
        glyph.setAttribute("role", "img");
        glyph.setAttribute("aria-label", alt);
        glyph.textContent = letter;
        container.replaceChildren(glyph);
    } else {
        const image = new Image();
        image.alt = alt;
        image.src = "/assets/sign-" + letter + ".webp";
        container.replaceChildren(image);
    }
}

const hints = {
    А: "Сожми пальцы в кулак. Большой палец оставь сбоку.",
    Б: "Подними указательный палец, согни средний. Прижми остальные к ладони.",
    В: "Подними четыре пальца и соедини их. Большой палец прижми к ладони.",
    Г: "Направь указательный палец вниз, а большой отведи в сторону под прямым углом.",
    Д: "Соедини указательный и средний пальцы и опиши ими круг. Для проверки камерой задержись в начальной позе.",
    Е: "Согни четыре пальца так, чтобы их кончики касались большого пальца.",
    Ж: "Сведи кончики всех пальцев вместе и направь их в сторону.",
    И: "Подними безымянный палец и мизинец вместе. Остальные согни.",
    Л: "Разведи указательный и средний пальцы и направь их вниз.",
    М: "Разведи три пальца от указательного до безымянного и направь их вниз.",
    Н: "Подними указательный, средний и мизинец. Большим пальцем придержи безымянный.",
    О: "Соедини большой и указательный пальцы в кольцо, остальные выпрями.",
    П: "Соедини указательный и средний пальцы и направь их вниз.",
    Р: "Соедини большой и средний пальцы в кольцо, остальные выпрями.",
    С: "Округли кисть в форме буквы С, оставив просвет между пальцами.",
    Т: "Соедини указательный, средний и безымянный пальцы и направь их вниз.",
    У: "Разведи большой палец и мизинец, остальные пальцы согни.",
    Ф: "Соедини большой и указательный пальцы, направь пальцы в сторону. Сверь положение с рисунком.",
    Х: "Согни указательный палец крючком. Остальные пальцы собери в кулак.",
    Ч: "Согни указательный и средний пальцы вместе. Остальные прижми к ладони.",
    Ш: "Подними вместе указательный, средний и безымянный пальцы. Прижми мизинец большим пальцем.",
    Ы: "Подними указательный палец и мизинец, прижми остальные пальцы к ладони.",
    Э: "Согни указательный палец над большим. Оставь между ними просвет.",
    Ю: "Вытяни мизинец вверх, остальные пальцы соедини с большим и направь в сторону.",
    Я: "Сверь положение пальцев с рисунком. Держи кисть горизонтально.",
    A: "Сожми пальцы в кулак. Большой палец оставь сбоку, вдоль указательного.",
    B: "Выпрями четыре пальца и держи их вместе. Большой палец согни поперёк ладони.",
    C: "Согни пальцы и большой палец дугой, оставив между ними просвет.",
};

export function signHint(letter) {
    return hasCameraClass(letter) ? (hints[letter] ?? "")
        : "Справочная буква. В обученной модели нет этого класса, проверка камерой недоступна.";
}
