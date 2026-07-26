(function () {
    "use strict";

    const form = document.getElementById("registrasiPasienForm");
    const password1 = document.getElementById("id_password1");
    const password2 = document.getElementById("id_password2");
    const message = document.getElementById("passwordMatchMessage");

    document.querySelectorAll(".sc-password-toggle").forEach(function (button) {
        button.addEventListener("click", function () {
            const input = document.getElementById(button.dataset.target);
            if (!input) return;

            const willShow = input.type === "password";
            input.type = willShow ? "text" : "password";
            button.textContent = willShow ? "Sembunyi" : "Lihat";
            button.setAttribute(
                "aria-label",
                willShow ? "Sembunyikan sandi" : "Tampilkan sandi"
            );
        });
    });

    function validatePasswordMatch() {
        if (!password1 || !password2 || !message) return true;

        password2.setCustomValidity("");
        password2.classList.remove("is-valid");
        message.classList.remove("text-danger", "text-success");

        if (!password2.value) {
            message.textContent = "Ketik ulang sandi yang sama.";
            return false;
        }

        if (password1.value !== password2.value) {
            password2.setCustomValidity("Sandi dan konfirmasi sandi harus sama.");
            password2.classList.add("is-invalid");
            message.textContent = "Sandi belum sama.";
            message.classList.add("text-danger");
            return false;
        }

        password2.classList.remove("is-invalid");
        password2.classList.add("is-valid");
        message.textContent = "Sandi sudah sama.";
        message.classList.add("text-success");
        return true;
    }

    if (password1 && password2) {
        password1.addEventListener("input", validatePasswordMatch);
        password2.addEventListener("input", validatePasswordMatch);
    }

    if (form) {
        form.addEventListener("submit", function (event) {
            const passwordsMatch = validatePasswordMatch();

            if (!form.checkValidity() || !passwordsMatch) {
                event.preventDefault();
                event.stopPropagation();
                form.classList.add("was-validated");

                const firstInvalid = form.querySelector(":invalid");
                if (firstInvalid) {
                    firstInvalid.focus();
                    firstInvalid.scrollIntoView({ behavior: "smooth", block: "center" });
                }
            }
        });
    }
})();
