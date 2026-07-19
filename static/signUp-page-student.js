document.addEventListener("DOMContentLoaded", () => {

    const toggleSwitch = document.querySelector('#checkbox');
    const img = document.querySelector(".left__body-section_img");

    const passwordInput = document.querySelector("#input_password input");
    const confirmPassInput = document.querySelector("#input_confrimPassword input");

    const passEye = document.querySelector("#input_password .see__password");
    const confirmPassEye = document.querySelector("#input_confrimPassword .see__password");

    function updateThemeImage(theme) {
        if (!img) return;

        const light = img.dataset.light;
        const dark = img.dataset.dark;

        if (!light || !dark) return;

        img.src = (theme === "dark") ? dark : light;
    }

    const theme = localStorage.getItem("theme") || "light";

    document.documentElement.setAttribute("data-theme", theme);
    updateThemeImage(theme);

    if (toggleSwitch) {
        toggleSwitch.checked = theme === "dark";

        toggleSwitch.addEventListener("change", (e) => {
            const newTheme = e.target.checked ? "dark" : "light";

            localStorage.setItem("theme", newTheme);
            document.documentElement.setAttribute("data-theme", newTheme);

            updateThemeImage(newTheme);
        });
    }

    passEye?.addEventListener("click", () => {
    if (!passwordInput) return;

    passwordInput.type =
        passwordInput.type === "password" ? "text" : "password";
    });

confirmPassEye?.addEventListener("click", () => {
    if (!confirmPassInput) return;

    confirmPassInput.type =
        confirmPassInput.type === "password" ? "text" : "password";
    });
});