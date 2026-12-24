const DESTINATARIOS = {
    gabriela: {
        saludo: "Hola, Gabriela",
        carta:
            "Feliz Navidad, Gabriela. Gracias por cada risa y por estar siempre.\n\n" +
            "Que esta fecha de la Navidad te traiga calma, salud y motivos para sonreír. ✨✨\n\n" +
            "Y pásalo muy bonito con tus hijos Sean, Danna y Lukah. 🎁",
        regaloUrl: "https://www.youtube.com/watch?v=a2Ry5651Trc&list=RDa2Ry5651Trc&start_radio=1"
    },
    rocio: {
        saludo: "Hola, Rocio",
        carta:
            "¡Feliz Navidad, Rocio! Ojalá disfrutes mucho estos días con los tuyos. \n\n" +
            "Y nunca te rindas a la hora de cumplir tus metas, eres fuerte.\n\n" +
            "Te dejé un enlace listo en el botón de regalo.",
        regaloUrl: "https://www.youtube.com/watch?v=KWZGAExj-es&list=RDKWZGAExj-es&start_radio=1"
    },
    mama: {
        saludo: "Hola, Mamá",
        carta:
            "Feliz Navidad, Mamá. Gracias por estar siempre apoyándome y por querer lo mejor para mí. \n\n" +
            "Pero además de eso, demostraste ser alguien que es comprometida con sus metas. \n\n" +
            "Que este día te traiga paz, salud y bienestar. 🎁🎄",
        regaloUrl: "https://www.youtube.com/watch?v=a4fRqzK1unc&list=RDa4fRqzK1unc&start_radio=1"
    },
    papa: {
        saludo: "Hola, Papá",
        carta:
            "Feliz Navidad, Papá. Gracias por dar todo de ti para que yo y mis hermanas crezcamos saludables. \n\n" +
            "Quiero decirte que aprecio bastante eso. Te deseo salud, bienestar y alegría. \n\n" +
            "Espero que cumplas todas tus metas. 🎄✨",
        regaloUrl: "https://www.youtube.com/watch?v=5VjmlEk0uUI&list=RD5VjmlEk0uUI&start_radio=1"
    },
};

function esUrlSegura(url) {
    try {
        const parsed = new URL(url);
        return parsed.protocol === "https:" || parsed.protocol === "http:";
    } catch {
        return false;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const params = new URLSearchParams(window.location.search);
    const clave = (params.get("para") || "").trim().toLowerCase();
    const datos = DESTINATARIOS[clave];
    
    if (!datos) return;
    
    const tituloEl = document.getElementById("abrirCartaTitulo");
    const cartaEl = document.getElementById("mensaje-carta");
    const regaloEl = document.getElementById("link-regalo");

    if (tituloEl && datos.saludo) {
        tituloEl.textContent = datos.saludo;
    }

    if (cartaEl && datos.carta) {
        cartaEl.style.whiteSpace = "pre-line";
        cartaEl.textContent = datos.carta;
    }

    if (regaloEl && datos.regaloUrl && esUrlSegura(datos.regaloUrl)) {
        regaloEl.href = datos.regaloUrl;
    }
});