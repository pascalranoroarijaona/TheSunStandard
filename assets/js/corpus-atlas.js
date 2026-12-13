/* /assets/js/corpus-atlas.js — Unified Navigation Atlas, Plain-Language Enclaves & Live Timechain Telemetry */
(function () {
    const CORPUS = [
        // Track 1: The Core Tetralogy
        {
            track: 'tetralogy', file: 'l-univers-participatif.html', badge: 'ACTE I',
            fr: "L'Éveil de l'Univers Participatif (It from Bit)",
            en: 'Awakening of the Participatory Universe (It from Bit)',
            enclave_title_fr: "L'Information n'est pas virtuelle : chaque bit pèse de la vraie chaleur",
            enclave_title_en: 'Information Is Never Weightless: Every Bit Costs Real Physical Heat',
            enclave_fr: "Pour le dire simplement : quand vous effacez un fichier ou validez une transaction, ce n'est pas de la magie immatérielle dans un « nuage ». Depuis Rolf Landauer et John Archibald Wheeler, la physique démontre que chaque bit d'information ancré dans le réel exige une dépense minimale d'énergie irréversible. C'est pour cette raison qu'une monnaie ou une vérité détachée de l'énergie finit toujours par dériver en illusion, tandis qu'une preuve ancrée dans la thermodynamique garde les pieds sur Terre.",
            enclave_en: "In plain words: deleting a file or settling a transaction is never weightless magic floating in a 'cloud.' Since Rolf Landauer and John Archibald Wheeler, physics has shown that anchoring or erasing a single bit of information demands a strict minimum of irreversible physical energy. That is why any currency or truth severed from energy eventually drifts into illusion, whereas a proof rooted in thermodynamics stays grounded in reality."
        },
        {
            track: 'tetralogy', file: 'le-monde-est-complexe.html', badge: 'ACTE II',
            fr: 'Le Monde est Complexe (z = a + ib)',
            en: 'The World is Complex (z = a + ib)',
            enclave_title_fr: "Une boussole à deux aiguilles : le compte bancaire ne voit que la moitié du réel",
            enclave_title_en: 'A Two-Needle Compass: Price Tags Only See Half of Reality',
            enclave_fr: "Notre économie actuelle essaie de piloter une planète vivante avec un seul chiffre sur une ligne droite : le prix monétaire. C'est comme vouloir naviguer en haute mer avec une boussole bloquée sur un seul axe. Ajouter la dimension complexe (z = a + ib), c'est simplement rendre à nos outils de mesure leur seconde aiguille : à côté de la quantité comptable immédiate (a), mesurer la phase vitale, la mémoire thermique et le rythme de régénération du vivant (ib).",
            enclave_en: "Modern economics tries to steer a living planet using a single number on a flat line: monetary price. That is like sailing an ocean with a compass glued to one axis. Moving to complex numbers (z = a + ib) simply restores the missing second needle: alongside immediate accounting quantity (a), it tracks vital phase, thermal memory, and the regeneration rhythm of living ecosystems (ib)."
        },
        {
            track: 'tetralogy', file: 'nautile-nakamoto.html', badge: 'ACTE III',
            fr: 'Le Nautile de Nakamoto (Hélice Bimétrique)',
            en: 'The Nakamoto Nautilus (Bimetric Helix)',
            enclave_title_fr: "Pourquoi la vie construit des coquilles chambre par chambre",
            enclave_title_en: 'Why Living Creatures Build Their Shells Chamber by Chamber',
            enclave_fr: "Regardez un nautile au fond des océans : il grandit en sécrétant une nouvelle loge plus vaste devant lui tout en scellant hermétiquement les loges précédentes qui lui servent de flotteur indestructible. La chaîne de blocs fonctionne exactement sur ce modèle biologique : toutes les dix minutes, l'humanité scelle une loge d'histoire infalsifiable derrière une membrane protectrice (couverture de Markov), nous permettant d'avancer dans l'inconnu sans que personne puisse réécrire le passé.",
            enclave_en: "Look at a chambered nautilus in the deep ocean: it grows by secreting a wider chamber ahead while sealing its older chambers behind as an indestructible buoyancy anchor. The timechain follows that exact biological blueprint: every ten minutes, humanity seals a chamber of tamper-proof history behind a protective Markov membrane, letting us move forward without anyone rewriting the past."
        },
        {
            track: 'tetralogy', file: 'matrice-inversee.html', badge: 'ACTE IV',
            fr: 'La Matrice Inversée (Calcul Régénératif)',
            en: 'The Inverted Matrix (Regenerative Compute)',
            enclave_title_fr: "Faire des ordinateurs les radiateurs fertiles des serres et de l'eau douce",
            enclave_title_en: 'Turning Computers into Fertile Heaters for Greenhouses and Clean Water',
            enclave_fr: "Dans le film Matrix, des machines vampirisent la chaleur du vivant. Inverser la Matrice, c'est faire exactement l'opposé dans le monde réel : au lieu de gaspiller la chaleur de nos processeurs dans des tours de refroidissement géantes, nous plongeons ces puces sous terre dans des bains thermiques propres pour chauffer gratuitement des racines en aquaponie, distiller de l'eau potable et réhabiliter d'anciennes mines.",
            enclave_en: "In The Matrix, machines harvest heat from living bodies. Inverting the Matrix means engineering the exact opposite in the real world: instead of venting computer heat into the sky through giant cooling towers, we immerse chips underground in clean dielectric baths to warm aquaponic roots, distill fresh water, and rehabilitate abandoned mines."
        },

        // Track 2: Spectral & Complex Time Bridges
        {
            track: 'math', file: 'nakamoto-riemann.html', badge: 'ZÊTA · 144',
            fr: "L'Invariant Critique : Riemann & Nakamoto",
            en: 'The Critical Invariant: Riemann & Nakamoto',
            enclave_title_fr: "Le métronome planétaire : garder 144 battements par jour au milieu de la tempête",
            enclave_title_en: 'The Planetary Metronome: Holding 144 Beats a Day Through Any Storm',
            enclave_fr: "Comment des millions d'inconnus qui ne se font pas confiance réussissent-ils à accorder leurs montres sans chef d'orchestre central ? Comme un violoniste qui ajuste la tension de sa corde pour rester sur la note juste, l'ajustement automatique de difficulté ramène constamment le réseau sur sa ligne d'équilibre critique de 144 blocs par jour — ni emballé par la fièvre spéculative, ni figé par les pannes.",
            enclave_en: "How do millions of strangers with no central conductor keep the exact same rhythm across Earth? Like a luthier retuning string tension to hold pure pitch, automatic difficulty adjustment continually pulls the network back onto its critical balance line of 144 blocks per day—neither racing out of control in booms nor stalling during shocks."
        },
        {
            track: 'math', file: 'fokker-planck.html', badge: 'FOKKER · σ→0',
            fr: 'Fokker–Planck : Condensation des Richesses',
            en: 'Fokker–Planck: Wealth Condensation',
            enclave_title_fr: "Pourquoi l'inflation agit comme une pente invisible qui vide les vallées",
            enclave_title_en: 'Why Monetary Dilution Acts Like an Invisible Tilted Table',
            enclave_fr: "Imaginez une table de billard légèrement penchée : même si les billes rebondissent dans tous les sens au départ, elles finissent toutes entassées dans le même coin bas. L'équation de Fokker–Planck montre que la création monétaire arbitraire penche la table économique en faveur des premiers servis (effet Cantillon). Remettre la table à plat avec une règle fixe et transparente empêche cette aspiration mécanique des richesses vers une poignée d'acteurs.",
            enclave_en: "Picture a slightly tilted billiard table: even if balls bounce randomly at first, gravity inevitably funnels them into one corner. Fokker–Planck physics shows that arbitrary money printing tilts the economic table toward insiders closest to the spigot (the Cantillon effect). Leveling the table with fixed, transparent rules stops that mechanical wealth drain."
        },
        {
            track: 'math', file: 'horloge-cosmo-btc-cadran-mu.html', badge: 'KMS · MU',
            fr: 'Cadran Mu : Temps Thermique Complexe',
            en: 'Mu Dial: Complex Thermal Time',
            enclave_title_fr: "Le temps n'est pas une horloge froide : c'est le pouls même de la chaleur et de la vie",
            enclave_title_en: 'Time Is Not a Cold Stopwatch: It Is the Living Pulse of Heat Exchange',
            enclave_fr: "Nous avons l'habitude de voir le temps comme un chronomètre indifférent suspendu dans le vide. La physique quantique et thermodynamique moderne (condition KMS) révèle tout autre chose : là où rien ne change et où aucune chaleur ne circule, le temps n'existe pas. Le Cadran de Mu réconcilie nos agendas mécaniques pressés avec la température réelle de nos corps (37 °C) et des saisons terrestres.",
            enclave_en: "We grow up treating time as a cold stopwatch ticking in empty space. Modern quantum thermodynamics (the KMS state) reveals something far more intimate: without heat flow and living exchange, time itself does not tick. The Mu Dial reconciles our hurried mechanical schedules with the real thermal rhythm of our 37 °C bodies and Earth's seasons."
        },

        // Track 3: Applied Energy & Living Ecology
        {
            track: 'ecology', file: 'HailMary.html', badge: 'MARS · 0.38g',
            fr: 'Projet Hail Mary : Soucoupe Cristalline, SiC & Aquaponie Terre–Mars',
            en: 'Project Hail Mary: Crystalline Saucer, SiC & Earth–Mars Aquaponics',
            enclave_title_fr: "Ne jamais emporter une « masse morte » vers Mars : l'ordinateur chauffe l'eau, nourrit l'équipage et sert de bouclier",
            enclave_title_en: 'Never Haul "Dead Mass" to Mars: Computers Warm the Water, Feed the Crew, and Shield the Hull',
            enclave_fr: "Dans un vaisseau en route vers Mars pendant huit mois, chaque kilo compte double. Au lieu d'emporter d'un côté des radiateurs inertes, d'un autre des plaques de plomb contre les radiations et dans la soute des serveurs éteints, l'Arche cristalline fusionne tout : des puces en carbure de silicium immergées chauffent l'anneau d'aquaponie en rotation à 0,38 g (qui nourrit et oxygène les astronautes tout en arrêtant les protons solaires), tandis que des lasers cristallins et des mémoires sur quartz 5D synchronisent la chaîne martienne avec la Terre malgré les 22 minutes de décalage de la lumière.",
            enclave_en: "Aboard a spacecraft cruising eight months to Mars, every kilogram must earn its keep twice. Instead of hauling dumb heaters, dead lead shielding, and powered-down servers separately, the Crystalline Ark merges all three: immersed silicon-carbide chips warm a 0.38 g spinning aquaponic ring (feeding and oxygenating the crew while absorbing solar protons), while solid-state crystal lasers and 5D quartz memory synchronize the Martian Spacechain with Earth across the 22-minute speed-of-light delay."
        },
        {
            track: 'ecology', file: 'ornoir_ornum.html', badge: 'L0–L5',
            fr: "De l'Or Noir à l'Or Numérique (2026–2044)",
            en: 'From Black Gold to Digital Gold (2026–2044)',
            enclave_title_fr: "Sortir de l'âge du feu que l'on brûle pour entrer dans l'âge du Soleil que l'on cultive",
            enclave_title_en: 'Moving from Ancient Carbon We Burn to Living Sunlight We Cultivate',
            enclave_fr: "Pendant deux siècles, notre prospérité a reposé sur l'extraction d'un héritage fossile non renouvelable : l'or noir. La transition 2026–2044 ne consiste pas à retourner à la bougie, mais à financer l'essor massif des énergies solaires, hydrauliques et géothermiques grâce à un acheteur électrique flexible de dernier ressort qui monétise chaque mégawatt propre perdu loin des villes, sans jamais dicter sa loi aux citoyens.",
            enclave_en: "For two centuries, industrial prosperity burned through a non-renewable fossil inheritance: black gold. The 2026–2044 transition is not about returning to candlelight, but financing clean solar, hydro, and geothermal microgrids worldwide using a flexible last-resort energy buyer that monetizes stranded clean power far from cities."
        },
        {
            track: 'ecology', file: 'wood-wide-web.html', badge: 'MYCÉLIUM',
            fr: 'The Wood Wide Web : La Blockchain & la Forêt',
            en: 'The Wood Wide Web: Blockchain & Forest',
            enclave_title_fr: "Les forêts ont inventé Internet et le commerce équitable il y a 450 millions d'années",
            enclave_title_en: 'Forests Invented Peer-to-Peer Networks and Fair Trade 450 Million Years Ago',
            enclave_fr: "Sous chacun de nos pas en forêt, des kilomètres de filaments de champignons (le mycélium) relient les racines des arbres pour échanger sucres solaires contre minéraux rares. Pourquoi ce réseau souterrain survit-il depuis 450 millions d'années sans banque centrale ? Parce qu'on ne peut pas « imprimer » du faux sucre chimique : chaque échange exige une vraie photosynthèse. Nos réseaux numériques apprennent enfin cette sagesse forestière.",
            enclave_en: "Beneath every forest trail, miles of fungal threads (mycelium) connect tree roots to trade solar sugars for rare soil minerals. Why has that underground web thrived for 450 million years with no central bank? Because no tree or fungus can counterfeit real biochemical sugar: every trade requires genuine photosynthesis. Digital networks are finally relearning that forest wisdom."
        },
        {
            track: 'ecology', file: 'ancestral-wisdom.html', badge: 'KUT-SÜR',
            fr: 'Sagesses Ancestrales : Kut-Sür, Fihavanana & Pachamama',
            en: 'Ancestral Wisdom: Kut-Sür, Fihavanana & Pachamama',
            enclave_title_fr: "La haute technologie sans fraternité n'est qu'une machine plus rapide à scier notre branche",
            enclave_title_en: 'High Technology Without Kinship Just Saws the Branch We Sit On Faster',
            enclave_fr: "Des hauts plateaux malgaches (Fihavanana — le lien sacré du vivant) aux Andes (Pachamama) et aux steppes (Kut-Sür), les peuples anciens savaient une vérité physique élémentaire : personne ne s'enrichit durablement en appauvrissant le sol et la rivière de ses petits-enfants. Nos équations et nos algorithmes modernes ne viennent pas effacer ces sagesses, mais leur donner un bouclier mathématique à l'échelle planétaire.",
            enclave_en: "From Madagascar's highlands (Fihavanana—sacred kinship) to the Andes (Pachamama) and the steppes (Kut-Sür), ancestral cultures understood a basic physical truth: nobody grows sustainably rich by bankrupting their grandchildren's soil and water. Modern math and cryptography do not replace those traditions—they give them a planetary shield."
        },
        {
            track: 'ecology', file: 'weboflife.html', badge: 'MEGA-POD',
            fr: 'La Toile de la Vie (Web of Life · H3)',
            en: 'Web of Life: Planetary Mega-POD (H3)',
            enclave_title_fr: "Donner une comptabilité vitale aux forêts et aux océans pour rendre l'écocide impossible",
            enclave_title_en: 'Giving Forests and Oceans Vital Accounting So Ecocide Stops Paying',
            enclave_fr: "Aujourd'hui, une forêt rasée vaut plus cher sur un bilan comptable qu'une forêt vivante qui fabrique notre oxygène et notre pluie. La Toile de la Vie corrige cette cécité : elle modélise chaque parcelle de Terre et chaque espèce comme un participant à part entière du grand livre énergétique planétaire. Dès que l'industrie humaine accapare trop d'énergie locale, l'alerte s'allume et la chaleur de nos ordinateurs est redirigée pour soutenir le vivant au lieu de l'étouffer.",
            enclave_en: "In today's ledgers, a clear-cut forest often looks more profitable than a living forest generating our oxygen and rain. Web of Life fixes that blindness: it models every patch of Earth and every species as a first-class participant in the planetary energy ledger, routing waste computer heat back to support local ecosystems instead of suffocating them."
        },
        {
            track: 'ecology', file: 'horizon-zero-2044.html', badge: 'HORIZON 0',
            fr: 'Horizon Zéro 2044 : Éveil de la Noosphère',
            en: 'Horizon Zero 2044: Noosphere Awakening',
            enclave_title_fr: "Les machines portent la charge dans l'ombre, les humains gardent la liberté dans la lumière",
            enclave_title_en: 'Machines Carry the Heavy Load in the Dark; Humans Keep Freedom in the Light',
            enclave_fr: "À quoi ressemble une civilisation haute-technologie en 2044 qui n'est ni un cauchemar de surveillance ni un effondrement écologique ? Les infrastructures lourdes et les robots travaillent sous terre en boucle fermée ; des cristaux de mémoire empêchent les générations futures d'oublier les leçons de l'histoire tout en protégeant le droit à l'oubli et à l'intimité de chacun ; et chaque être humain conserve le droit absolu de vivre libre, y compris hors-réseau.",
            enclave_en: "What does a high-tech 2044 civilization look like when it refuses both surveillance tyranny and ecological collapse? Heavy machines and recycling robots work underground in closed loops; deep-time quartz archives prevent future generations from repeating historical crashes while protecting personal privacy and forgiveness; and every human keeps an unconditional right to live free—even off-grid."
        },

        // Track 4: Cosmic Poetics & Aquaphysics
        {
            track: 'poetry', file: 'age-du-dos-droit.html', badge: '2087 · 100 ANS',
            fr: "L'Âge du Dos Droit : Aquaphysique Poétique Cosmique",
            en: 'The Age of the Straight Back: Cosmic Poetic Aquaphysics',
            enclave_title_fr: "Marcher le dos droit à 37 °C : une technologie qui nous rend du temps pour aimer et créer",
            enclave_title_en: 'Walking Upright at 37 °C: Technology That Gives Back Time to Love and Create',
            enclave_fr: "À quoi bon conquérir le calcul quantique ou l'espace si nous finissons voûtés sur des écrans, fiévreux, anxieux et coupés les uns des autres ? L'Âge du Dos Droit rappelle la finalité toute simple de notre recherche : calmer la fièvre artificielle de l'économie-casino pour revenir à la température juste du vivant (37 °C), là où la science s'efface humblement derrière la santé, l'amitié, l'art et la paix.",
            enclave_en: "What good is mastering quantum physics or spaceflight if we end up hunched over glowing screens—anxious, feverish, and alienated from one another? The Age of the Straight Back states the simple human goal of all this engineering: cooling down casino-economy fever back to life's natural 37 °C harmony, where technology steps back so health, friendship, art, and peace can flourish."
        },
        {
            track: 'poetry', file: 'tisserand-lemurie-cristaux.html', badge: 'MU · SHTUKA',
            fr: 'Le Tisserand de Lémurie : Cristaux 5D, Vortex BKT & Shtuka Thermodynamique',
            en: 'The Weaver of Lemuria: 5D Crystals, BKT Vortices & Thermodynamic Shtuka',
            enclave_title_fr: "Des câbles sous-marins à l'optique cristalline : on ne change pas de monde en claquant des doigts « à la Thanos »",
            enclave_title_en: 'From Subsea Cables to Crystalline Optics: Civilizations Never Upgrade with a "Thanos Snap"',
            enclave_fr: "Aujourd'hui, nous avons bâti une première civilisation mondiale cohérente grâce à des millions de kilomètres de fibre optique et de grands câbles sous-marins. Demain, une civilisation avancée remplacera progressivement ce lourd câblage par une optique cristalline durable (quartz 5D éternel, semi-conducteurs cristallins en symbiose thermique). Mais cela ne se fera jamais en claquant des doigts à la Thanos ! Toute la sagesse du Shtuka consiste à réparer et élever le réseau fil après fil, sans jamais déchirer brutalement l'héritage de ceux qui ont tissé avant nous.",
            enclave_en: "Today, humanity is wired into a first coherent global civilization through millions of kilometers of glass fiber and subsea cables. Tomorrow, an advanced civilization will progressively replace that heavy cabling with enduring crystalline photonics and 5D quartz memory. Yet that leap will never happen with a Thanos finger-snap! The entire wisdom of the Shtuka loom is upgrading our world thread by thread—keeping 99.9% of our shared fabric intact while knotting the future without betraying the past."
        }
    ];

    function injectCorpusAtlas() {
        const article = document.querySelector('article');
        if (!article) return;

        const currentFile = window.location.pathname.split('/').pop() || 'index.html';
        const currentEntry = CORPUS.find(item => item.file === currentFile);

        const style = document.createElement('style');
        style.textContent = `
            .sun-auto-enclave {
                margin: 3.4rem auto 2.6rem;
                padding: 1.95rem 2.1rem;
                background: linear-gradient(145deg, rgba(16, 14, 30, 0.94), rgba(6, 8, 15, 0.98));
                border: 1px solid rgba(192, 132, 252, 0.38);
                border-left: 5px solid #ffcc00;
                border-radius: 14px;
                font-family: 'Inter', 'Helvetica Neue', sans-serif;
                box-shadow: 0 16px 46px rgba(0, 0, 0, 0.68);
            }
            .sun-auto-enclave-kicker {
                display: inline-flex; align-items: center; gap: 7px;
                padding: 3px 11px; border-radius: 999px;
                background: rgba(255, 204, 0, 0.11); border: 1px solid rgba(255, 204, 0, 0.42);
                color: #ffcc00; font-family: 'Fira Code', monospace;
                font-size: 0.71rem; font-weight: 700; text-transform: uppercase;
                letter-spacing: 1.1px; margin-bottom: 0.75rem;
            }
            .sun-auto-enclave h3 {
                color: #ffffff; font-size: 1.22rem; font-weight: 800;
                margin: 0 0 0.75rem; line-height: 1.38;
            }
            .sun-auto-enclave p {
                color: #e2e8f0; font-size: 0.95rem; line-height: 1.75;
                margin: 0; text-align: justify;
            }
            #sun-corpus-atlas {
                margin: 3.5rem auto 2.5rem;
                padding: 1.8rem;
                background: linear-gradient(145deg, rgba(8, 12, 20, 0.94), rgba(4, 6, 10, 0.98));
                border: 1px solid rgba(255, 204, 0, 0.28);
                border-top: 3px solid #ffcc00;
                border-radius: 14px;
                font-family: 'Inter', 'Helvetica Neue', sans-serif;
                box-shadow: 0 16px 45px rgba(0, 0, 0, 0.65);
            }
            .atlas-head {
                display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
                gap: 10px; margin-bottom: 1.2rem; padding-bottom: 0.8rem;
                border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            }
            .atlas-title {
                color: #ffcc00; font-size: 1rem; font-weight: 800;
                text-transform: uppercase; letter-spacing: 1.5px; margin: 0;
            }
            .atlas-pulse-pill {
                font-family: 'Fira Code', monospace; font-size: 0.74rem;
                padding: 4px 11px; border-radius: 999px;
                background: rgba(0, 229, 255, 0.1); border: 1px solid rgba(0, 229, 255, 0.35);
                color: #00e5ff;
            }
            .atlas-tracks {
                display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem;
            }
            .atlas-col {
                background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.07);
                border-radius: 10px; padding: 1rem;
            }
            .atlas-col h4 {
                font-size: 0.78rem; text-transform: uppercase; letter-spacing: 1.2px;
                margin: 0 0 0.75rem; font-family: 'Fira Code', monospace;
            }
            .atlas-link {
                display: flex; align-items: center; gap: 8px;
                padding: 7px 9px; margin-bottom: 6px; border-radius: 7px;
                text-decoration: none; color: #cbd5e1; font-size: 0.84rem;
                background: rgba(0, 0, 0, 0.35); border: 1px solid transparent;
                transition: 0.2s;
            }
            .atlas-link:hover {
                border-color: rgba(255, 204, 0, 0.45); color: #fff; transform: translateX(3px);
            }
            .atlas-link.is-current {
                background: rgba(255, 204, 0, 0.14); border-color: #ffcc00;
                color: #fff; font-weight: 700;
            }
            .atlas-badge {
                font-family: 'Fira Code', monospace; font-size: 0.67rem; font-weight: 700;
                padding: 2px 6px; border-radius: 4px; background: rgba(255, 255, 255, 0.08);
                color: #ffcc00; white-space: nowrap;
            }
        `;
        document.head.appendChild(style);

        const anchorBefore = article.querySelector('.author-section') || article.querySelector('.article-navigation');

        // 1. Inject Plain-Language Enclave at the very end of the article content if not already hardcoded
        if (currentEntry && !document.getElementById('enclave-vulgarisation')) {
            const enclave = document.createElement('aside');
            enclave.id = 'enclave-vulgarisation';
            enclave.className = 'sun-auto-enclave';
            enclave.setAttribute('aria-label', 'Enclave de vulgarisation');
            enclave.innerHTML = `
                <div class="sun-auto-enclave-kicker">
                    🕯️ <span lang="fr">Enclave de Vulgarisation · L'Essentiel en Clair (${currentEntry.badge})</span>
                    <span lang="en">Plain-Language Enclave · The Core Takeaway (${currentEntry.badge})</span>
                </div>
                <h3>
                    <span lang="fr">${currentEntry.enclave_title_fr}</span>
                    <span lang="en">${currentEntry.enclave_title_en}</span>
                </h3>
                <p lang="fr">${currentEntry.enclave_fr}</p>
                <p lang="en">${currentEntry.enclave_en}</p>
            `;
            if (anchorBefore) {
                anchorBefore.parentNode.insertBefore(enclave, anchorBefore);
            } else {
                article.appendChild(enclave);
            }
        }

        // 2. Inject Unified Corpus Atlas
        if (!document.getElementById('sun-corpus-atlas')) {
            const renderCol = (trackKey, titleFr, titleEn, accentColor) => {
                const links = CORPUS.filter(item => item.track === trackKey).map(item => {
                    const active = item.file === currentFile ? ' is-current' : '';
                    return `<a href="${item.file}" class="atlas-link${active}">
                        <span class="atlas-badge" style="color:${accentColor}">${item.badge}</span>
                        <span lang="fr">${item.fr}</span>
                        <span lang="en">${item.en}</span>
                    </a>`;
                }).join('');
                return `<div class="atlas-col">
                    <h4 style="color:${accentColor};"><span lang="fr">${titleFr}</span><span lang="en">${titleEn}</span></h4>
                    ${links}
                </div>`;
            };

            const wrapper = document.createElement('section');
            wrapper.id = 'sun-corpus-atlas';
            wrapper.innerHTML = `
                <div class="atlas-head">
                    <h3 class="atlas-title">
                        <span lang="fr">🧭 Atlas de Recherche — L'Étalon Solaire & Lemuria Technologies</span>
                        <span lang="en">🧭 Research Atlas — The Sun Standard & Lemuria Technologies</span>
                    </h3>
                    <div class="atlas-pulse-pill" id="atlas-live-clock">
                        ⏱️ <span lang="fr">Méditation 144 blocs/j · Synchro...</span><span lang="en">144 blocks/day · Syncing...</span>
                    </div>
                </div>
                <div class="atlas-tracks">
                    ${renderCol('tetralogy', 'I. La Tétralogie Fondatrice', 'I. The Core Tetralogy', '#ffcc00')}
                    ${renderCol('math', 'II. Temps Complexe & Spectre', 'II. Complex Time & Spectrum', '#00e5ff')}
                    ${renderCol('ecology', 'III. Énergie, Forêt & Mega-POD', 'III. Energy, Forest & Mega-POD', '#44ee77')}
                    ${renderCol('poetry', 'IV. Love, Poétique & Aquaphysique', 'IV. Love, Poetics & Aquaphysics', '#c084fc')}
                </div>
            `;

            const navBlock = article.querySelector('.article-navigation');
            if (navBlock) {
                navBlock.parentNode.insertBefore(wrapper, navBlock);
            } else {
                article.appendChild(wrapper);
            }

            // Live Mempool Heartbeat sync
            fetch('https://mempool.space/api/v1/blocks')
                .then(r => r.ok ? r.json() : null)
                .then(blocks => {
                    const pill = document.getElementById('atlas-live-clock');
                    if (!pill || !Array.isArray(blocks) || blocks.length < 10) return;
                    const h = blocks[0].height;
                    const dt = (blocks[0].timestamp - blocks[blocks.length - 1].timestamp) / (blocks.length - 1);
                    const pace = (86400 / Math.max(60, dt)).toFixed(1);
                    pill.innerHTML = `⛓️ #${h.toLocaleString()} · <span lang="fr">${pace} blocs/j (Cible 144)</span><span lang="en">${pace} blocks/d (Target 144)</span>`;
                })
                .catch(() => {});
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', injectCorpusAtlas);
    } else {
        injectCorpusAtlas();
    }
})();
