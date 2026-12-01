const switcher = document.querySelector("#theme");

function setContrast(enabled) {
    document.documentElement.classList.toggle("contrast", enabled);
    switcher.setAttribute("aria-pressed", String(enabled));
}

switcher.hidden = false;
try {
    setContrast(localStorage.getItem("farm-contrast") === "on");
} catch {
    setContrast(false);
}
switcher.addEventListener("click", () => {
    const enabled = switcher.getAttribute("aria-pressed") !== "true";
    setContrast(enabled);
    try {
        localStorage.setItem("farm-contrast", enabled ? "on" : "off");
    } catch {
        // В приватном режиме выбор действует до перехода на другую страницу.
    }
});
