const outputTitle = document.getElementById("output-title");
const outputContent = document.getElementById("output-content");
const buttons = document.querySelectorAll(".script-button");

const AUTO_REFRESH_MS = 60_000;

let activeController = null;

function showOutput(title, text, isError = false) {
    outputTitle.textContent = title;
    outputContent.textContent = text;
    outputContent.classList.toggle("output-panel__content--error", isError);
}

buttons.forEach((button) => {
    button.addEventListener("click", async () => {
        const scriptId = button.dataset.scriptId;
        const scriptTitle = button.dataset.scriptTitle || "Скрипт";

        showOutput(scriptTitle, "Выполнение...");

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
            if (activeController !== controller) {
                return;
            }
            const text = data.output || "Нет данных";

            showOutput(
                scriptTitle,
                response.ok ? text : `Ошибка: ${text}`,
                data.ok === false
            );
        } catch (error) {
            if (error.name === "AbortError" || activeController !== controller) {
                return;
            }
            showOutput(scriptTitle, `Ошибка запроса: ${error.message}`, true);
        } finally {
            if (activeController === controller) {
                activeController = null;
            }
        }
    });
});

window.setTimeout(() => {
    window.location.reload();
}, AUTO_REFRESH_MS);
