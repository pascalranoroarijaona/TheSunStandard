(function () {
    const SUBSCRIBE_URL = "https://empty-surf-077c.sunstandard-ap.workers.dev/subscribe";
    const DISMISS_KEY = "sun-sub-dismissed-until";
    const SUB_KEY = "sun-subscribed";
    const DISMISS_DAYS = 7;

    if (document.getElementById("sun-bell-btn")) return;

    const style = document.createElement("style");
    style.textContent = `
        /* --- Cloche discrète dans la barre de navigation --- */
        #sun-bell-btn {
            background: rgba(255, 204, 0, 0.14);
            border: 1px solid rgba(255, 204, 0, 0.5);
            color: #ffcc00;
            border-radius: 7px;
            padding: 4px 10px;
            font-size: 0.78rem;
            font-family: 'Fira Code', monospace;
            font-weight: 700;
            cursor: pointer;
            transition: 0.22s;
            display: inline-flex;
            align-items: center;
            gap: 5px;
            white-space: nowrap;
        }
        #sun-bell-btn:hover {
            background: rgba(255, 204, 0, 0.28);
            color: #fff;
            transform: translateY(-1px);
            box-shadow: 0 0 14px rgba(255, 204, 0, 0.4);
        }

        /* --- Panneau éditorial style presse (fermable) --- */
        #sun-sub-card {
            position: fixed;
            bottom: 24px;
            left: 24px;
            width: 340px;
            max-width: calc(100vw - 32px);
            background: rgba(10, 10, 15, 0.96);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 204, 0, 0.35);
            border-top: 3px solid #ffcc00;
            border-radius: 12px;
            padding: 1.25rem 1.35rem 1.2rem;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.85), 0 0 28px rgba(255, 170, 0, 0.12);
            z-index: 9998;
            font-family: 'Inter', -apple-system, sans-serif;
            color: #f3f4f6;
            text-align: left;
            transform: translateY(130%);
            opacity: 0;
            pointer-events: none;
            transition: transform 0.38s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.32s ease;
        }
        #sun-sub-card.visible {
            transform: translateY(0);
            opacity: 1;
            pointer-events: auto;
        }
        #sun-sub-close {
            position: absolute;
            top: 10px;
            right: 12px;
            background: transparent;
            border: none;
            color: #9ca3af;
            font-size: 1.25rem;
            line-height: 1;
            cursor: pointer;
            padding: 4px;
            transition: color 0.2s;
        }
        #sun-sub-close:hover { color: #fff; }
        .sun-sub-kicker {
            font-family: 'Fira Code', monospace;
            font-size: 0.66rem;
            font-weight: 700;
            letter-spacing: 1.4px;
            text-transform: uppercase;
            color: #ffcc00;
            margin-bottom: 0.35rem;
            display: block;
        }
        #sun-sub-card h4 {
            margin: 0 0 0.4rem;
            font-size: 1.02rem;
            font-weight: 800;
            color: #fff;
            line-height: 1.3;
            padding-right: 18px;
        }
        #sun-sub-card p {
            margin: 0 0 0.9rem;
            font-size: 0.82rem;
            line-height: 1.48;
            color: #cbd5e1;
        }
        #sun-sub-form {
            display: flex;
            gap: 6px;
        }
        #sun-sub-email {
            flex: 1;
            min-width: 0;
            padding: 0.58rem 0.72rem;
            border-radius: 7px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            background: rgba(0, 0, 0, 0.55);
            color: #fff;
            font-size: 0.82rem;
            outline: none;
        }
        #sun-sub-email:focus { border-color: #ffcc00; }
        #sun-sub-submit {
            padding: 0.58rem 0.95rem;
            border: none;
            border-radius: 7px;
            background: linear-gradient(135deg, #ff6600, #ffcc00);
            color: #050505;
            font-weight: 800;
            font-size: 0.8rem;
            cursor: pointer;
            white-space: nowrap;
            transition: opacity 0.2s;
        }
        #sun-sub-submit:hover { opacity: 0.9; }
        #sun-sub-status {
            margin-top: 0.5rem;
            font-size: 0.76rem;
            min-height: 1em;
        }
        .sun-sub-note {
            margin-top: 0.45rem;
            font-size: 0.69rem;
            color: #6b7280;
        }
        @media (max-width: 600px) {
            #sun-sub-card { left: 16px; right: 16px; bottom: 16px; width: auto; }
        }
    `;
    document.head.appendChild(style);

    // 1. Bouton cloche dans la barre du haut (pour rouvrir le panneau à tout moment)
    const navBtn = document.createElement("button");
    navBtn.id = "sun-bell-btn";
    navBtn.type = "button";
    navBtn.setAttribute("aria-label", "S'abonner");
    navBtn.innerHTML = `🔔 <span id="sun-bell-lbl"></span>`;

    const target = document.querySelector(".nav-right-tools") || document.querySelector(".lang-toggle") || document.querySelector("nav");
    if (target) target.insertBefore(navBtn, target.firstChild);

    // 2. Carte éditoriale fermable
    const card = document.createElement("aside");
    card.id = "sun-sub-card";
    card.setAttribute("role", "dialog");
    card.setAttribute("aria-label", "Newsletter");
    card.innerHTML = `
        <button id="sun-sub-close" type="button" aria-label="Fermer">&times;</button>
        <span class="sun-sub-kicker" id="sun-sub-kicker"></span>
        <h4 id="sun-sub-title"></h4>
        <p id="sun-sub-desc"></p>
        <form id="sun-sub-form">
            <input id="sun-sub-email" type="email" required />
            <button id="sun-sub-submit" type="submit"></button>
        </form>
        <div id="sun-sub-status"></div>
        <div class="sun-sub-note" id="sun-sub-note"></div>
    `;
    document.body.appendChild(card);

    const isEn = () => document.body.classList.contains("lang-en");
    const isSubscribed = () => localStorage.getItem(SUB_KEY) === "1";
    const isDismissed = () => {
        const until = parseInt(localStorage.getItem(DISMISS_KEY) || "0", 10);
        return Date.now() < until;
    };

    const syncLang = () => {
        const en = isEn();
        const sub = isSubscribed();
        const lbl = document.getElementById("sun-bell-lbl");
        if (lbl) lbl.textContent = sub ? (en ? "Joined" : "Abonné") : (en ? "Subscribe" : "S'abonner");
        card.querySelector("#sun-sub-kicker").textContent = en ? "☀ The Sun Standard · Dispatch" : "☀ L'Étalon Solaire · Lettre";
        card.querySelector("#sun-sub-title").textContent = en
            ? "New essays, straight to your inbox."
            : "Les prochains essais, directement par email.";
        card.querySelector("#sun-sub-desc").textContent = en
            ? "Physics, Lean 4 proofs, econophysics & regenerative tech. No spam, unsubscribe anytime."
            : "Physique, preuves Lean 4, éconophysique et technologie régénérative. Zéro spam.";
        card.querySelector("#sun-sub-email").placeholder = en ? "you@domain.com" : "vous@domaine.com";
        card.querySelector("#sun-sub-submit").textContent = en ? "Join" : "S'abonner";
        card.querySelector("#sun-sub-note").textContent = en ? "Free · Occasional updates only." : "Gratuit · Envois occasionnels uniquement.";
    };
    syncLang();
    window.addEventListener("sun-lang-change", syncLang);

    // 3. Affichage automatique (sauf si déjà abonné ou fermé récemment)
    if (!isSubscribed() && !isDismissed()) {
        setTimeout(() => card.classList.add("visible"), 1200);
    }

    // Fermeture avec mémorisation 7 jours
    card.querySelector("#sun-sub-close").addEventListener("click", () => {
        card.classList.remove("visible");
        localStorage.setItem(DISMISS_KEY, String(Date.now() + DISMISS_DAYS * 86400 * 1000));
    });

    // Réouverture manuelle via la cloche du haut
    navBtn.addEventListener("click", () => {
        card.classList.toggle("visible");
    });

    // 4. Envoi vers Cloudflare Worker / D1
    card.querySelector("#sun-sub-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const email = card.querySelector("#sun-sub-email").value.trim();
        const status = card.querySelector("#sun-sub-status");
        const submit = card.querySelector("#sun-sub-submit");
        submit.disabled = true;
        status.style.color = "#cbd5e1";
        status.textContent = isEn() ? "Sending..." : "Envoi...";

        try {
            const res = await fetch(SUBSCRIBE_URL, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email,
                    lang: isEn() ? "en" : "fr",
                    source_page: window.location.pathname
                })
            });
            const data = await res.json();
            if (!res.ok || !data.ok) throw new Error(data.error || "Erreur");
            status.style.color = "#44ee77";
            status.textContent = isEn() ? "✓ Subscribed! Thank you." : "✓ Abonné ! Merci.";
            localStorage.setItem(SUB_KEY, "1");
            syncLang();
            card.querySelector("#sun-sub-email").value = "";
            setTimeout(() => card.classList.remove("visible"), 2200);
        } catch (err) {
            status.style.color = "#fb7185";
            status.textContent = err.message || (isEn() ? "Error. Try again." : "Erreur. Réessayez.");
        } finally {
            submit.disabled = false;
        }
    });
})();