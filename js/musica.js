const btnMusica = document.getElementById("btn-musica");
const iconoMusica = document.getElementById("icono-musica");

const musica = new Audio("./audio/chaska-nawi-ninucha.mp3");
musica.loop = true;

let pausadoPorUsuario = false;

function actualizarBoton(reproduciendo) {
    iconoMusica.classList.toggle("bi-play-fill", !reproduciendo);
    iconoMusica.classList.toggle("bi-pause-fill", reproduciendo);
    btnMusica.setAttribute("aria-pressed", String(reproduciendo));
    btnMusica.setAttribute("aria-label", reproduciendo ? "Pausar audio" : "Reproducir audio");
}

async function reproducirMusica() {
    try {
        await musica.play();
        actualizarBoton(true);
    } catch (error) {
        console.error("No se pudo reproducir la música:", error);
        actualizarBoton(false);
    }
}

btnMusica.addEventListener("click", async (e) => {
    e.stopPropagation();

    if (musica.paused) {
        pausadoPorUsuario = false;
        await reproducirMusica();
    } else {
        pausadoPorUsuario = true;
        musica.pause();
        actualizarBoton(false);
    }
});

musica.addEventListener("ended", () => {
    pausadoPorUsuario = false;
    actualizarBoton(false);
});

window.addEventListener("DOMContentLoaded", async () => {
    try {
        await musica.play();
        actualizarBoton(true);
    } catch {
        const desbloquear = async () => {
            if (pausadoPorUsuario) return;
            await reproducirMusica();
        };
        document.addEventListener("pointerdown", desbloquear, { once: true });
    }
});