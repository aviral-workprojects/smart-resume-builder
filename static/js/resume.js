// ================= TEMPLATE FADE =================
function fadeTemplate(form) {
    const preview = document.querySelector(".fade-preview");
    if (!preview) return;

    preview.classList.add("hide");

    setTimeout(() => {
        form.submit();
    }, 250);
}

// ================= FULLSCREEN =================
function openFullscreen() {
    document.body.classList.add("preview-fullscreen");
}

function closeFullscreen() {
    document.body.classList.remove("preview-fullscreen");
}
