#!/usr/bin/env python3
import re
from pathlib import Path

UNIFIED_AUTHOR_HTML = """<!-- SECTION AUTEUR & RESSOURCES OPEN-SOURCE UNIFIÉE (CORPUS L'ÉTALON SOLAIRE) -->
<section id="about" class="author-section unified-author-card" aria-label="À propos de l'auteur et ressources">
    <style>
        .unified-author-card,
        .unified-author-card * {
            box-sizing: border-box;
        }
        .unified-author-card {
            margin: 4rem auto 3rem;
            padding: 2.2rem;
            background: linear-gradient(145deg, rgba(12, 16, 26, 0.94), rgba(5, 7, 12, 0.98));
            border: 1px solid rgba(255, 204, 0, 0.28);
            border-top: 4px solid var(--sun-yellow, #ffcc00);
            border-radius: 14px;
            box-shadow: 0 18px 48px rgba(0, 0, 0, 0.65);
            font-family: var(--font-ui, 'Inter', 'Helvetica Neue', sans-serif);
            max-width: 1280px;
        }
        .unified-author-header {
            display: flex;
            align-items: center;
            gap: 1.4rem;
            padding-bottom: 1.5rem;
            margin-bottom: 1.6rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        .unified-author-emblem {
            font-size: 2.6rem;
            line-height: 1;
            padding: 0.85rem;
            border-radius: 14px;
            background: radial-gradient(circle, rgba(255, 204, 0, 0.14) 0%, rgba(0, 229, 255, 0.06) 100%);
            border: 1px solid rgba(255, 204, 0, 0.32);
            box-shadow: 0 0 24px rgba(255, 204, 0, 0.14);
            flex-shrink: 0;
        }
        .unified-author-info h3 {
            color: #ffffff;
            margin: 0 0 0.4rem 0;
            font-size: 1.28rem;
            font-weight: 800;
            letter-spacing: 0.6px;
            text-transform: uppercase;
        }
        .unified-author-role {
            color: var(--sun-yellow, #ffcc00);
            font-family: var(--font-mono, 'Fira Code', monospace);
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 0.55rem;
            display: block;
        }
        .unified-author-info p {
            color: #cbd5e1;
            font-size: 0.92rem;
            line-height: 1.62;
            margin: 0;
            text-align: left;
        }
        .unified-author-links {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            margin-top: 0.85rem;
        }
        .unified-social-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 11px;
            border-radius: 999px;
            font-family: var(--font-mono, 'Fira Code', monospace);
            font-size: 0.72rem;
            font-weight: 600;
            text-decoration: none;
            color: #e2e8f0;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.14);
            transition: all 0.22s ease;
        }
        .unified-social-pill:hover {
            border-color: var(--sun-yellow, #ffcc00);
            color: var(--sun-yellow, #ffcc00);
            transform: translateY(-1px);
        }
        .unified-author-video {
            margin: 1.5rem auto 1.8rem;
            max-width: 680px;
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(255, 204, 0, 0.25);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.6);
            aspect-ratio: 16 / 9;
            background: #000;
        }
        .unified-author-video iframe {
            width: 100%;
            height: 100%;
            border: 0;
            display: block;
        }
        .unified-resources-heading {
            color: var(--sun-yellow, #ffcc00);
            font-family: var(--font-mono, 'Fira Code', monospace);
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            margin-bottom: 1rem;
        }
        .unified-resources-grid {
            display: flex;
            flex-direction: column;
            gap: 1.15rem;
        }
        .unified-theme-row {
            display: grid;
            grid-template-columns: 168px repeat(4, minmax(0, 1fr));
            gap: 0.95rem;
            align-items: stretch;
        }
        .unified-theme-col {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            gap: 0.45rem;
            padding: 1.1rem 0.9rem;
            border-radius: 12px;
            background: linear-gradient(180deg, rgba(255, 255, 255, 0.045), rgba(255, 255, 255, 0.015));
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-left: 4px solid var(--row-accent, #ffcc00);
        }
        .unified-theme-index {
            font-family: var(--font-mono, 'Fira Code', monospace);
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 2px;
            color: var(--row-accent, #ffcc00);
            opacity: 0.85;
        }
        .unified-theme-icon {
            font-size: 1.65rem;
            line-height: 1;
        }
        .unified-theme-text {
            display: flex;
            flex-direction: column;
            gap: 0.28rem;
        }
        .unified-theme-title {
            font-size: 0.84rem;
            font-weight: 800;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            color: var(--row-accent, #ffcc00);
            line-height: 1.3;
        }
        .unified-theme-sub {
            font-family: var(--font-mono, 'Fira Code', monospace);
            font-size: 0.68rem;
            color: #94a3b8;
            line-height: 1.45;
        }
        .unified-res-card {
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-width: 0;
            padding: 1.1rem;
            background: rgba(255, 255, 255, 0.025);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-top: 3px solid var(--card-accent, #ffcc00);
            border-radius: 12px;
            text-decoration: none;
            transition: transform 0.24s ease, border-color 0.24s ease, background 0.24s ease, box-shadow 0.24s ease;
        }
        .unified-res-card:hover {
            transform: translateY(-4px);
            background: rgba(255, 255, 255, 0.048);
            border-color: var(--card-accent, #ffcc00);
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.55);
        }
        .unified-card-head {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            gap: 0.75rem;
            margin-bottom: 0.75rem;
        }
        .unified-card-logo {
            width: 100%;
            max-width: 150px;
            aspect-ratio: 1 / 1;
            height: auto;
            border-radius: 14px;
            object-fit: cover;
            background: #060911;
            border: 1px solid rgba(255, 255, 255, 0.16);
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.55);
            transition: transform 0.28s ease, border-color 0.28s ease;
        }
        .unified-res-card:hover .unified-card-logo {
            transform: scale(1.06);
            border-color: var(--card-accent, #ffcc00);
        }
        .unified-res-card h4 {
            color: var(--card-accent, #ffcc00);
            font-size: 0.96rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.35;
            text-align: center;
        }
        .unified-res-card h4 a {
            color: inherit;
            text-decoration: none;
        }
        .unified-res-card h4 a:hover {
            text-decoration: underline;
        }
        .unified-res-card p {
            color: #94a3b8;
            font-size: 0.81rem;
            line-height: 1.52;
            margin: 0;
            text-align: left;
        }
        .unified-card-footer {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
            margin-top: 0.85rem;
            padding-top: 0.6rem;
            border-top: 1px dashed rgba(255, 255, 255, 0.08);
        }
        .unified-repo-tag {
            display: inline-block;
            font-family: var(--font-mono, 'Fira Code', monospace);
            font-size: 0.71rem;
            font-weight: 600;
            color: var(--card-accent, #ffcc00);
            text-decoration: none;
            opacity: 0.92;
        }
        .unified-repo-tag:hover {
            opacity: 1;
            text-decoration: underline;
        }
        @media (max-width: 1080px) {
            .unified-theme-row {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .unified-theme-col {
                grid-column: 1 / -1;
                flex-direction: row;
                justify-content: flex-start;
                text-align: left;
                gap: 0.85rem;
                padding: 0.85rem 1.1rem;
            }
            .unified-theme-text {
                flex-direction: row;
                flex-wrap: wrap;
                align-items: baseline;
                gap: 0.25rem 0.75rem;
            }
        }
        @media (max-width: 580px) {
            .unified-author-card {
                padding: 1.4rem 1.1rem;
            }
            .unified-author-header {
                flex-direction: column;
                text-align: center;
            }
            .unified-author-info p {
                text-align: center;
            }
            .unified-author-links {
                justify-content: center;
            }
            .unified-theme-row {
                grid-template-columns: 1fr;
            }
        }
    </style>

    <div class="unified-author-header">
        <div class="unified-author-emblem" aria-hidden="true">☀️🌱🐚</div>
        <div class="unified-author-info">
            <h3>Pascal Ranoroarijaona (Ranaora)</h3>
            <span class="unified-author-role">
                <span lang="fr">Ingénieur en Informatique (HPC) &amp; Chercheur Indépendant · Information Physics Institute (Sydney)</span>
                <span lang="en">Computer Engineer (HPC) &amp; Independent Researcher · Information Physics Institute (Sydney)</span>
            </span>
            <p lang="fr">
                Fondateur de <strong>Lemuria Technologies</strong> et de l'ONG <strong>Angovo</strong> (Madagascar), auteur de <em>L'Étalon Solaire</em>, de <a href="https://www.livre-bitcoin.fr/" target="_blank" rel="noopener" style="color:var(--sun-yellow, #ffcc00);"><em>Le Livre Bitcoin</em></a> et des ouvrages libres <a href="https://www.thesunstandard.net/docs/HomoBiodiversitas.pdf" target="_blank" rel="noopener" style="color:#44ee77;"><em>Homo Biodiversitas</em></a> &amp; <a href="https://www.sufficiencyprotocol.org/HorizonZero.pdf" target="_blank" rel="noopener" style="color:#00e5ff;"><em>Horizon Zéro</em></a>. Ayant vécu sur <strong>4 continents</strong> et parcouru <strong>plus de 40 pays</strong>, il a absorbé au fil d'une vie dense une mosaïque d'expériences culturelles, humaines et scientifiques. Il utilise aujourd'hui l'Intelligence Artificielle comme levier de synthèse pour relier les grandes disciplines humaines — <strong>philosophie, économie, éconophysique, physique, mathématiques, écologie, environnement, agriculture, informatique, psychisme, mythes et traditions</strong> — un cheminement qui lui a fait mesurer à quel point nous sommes devenus aveugles au monde réel dans lequel nous habitons, oubliant la physique, les mathématiques et les limites planétaires au profit d'une opulence fictive et court-termiste. Il garde néanmoins une foi profonde en l'ingéniosité humaine : en réconciliant la science, la sobriété et la technologie au service du vivant, nous avons déjà entre nos mains tout ce qu'il faut pour inverser la vapeur. Il dévelope de la technologie open-source au service du <em>Capital Vie</em> et du <em>Fihavanana</em>. Une expérience de mort imminente à l'âge de 9 ans et une sortie hors du corps, face au <strong>grand voile blanc</strong>, lui ont révélé que nous sommes bien plus que ce que nous pensons être. Il porte en lui une sagesse ainsi que de vieilles bribes de souvenirs et de mémoires hérités de ses ancêtres. 
            </p>
            <p lang="en">
                Founder of <strong>Lemuria Technologies</strong> and the <strong>Angovo</strong> NGO (Madagascar), author of <em>The Sun Standard</em>, <a href="https://www.livre-bitcoin.fr/" target="_blank" rel="noopener" style="color:var(--sun-yellow, #ffcc00);"><em>The Bitcoin Book</em></a>, and free online books <a href="https://www.thesunstandard.net/docs/HomoBiodiversitas.pdf" target="_blank" rel="noopener" style="color:#44ee77;"><em>Homo Biodiversitas</em></a> &amp; <a href="https://www.sufficiencyprotocol.org/HorizonZero.pdf" target="_blank" rel="noopener" style="color:#00e5ff;"><em>Horizon Zero</em></a>. Having lived across <strong>4 continents</strong> and traveled through <strong>more than 40 countries</strong>, he has absorbed a dense tapestry of cultural, human, and scientific perspectives along his journey. Today, he uses Artificial Intelligence as a synthesis catalyst to bridge major fields of human knowledge—<strong>philosophy, economics, econophysics, physics, mathematics, ecology, environment, agriculture, computer science, psyche, myths, and traditional wisdom</strong>—a path that revealed how blind we have become to the physical world we inhabit, forgetting physics, mathematics, and planetary boundaries to indulge in a fictitious, short-term opulence. Yet he remains deeply optimistic and steadfast in his faith in Humanity: by realigning science, temperance, and technology in service of the living world, we already hold everything needed to turn the tide. He carries within himself a wisdom, as well as old fragments of recollections and memories inherited from his ancestors.
            </p>
            <div class="unified-author-links">
                <a href="https://github.com/pascalranoroarijaona/" target="_blank" rel="noopener" class="unified-social-pill">🐙 GitHub</a>
                <a href="https://www.thesunstandard.net/" target="_blank" rel="noopener" class="unified-social-pill">☀️ TheSunStandard.net</a>
                <a href="https://www.regenerativecompute.io/" target="_blank" rel="noopener" class="unified-social-pill">🌱 RegenerativeCompute.io</a>
                <a href="https://www.livre-bitcoin.fr/" target="_blank" rel="noopener" class="unified-social-pill">📘 Livre-Bitcoin.fr</a>
                <a href="https://www.simulateur-bitcoin.fr/" target="_blank" rel="noopener" class="unified-social-pill">⛏️ Simulateur-Bitcoin.fr</a>
                <a href="https://www.compteur-bitcoin.fr/" target="_blank" rel="noopener" class="unified-social-pill">📈 Compteur-Bitcoin.fr</a>
                <a href="https://pascalranoroarijaona.github.io/Trinity/" target="_blank" rel="noopener" class="unified-social-pill">🔱 Trinity to Survive Synthetic Hallucination Era : What - When - Who</a>
                <a href="https://github.com/pascalranoroarijaona/wellbeing-framework" target="_blank" rel="noopener" class="unified-social-pill">🌿🧘🏻‍♀️🧖🏻‍♀️ Scientific Wellbeing Unit (WU) Framework - From Human Flourishing to Planetary Resource Stocks via Thermodynamic Consensus.</a>
                <a href="https://pascalranoroarijaona.github.io/noosphere-scientifique/" target="_blank" rel="noopener" class="unified-social-pill">⚛️ Noosphere Scientifique - Remind Pokemons and Geralt who the True Bosses are on Earth.</a>
                <a href="https://pascalranoroarijaona.github.io/Republique6/" target="_blank" rel="noopener" class="unified-social-pill">6️⃣ République 6 - Few critical vulnerabilities identified in civilization operating system by IA.</a>
                <span class="unified-social-pill" style="cursor:default; color:#44ee77; border-color:rgba(68,238,119,0.3);">📍 French/Australian/Madagascan located Sydney/Antsirabe, Lemuria - Born in Nairobi Kenya, Married to China/Indonesia/Malaysia, Middle-Earth Human · Fihavanana</span>
            </div>
        </div>
    </div>

    <div class="unified-author-video">
        <iframe width="560" height="315" src="https://www.youtube.com/embed/hpMTGpB0zM0?si=PRPLvFPxi1Krexno" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    </div>

    <div class="unified-resources-heading">
        <span lang="fr">🧭 Explorez mon Univers : Écosystème de Recherche, Livres, ONG &amp; Dépôts Open-Source</span>
        <span lang="en">🧭 Explore my Universe: Research Ecosystem, Books, NGO &amp; Open-Source Repositories</span>
    </div>

    <div class="unified-resources-grid">

        <!-- ═══ LIGNE 1 : IMPACT, PILIERS & VÉRITÉ ═══ -->
        <div class="unified-theme-row" style="--row-accent: #ffcc00;">
            <div class="unified-theme-col">
                <span class="unified-theme-index">01</span>
                <span class="unified-theme-icon" aria-hidden="true">🧭</span>
                <div class="unified-theme-text">
                    <strong class="unified-theme-title">
                        <span lang="fr">Impact &amp; Piliers</span>
                        <span lang="en">Impact &amp; Pillars</span>
                    </strong>
                    <span class="unified-theme-sub">
                        <span lang="fr">Terrain · Théorie · Matériel · Vérité</span>
                        <span lang="en">Field · Theory · Hardware · Truth</span>
                    </span>
                </div>
            </div>

            <!-- 1 : Angovo (Projet ONG Madagascar — IA & Énergie) -->
            <a href="http://51.161.163.32:8502/?m=PITCH&LG=FR" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #10b981;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-angovo.png" alt="Projet ONG Angovo Madagascar" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>🇲🇬 Angovo · ONG Madagascar</h4>
                    </div>
                    <p>
                        <span lang="fr">Projet d'ONG dédié à Madagascar pour développer l'accès souverain à l'énergie décarbonée et l'éducation à l'Intelligence Artificielle au service des communautés locales.</span>
                        <span lang="en">NGO initiative dedicated to Madagascar to develop sovereign clean energy access and local Artificial Intelligence education empowering Malagasy communities.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🌱 <span lang="fr">Voir le Pitch Angovo →</span><span lang="en">View Angovo Pitch →</span></span>
                </div>
            </a>

            <!-- 2 : The Sun Standard -->
            <a href="https://www.thesunstandard.net/" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #ffcc00;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-sunstandard.jpg" alt="The Sun Standard" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>☀️ The Sun Standard</h4>
                    </div>
                    <p>
                        <span lang="fr">Portail théorique bilingue : temps thermique KMS, preuves formelles Lean 4 et éconophysique solaire post-PIB.</span>
                        <span lang="en">Bilingual theoretical portal: KMS thermal time, Lean 4 formal proofs, and post-GDP solar econophysics.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🌐 www.thesunstandard.net</span>
                </div>
            </a>

            <!-- 3 : Regenerative Compute -->
            <a href="https://www.regenerativecompute.io/" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #44ee77;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-lemuriatech.jpg" alt="Lemuria Technologies" class="unified-card-logo" onerror="if(!this.dataset.fb){this.dataset.fb='1';this.src='../assets/images/logo-lemuriatech.png';}else{this.style.display='none';}">
                        <h4>🌱 Regenerative Compute</h4>
                    </div>
                    <p>
                        <span lang="fr">Ingénierie matérielle (Lemuria Tech) : du BitTerrarium™ de bureau (17 W) aux mines Brownfield mégawatt &amp; MOF-303.</span>
                        <span lang="en">Hardware execution (Lemuria Tech): from 17 W desktop BitTerrarium™ units to megawatt Brownfield mines &amp; MOF-303.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🌐 Voir le site</span>
                </div>
            </a>

            <!-- 4 : Protocole Trinité -->
            <a href="https://pascalranoroarijaona.github.io/Trinity/" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #00e5ff;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-trinity.png" alt="Protocole Trinité" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>👁️ Protocole Trinité</h4>
                    </div>
                    <p>
                        <span lang="fr">Comme dans <em>Matrix</em>, il faut toujours <strong>Trinity</strong> pour nous sauver de la folie des hallucinations synthétiques et nous ouvrir l'accès direct à <strong>la Source</strong> : intégrité prouvée par le triplet <strong>Qui · Quoi · Quand</strong> (Nostr + SHA-256 + OpenTimestamps).</span>
                        <span lang="en">Just like in <em>The Matrix</em>, it takes <strong>Trinity</strong> to rescue us from the madness of synthetic hallucinations and guide us straight back to <strong>the Source</strong>: integrity anchored via the <strong>Who · What · When</strong> triplet (Nostr + SHA-256 + OpenTimestamps).</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🕶️ Qui · Quoi · Quand → La Source</span>
                </div>
            </a>
        </div>

        <!-- ═══ LIGNE 2 : PILE BIOPHYSIQUE & PLANÉTAIRE ═══ -->
        <div class="unified-theme-row" style="--row-accent: #34d399;">
            <div class="unified-theme-col">
                <span class="unified-theme-index">02</span>
                <span class="unified-theme-icon" aria-hidden="true">🌍</span>
                <div class="unified-theme-text">
                    <strong class="unified-theme-title">
                        <span lang="fr">Pile Biophysique</span>
                        <span lang="en">Biophysical Stack</span>
                    </strong>
                    <span class="unified-theme-sub">
                        <span lang="fr">WU · Limites · Identité · H3</span>
                        <span lang="en">WU · Boundaries · Identity · H3</span>
                    </span>
                </div>
            </div>

            <!-- 5 : Wellbeing Framework (WU) -->
            <a href="https://github.com/pascalranoroarijaona/wellbeing-framework" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #fb923c;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-wellbeingframework.png" alt="Wellbeing Framework" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>🌿 Wellbeing Framework (WU)</h4>
                    </div>
                    <p>
                        <span lang="fr">Comptabilité biophysique open-source en Unités de Bien-Être (WU/kWh) pour transcender les limites destructrices du PIB.</span>
                        <span lang="en">Open-source biophysical accounting in Wellbeing Units (WU/kWh) designed to transcend destructive GDP metrics.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🐙 Open-Source Repo →</span>
                </div>
            </a>

            <!-- 6 : Sufficiency Protocol -->
            <a href="https://github.com/pascalranoroarijaona/sufficiency-protocol" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #c084fc;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-sufficiencyprotocol.png" alt="Sufficiency Protocol" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>⚙️ Protocole de Suffisance</h4>
                    </div>
                    <p>
                        <span lang="fr">Limites planétaires, budgets exergétiques et gouvernance écologique open-source auditables par Preuve de Travail.</span>
                        <span lang="en">Open-source planetary boundaries, exergy budgets, and ecological governance auditable via Proof-of-Work.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🐙 Open-Source Repo →</span>
                </div>
            </a>

            <!-- 7 : Kaya Wellbeing Identity -->
            <a href="https://github.com/pascalranoroarijaona/wellbeing-identity" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #22d3ee;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-kayawellbeing.png" alt="Kaya Wellbeing Identity" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>🪪 Kaya Wellbeing Identity</h4>
                    </div>
                    <p>
                        <span lang="fr">Identité souveraine open-source (Solid PODs &amp; Preuve d'Humanité) reliant la couverture de Markov de l'individu à son empreinte biophysique.</span>
                        <span lang="en">Open-source sovereign identity (Solid PODs &amp; Proof-of-Personhood) linking an individual's Markov blanket to their biophysical footprint.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🐙 wellbeing-identity →</span>
                </div>
            </a>

            <!-- 8 : Web of Life (Mega-POD) -->
            <a href="https://github.com/pascalranoroarijaona/WebOfLife" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #34d399;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/weboflife.jpg" alt="Web of Life" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>🕸️ Web of Life (Mega-POD)</h4>
                    </div>
                    <p>
                        <span lang="fr">Jumeau numérique planétaire open-source en TypeScript sur grille hexagonale H3 couplant PoW, PoEW et cogénération MARL.</span>
                        <span lang="en">Open-source planetary TypeScript digital twin on Uber H3 hexagonal grid coupling PoW, PoEW, and MARL cogeneration.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">🐙 Open-Source Repo →</span>
                </div>
            </a>
        </div>

        <!-- ═══ LIGNE 3 : ÉCOSYSTÈME BITCOIN (100 % DÉDIÉE) ═══ -->
        <div class="unified-theme-row" style="--row-accent: #f7931a;">
            <div class="unified-theme-col">
                <span class="unified-theme-index">03</span>
                <span class="unified-theme-icon" aria-hidden="true">₿</span>
                <div class="unified-theme-text">
                    <strong class="unified-theme-title">
                        <span lang="fr">Bitcoin</span>
                        <span lang="en">Bitcoin</span>
                    </strong>
                    <span class="unified-theme-sub">
                        <span lang="fr">Livre · Science · Minage · Cycles</span>
                        <span lang="en">Book · Science · Mining · Cycles</span>
                    </span>
                </div>
            </div>

            <!-- 9 : Le Livre Bitcoin (édition publiée / dépôt privé) -->
            <a href="https://www.livre-bitcoin.fr/" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #f7931a;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/JohnNashPoW.png" alt="Le Livre Bitcoin" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>📘 Le Livre Bitcoin</h4>
                    </div>
                    <p>
                        <span lang="fr">Ouvrage de référence accessible sur la souveraineté monétaire, la thermodynamique de la rareté et l'histoire de Bitcoin (édition publiée, dépôt privé).</span>
                        <span lang="en">Comprehensive French reference book on monetary sovereignty, thermodynamics of scarcity, and Bitcoin's foundations (published edition, private repo).</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">📖 www.livre-bitcoin.fr</span>
                </div>
            </a>

            <!-- 10 : Bitcoin Is Science (10 slides & vidéo) -->
            <a href="https://github.com/pascalranoroarijaona/BitcoinIsScience" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #00e5ff;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-bitcoinisscience.png" alt="Bitcoin Is Science" class="unified-card-logo" onerror="this.style.display='none';this.nextElementSibling.style.display='flex';">
                        <div aria-hidden="true" style="display:none; width:100%; max-width:150px; aspect-ratio:1/1; border-radius:14px; background:radial-gradient(circle at 50% 45%, rgba(247,147,26,0.22) 0%, rgba(0,229,255,0.14) 55%, #060911 100%); border:1px dashed rgba(0,229,255,0.55); box-shadow:0 6px 18px rgba(0,0,0,0.55); align-items:center; justify-content:center; flex-direction:column; gap:8px; font-family:var(--font-mono, 'Fira Code', monospace);">
                            <span style="font-size:2.3rem; line-height:1;">⚛️₿</span>
                            <span style="font-size:0.6rem; letter-spacing:1.4px; color:#00e5ff; text-transform:uppercase;">
                                <span lang="fr">Logo bientôt</span>
                                <span lang="en">Logo soon</span>
                            </span>
                        </div>
                        <h4>⚛️ Bitcoin Is Science</h4>
                    </div>
                    <p>
                        <span lang="fr"><em>Le Registre de Nakamoto</em> : 10 slides et vidéo présentant Bitcoin comme science appliquée — entropie (Carnot), régulation (Torricelli), information &amp; cryptographie (Shannon, Shamir, Higgs), équilibre de Nash, Kardashev, Moore et émergie (Odum).</span>
                        <span lang="en"><em>The Nakamoto Ledger</em>: 10 slides and a video presenting Bitcoin as applied science—entropy (Carnot), regulation (Torricelli), information &amp; cryptography (Shannon, Shamir, Higgs), Nash equilibrium, Kardashev, Moore, and emergy (Odum).</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">
                        🐙 <span lang="fr">10 Slides &amp; Vidéo →</span><span lang="en">10 Slides &amp; Video →</span>
                    </span>
                </div>
            </a>

            <!-- 11 : Simulateur Bitcoin (simulateur de minage + code open-source) -->
            <div class="unified-res-card" style="--card-accent: #fbbf24;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-simbtc.png" alt="Simulateur Bitcoin" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4><a href="https://www.simulateur-bitcoin.fr/" target="_blank" rel="noopener">⛏️ Simulateur Bitcoin</a></h4>
                    </div>
                    <p>
                        <span lang="fr">Simulateur open-source de minage Bitcoin : modélisation du hashrate, de la consommation électrique, de la difficulté réseau et de la rentabilité des ASICs.</span>
                        <span lang="en">Open-source Bitcoin mining simulator: modeling hashrate, power consumption, network difficulty adjustments, and ASIC profitability.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <a href="https://www.simulateur-bitcoin.fr/" target="_blank" rel="noopener" class="unified-repo-tag">🌐 App</a>
                    <a href="https://github.com/pascalranoroarijaona/simulateur-bitcoin" target="_blank" rel="noopener" class="unified-repo-tag">🐙 Code →</a>
                </div>
            </div>

            <!-- 12 : Compteur Bitcoin (trajectoire & rendement possible + code open-source) -->
            <div class="unified-res-card" style="--card-accent: #38bdf8;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-countbtc.png" alt="Compteur Bitcoin" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4><a href="https://www.compteur-bitcoin.fr/" target="_blank" rel="noopener">📈 Compteur Bitcoin</a></h4>
                    </div>
                    <p>
                        <span lang="fr">Observatoire open-source en temps réel de la trajectoire du réseau Bitcoin, des cycles de Halving et des projections de rendement possible.</span>
                        <span lang="en">Open-source real-time observatory tracking Bitcoin's network trajectory, Halving cycles, and potential yield projections.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <a href="https://www.compteur-bitcoin.fr/" target="_blank" rel="noopener" class="unified-repo-tag">🌐 Live</a>
                    <a href="https://github.com/pascalranoroarijaona/compteur-bitcoin" target="_blank" rel="noopener" class="unified-repo-tag">🐙 Code →</a>
                </div>
            </div>
        </div>

        <!-- ═══ LIGNE 4 : LIVRES LIBRES, JEU & CITÉ ═══ -->
        <div class="unified-theme-row" style="--row-accent: #60a5fa;">
            <div class="unified-theme-col">
                <span class="unified-theme-index">04</span>
                <span class="unified-theme-icon" aria-hidden="true">📚</span>
                <div class="unified-theme-text">
                    <strong class="unified-theme-title">
                        <span lang="fr">Livres, Jeu &amp; Cité</span>
                        <span lang="en">Books, Game &amp; Civic</span>
                    </strong>
                    <span class="unified-theme-sub">
                        <span lang="fr">Essais · Duel · Constitution</span>
                        <span lang="en">Essays · Duel · Constitution</span>
                    </span>
                </div>
            </div>

            <!-- 13 : Homo Biodiversitas (Livre gratuit en ligne) -->
            <a href="https://www.thesunstandard.net/docs/HomoBiodiversitas.pdf" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #a3e635;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-homobiodiversitas.png" alt="Homo Biodiversitas" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4>🌱 Homo Biodiversitas</h4>
                    </div>
                    <p>
                        <span lang="fr">Livre gratuit en accès libre sur la symbiose entre la Noosphère, la souveraineté cryptographique et la régénération du vivant.</span>
                        <span lang="en">Free open-access book exploring the symbiosis between the Noosphere, cryptographic sovereignty, and living ecosystems.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">📄 HomoBiodiversitas.pdf →</span>
                </div>
            </a>

            <!-- 14 : Horizon Zéro (Livre gratuit en ligne) -->
            <a href="https://www.sufficiencyprotocol.org/HorizonZero.pdf" target="_blank" rel="noopener" class="unified-res-card" style="--card-accent: #38bdf8;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-horizonzero.png" alt="Horizon Zéro" class="unified-card-logo" onerror="if(!this.dataset.fb){this.dataset.fb='1';this.src='../assets/images/HorizonZero.png';}else{this.style.display='none';}">
                        <h4>🚀 Horizon Zéro</h4>
                    </div>
                    <p>
                        <span lang="fr">Livre gratuit en accès libre dédié à l'architecture civilisationnelle et à l'ingénierie régénérative à l'horizon 2044.</span>
                        <span lang="en">Free open-access book dedicated to civilizational architecture and regenerative engineering toward the 2044 horizon.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <span class="unified-repo-tag">📄 HorizonZero.pdf →</span>
                </div>
            </a>

            <!-- 15 : Noosphère Scientifique (Jeu de cartes stratégique) -->
            <div class="unified-res-card" style="--card-accent: #f59e0b;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-noosphere-scientifique.png" alt="Noosphère Scientifique" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4><a href="https://pascalranoroarijaona.github.io/noosphere-scientifique/" target="_blank" rel="noopener">🃏 Noosphère Scientifique</a></h4>
                    </div>
                    <p>
                        <span lang="fr">Jeu de cartes stratégique open-source (<em>Les Boss de la Terre</em>) : duel asymétrique opposant <strong>Les Régénérateurs</strong> aux <strong>Destructeurs</strong> autour de la physique, de l'écologie et des limites planétaires.</span>
                        <span lang="en">Open-source strategic card game (<em>The Bosses of Earth</em>): an asymmetric duel pitting <strong>The Regenerators</strong> against <strong>The Destroyers</strong> across physics, ecology, and planetary boundaries.</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <a href="https://pascalranoroarijaona.github.io/noosphere-scientifique/" target="_blank" rel="noopener" class="unified-repo-tag">🎮 <span lang="fr">Jouer</span><span lang="en">Play</span></a>
                    <a href="https://github.com/pascalranoroarijaona/noosphere-scientifique" target="_blank" rel="noopener" class="unified-repo-tag">🐙 Code →</a>
                </div>
            </div>

            <!-- 16 : République 6 (Constitution biophysique & démocratie directe) -->
            <div class="unified-res-card" style="--card-accent: #3b82f6;">
                <div>
                    <div class="unified-card-head">
                        <img src="../assets/images/logo-republique6.png" alt="République 6" class="unified-card-logo" onerror="this.style.display='none'">
                        <h4><a href="https://pascalranoroarijaona.github.io/Republique6/" target="_blank" rel="noopener">⚖️ République 6</a></h4>
                    </div>
                    <p>
                        <span lang="fr">Projet civique et constitutionnel open-source : réinventer la démocratie directe à l'ère biophysique (<em>Liberté · Égalité · Fraternité · Biocénose</em>).</span>
                        <span lang="en">Open-source civic and constitutional blueprint: reimagining direct democracy within biophysical limits (<em>Liberty · Equality · Fraternity · Biocenosis</em>).</span>
                    </p>
                </div>
                <div class="unified-card-footer">
                    <a href="https://pascalranoroarijaona.github.io/Republique6/" target="_blank" rel="noopener" class="unified-repo-tag">🌐 <span lang="fr">Portail</span><span lang="en">Portal</span></a>
                    <a href="https://github.com/pascalranoroarijaona/Republique6" target="_blank" rel="noopener" class="unified-repo-tag">🐙 Code →</a>
                </div>
            </div>
        </div>

    </div>
</section>"""


def get_author_html(is_root: bool = False) -> str:
    """Adapte les chemins d'images : 'assets/images/' pour la racine, '../assets/images/' pour pages/."""
    if not is_root:
        return UNIFIED_AUTHOR_HTML
    html = UNIFIED_AUTHOR_HTML.replace('src="../assets/images/', 'src="assets/images/')
    html = html.replace("this.src='../assets/images/", "this.src='assets/images/")
    return html


def replace_author_block(html_text: str, is_root: bool = False) -> tuple[str, bool]:
    """Remplace <section class="...unified-author-card"> ou <div class="...author-section">."""
    author_html = get_author_html(is_root=is_root)
    sec_pattern = re.compile(
        r'(?:<!--[^\n]*AUTEUR[^\n]*-->\s*)?<section\s+class=["\'][^"\']*\bunified-author-card\b[^"\']*["\'][^>]*>.*?</section>',
        re.IGNORECASE | re.DOTALL,
    )
    if sec_pattern.search(html_text):
        return sec_pattern.sub(lambda _: author_html, html_text, count=1), True

    match = re.search(r'<div\s+class=["\'][^"\']*\bauthor-section\b[^"\']*["\'][^>]*>', html_text)
    if not match:
        return html_text, False

    start_idx = match.start()
    pos = match.end()
    depth = 1
    tag_pattern = re.compile(r"<!--.*?-->|<(/?)div\b[^>]*>", re.IGNORECASE | re.DOTALL)

    while depth > 0:
        tag_match = tag_pattern.search(html_text, pos)
        if not tag_match:
            return html_text, False
        if tag_match.group(0).startswith("<!--"):
            pos = tag_match.end()
            continue
        if tag_match.group(1) == "/":
            depth -= 1
        else:
            depth += 1
        pos = tag_match.end()

    prefix = re.sub(r"<!--[^\n]*AUTEUR[^\n]*-->\s*$", "", html_text[:start_idx], flags=re.IGNORECASE)
    return prefix + author_html + html_text[pos:], True


def insert_if_missing(html_text: str, is_root: bool = False) -> tuple[str, bool]:
    """Insère la section auteur avant le feedback, la navigation ou le footer si absente."""
    author_html = get_author_html(is_root=is_root)
    for anchor in ['<div class="feedback-container">', '<div class="article-navigation">', "<footer>"]:
        idx = html_text.find(anchor)
        if idx != -1:
            return html_text[:idx] + author_html + "\n\n    " + html_text[idx:], True
    return html_text, False


def harmonize_file(fpath: Path, is_root: bool = False) -> bool:
    if not fpath.exists():
        return False
    content = fpath.read_text(encoding="utf-8")
    updated_content, replaced = replace_author_block(content, is_root=is_root)
    action = "Mis à jour"
    if not replaced:
        updated_content, replaced = insert_if_missing(content, is_root=is_root)
        action = "Inséré"

    if replaced and updated_content != content:
        fpath.write_text(updated_content, encoding="utf-8")
        print(f"[OK - Auteur {action}] {fpath.name}")
        return True
    return False


def main():
    repo_root = Path(__file__).resolve().parent.parent
    pages_dir = repo_root / "pages"

    targets = [(repo_root / "index.html", True)] + [
        (p, False) for p in sorted(pages_dir.glob("*.html")) if p.name != "index.html"
    ]
    for fpath, is_root in targets:
        harmonize_file(fpath, is_root=is_root)


if __name__ == "__main__":
    main()