const accountButton = document.getElementById("account-button");
const dialog = document.getElementById("account-dialog");
const form = document.getElementById("account-form");
const title = document.getElementById("account-title");
const username = document.getElementById("account-username");
const password = document.getElementById("account-password");
const submit = document.getElementById("account-submit");
const switchMode = document.getElementById("account-switch");
const signOut = document.getElementById("account-logout");
const message = document.getElementById("account-message");
let account;
let registering = false;
let busy = false;

export async function accountRequest(path, { method = "GET", data } = {}) {
    const headers = method === "GET" ? {} : { "X-ASLT-Request": "1" };
    if (data !== undefined) headers["Content-Type"] = "application/json";
    const response = await fetch("/api/" + path, {
        method, headers, body: data === undefined ? undefined : JSON.stringify(data),
        cache: "no-store", signal: AbortSignal.timeout(8000),
    });
    if (response.status === 204) return null;
    const payload = await response.json();
    if (!response.ok) {
        const error = new Error(typeof payload.detail === "string" ? payload.detail : "Проверь введённые данные.");
        error.status = response.status;
        throw error;
    }
    return payload;
}

function render() {
    accountButton.textContent = account?.username ?? "Войти";
    title.textContent = account?.username ?? (registering ? "Регистрация" : "Вход");
    form.hidden = Boolean(account);
    switchMode.hidden = Boolean(account);
    signOut.hidden = !account;
    submit.textContent = registering ? "Создать аккаунт" : "Войти";
    switchMode.textContent = registering ? "Уже есть аккаунт" : "Создать аккаунт";
    password.autocomplete = registering ? "new-password" : "current-password";
    submit.disabled = switchMode.disabled = signOut.disabled = busy;
}

function setAccount(value) {
    account = value;
    render();
    window.dispatchEvent(new CustomEvent("accountchange", { detail: account }));
}

export async function refreshAccount() {
    try {
        setAccount(await accountRequest("me"));
    } catch (error) {
        setAccount(null);
        if (error.status !== 401) throw error;
    }
}

export function watchAccount(listener) {
    window.addEventListener("accountchange", (event) => listener(event.detail));
    if (account !== undefined) listener(account);
}

export function openAccount() {
    registering = false;
    message.textContent = "";
    render();
    if (!dialog.open) dialog.showModal();
}

async function changeAccount(action) {
    busy = true;
    message.textContent = "";
    render();
    try {
        setAccount(await action());
        form.reset();
        dialog.close();
    } catch (error) {
        message.textContent = error.status ? error.message : "Сервер недоступен. Попробуй ещё раз.";
    } finally {
        busy = false;
        render();
    }
}

accountButton.addEventListener("click", openAccount);
dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
dialog.addEventListener("close", () => { password.value = ""; });
switchMode.addEventListener("click", () => {
    registering = !registering;
    message.textContent = "";
    render();
    username.focus();
});
form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (busy) return;
    changeAccount(() => accountRequest(registering ? "register" : "login", {
        method: "POST",
        data: { username: username.value.trim(), password: password.value },
    }));
});
signOut.addEventListener("click", () => {
    if (!busy) changeAccount(() => accountRequest("logout", { method: "POST" }));
});

refreshAccount().catch(() => {});
