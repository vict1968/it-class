const modal = document.getElementById("output-modal");
const modalTitle = document.getElementById("modal-title");
const modalOutput = document.getElementById("modal-output");
const buttons = document.querySelectorAll(".script-button");

let activeController = null;

function openModal(title, text) {
    modalTitle.textContent = title;
    modalOutput.textContent = text;
    modalOutput.classList.remove("modal__output--error");
    modal.hidden = false;
    document.body.classList.add("modal-open");
}

function closeModal() {
    modal.hidden = true;
    document.body.classList.remove("modal-open");
    if (activeController) {
        activeController.abort();
        activeController = null;
    }
}

buttons.forEach((button) => {
    button.addEventListener("click", async () => {
        const scriptId = button.dataset.scriptId;
        const scriptTitle = button.dataset.scriptTitle || "Скрипт";

        openModal(scriptTitle, "Выполнение...");

        if (activeController) {
            activeController.abort();
        }
        activeController = new AbortController();

        try {
            const response = await fetch(`/api/run/${encodeURIComponent(scriptId)}`, {
                method: "POST",
                signal: activeController.signal,
            });
            const data = await response.json();
            const text = data.output || "Нет данных";

            modalOutput.textContent = response.ok ? text : `Ошибка: ${text}`;
            modalOutput.classList.toggle("modal__output--error", data.ok === false);
        } catch (error) {
            if (error.name === "AbortError") {
                return;
            }
            modalOutput.textContent = `Ошибка запроса: ${error.message}`;
            modalOutput.classList.add("modal__output--error");
        } finally {
            activeController = null;
        }
    });
});

document.querySelectorAll("[data-close-modal]").forEach((element) => {
    element.addEventListener("click", closeModal);
});

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !modal.hidden) {
        closeModal();
    }
});
