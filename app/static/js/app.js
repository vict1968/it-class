const modal = document.getElementById("output-modal");
const modalDialog = modal.querySelector(".modal__dialog");
const modalTitle = document.getElementById("modal-title");
const modalOutput = document.getElementById("modal-output");
const buttons = document.querySelectorAll(".script-button");

const AUTO_REFRESH_MS = 60_000;

let activeController = null;
let lastFocusedElement = null;

function getFocusableElements() {
    return Array.from(
        modal.querySelectorAll(
            'button:not([disabled]), [href], input:not([disabled]), ' +
                'select:not([disabled]), textarea:not([disabled]), ' +
                '[tabindex]:not([tabindex="-1"])'
        )
    ).filter((element) => element.offsetParent !== null);
}

function openModal(title, text, trigger) {
    lastFocusedElement = trigger || document.activeElement;
    modalTitle.textContent = title;
    modalOutput.textContent = text;
    modalOutput.classList.remove("modal__output--error");
    modal.hidden = false;
    document.body.classList.add("modal-open");
    modalDialog.focus();
}

function closeModal() {
    if (modal.hidden) {
        return;
    }
    modal.hidden = true;
    document.body.classList.remove("modal-open");
    if (activeController) {
        activeController.abort();
        activeController = null;
    }
    if (lastFocusedElement && typeof lastFocusedElement.focus === "function") {
        lastFocusedElement.focus();
    }
    lastFocusedElement = null;
}

buttons.forEach((button) => {
    button.addEventListener("click", async () => {
        const scriptId = button.dataset.scriptId;
        const scriptTitle = button.dataset.scriptTitle || "Скрипт";

        openModal(scriptTitle, "Выполнение...", button);

        if (activeController) {
            activeController.abort();
        }
        const controller = new AbortController();
        activeController = controller;

        try {
            const response = await fetch(`/api/run/${encodeURIComponent(scriptId)}`, {
                method: "POST",
                headers: { "X-Requested-With": "XMLHttpRequest" },
                signal: controller.signal,
            });
            const data = await response.json();
            if (modal.hidden || activeController !== controller) {
                return;
            }
            const text = data.output || "Нет данных";

            modalOutput.textContent = response.ok ? text : `Ошибка: ${text}`;
            modalOutput.classList.toggle("modal__output--error", data.ok === false);
        } catch (error) {
            if (error.name === "AbortError" || activeController !== controller) {
                return;
            }
            modalOutput.textContent = `Ошибка запроса: ${error.message}`;
            modalOutput.classList.add("modal__output--error");
        } finally {
            if (activeController === controller) {
                activeController = null;
            }
        }
    });
});

document.querySelectorAll("[data-close-modal]").forEach((element) => {
    element.addEventListener("click", closeModal);
});

document.addEventListener("keydown", (event) => {
    if (modal.hidden) {
        return;
    }

    if (event.key === "Escape") {
        closeModal();
        return;
    }

    if (event.key !== "Tab") {
        return;
    }

    const focusable = getFocusableElements();
    if (focusable.length === 0) {
        event.preventDefault();
        modalDialog.focus();
        return;
    }

    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    const active = document.activeElement;
    const focusOutside = !modal.contains(active) || active === modalDialog;

    if (event.shiftKey) {
        if (focusOutside || active === first) {
            event.preventDefault();
            last.focus();
        }
    } else if (focusOutside || active === last) {
        event.preventDefault();
        first.focus();
    }
});

window.setTimeout(() => {
    window.location.reload();
}, AUTO_REFRESH_MS);
