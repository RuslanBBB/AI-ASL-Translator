export const alphabet = Array.from("ABCDEFGHIJKLMNOPQRSTUVWXYZ");

export function showSign(image, letter) {
    image.src = "/assets/sign-" + letter + ".webp";
    image.alt = "Жест ASL для буквы " + letter;
}

export function signHint(letter) {
    if (letter === "J" || letter === "Z") {
        return "Жест выполняется в движении. Направление показано стрелками.";
    }
    return {
        A: "Сожми пальцы в кулак. Большой палец оставь сбоку, вдоль указательного.",
        B: "Выпрями четыре пальца и держи их вместе. Большой палец согни поперёк ладони.",
        C: "Согни пальцы и большой палец дугой, оставив между ними просвет.",
    }[letter] ?? "";
}
