/* /assets/js/corpus-atlas.js — Unified Navigation Atlas, 3D WebGL Hierarchical Star System, Bilingual Podcast Player, Plain-Language Enclaves & Live Timechain Telemetry */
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
            track: 'engineering',
            file: 'HailMary.html',
            badge: 'MARS · L0–L7',
            fr: "Projet Hail Mary : L'Étalon Solaire de la Terre à Mars (L0–L7)",
            en: 'Project Hail Mary: The Sun Standard from Earth to Mars (L0–L7)',
            enclave_title_fr: "Pourquoi une Soucoupe Cristalline vers Mars n'emporte aucune « Masse Morte » : L'Ordinateur Chauffe l'Eau, Nourrit l'Équipage et Arrête les Radiations",
            enclave_title_en: 'Why a Crystalline Saucer to Mars Carries Zero "Dead Mass": Computers Warm the Water, Feed the Crew, and Block Cosmic Rays',
            enclave_fr: "Sur un transit de huit mois vers Mars, additionner radiateurs inertes, blindages de plomb, vivres lyophilisés et serveurs éteints explose le devis de Tsiolkovski. La Soucoupe Cristalline (L5) et au Thorium MSR (L6) fusionne ces masses en un seul métabolisme à 0,38 g : les puces 4H-SiC chauffent un tore d'eau aquaponique (Spiruline, Wolffia, Tilapia) qui nourrit l'équipage et arrête les protons solaires sans rayons X secondaires, le laser Nd:YAG/DTN L4-L5 ancre la Spacechain martienne (144 blocs/sol), et la comptabilité en Émergie Solaire d'Odum associée aux communs d'Ostrom/Fihavanana s'applique dès aujourd'hui aux micro-réseaux régénératifs de Madagascar.",
            enclave_en: "Across an eight-month Mars cruise, stacking separate heaters, lead shields, freeze-dried rations, and powered-off servers compounds Tsiolkovsky propellant mass. The Crystalline (L5) and Thorium MSR (L6) Saucer merges all four into one 0.38g living loop: rad-hard 4H-SiC chips warm an outer aquaponic water torus (Spirulina, Wolffia, Tilapia) that feeds the crew and blocks solar protons without Bremsstrahlung X-rays, Nd:YAG/L4-L5 DTN relays anchor the 144-block/sol Martian Spacechain, and Odum Solar Emergy paired with Ostrom/Fihavanana commons governance directly powers rural microgrids in Madagascar today."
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
            enclave_fr: "Aujourd'hui, nous avons bâti une première civilisation mondiale cohérente grâce à des millions de kilomètres de fibre optique et de grands câbles sous-marins. Demain, une civilisation avancée remplacera progressivement ce lourd câblage par une optique cristalline durable (quartz 5D éternel, semi-conducteurs cristallins en symbiose thermique). Mais cela ne se fera jamais en claquant des doigts à la Thanos ! Toute la sagesse du Shtuka consiste à réparer et élever le réseau fil après fil, sans jamais déchirer brutalement l'héage de ceux qui ont tissé avant nous.",
            enclave_en: "Today, humanity is wired into a first coherent global civilization through millions of kilometers of glass fiber and subsea cables. Tomorrow, an advanced civilization will progressively replace that heavy cabling with enduring crystalline photonics and 5D quartz memory. Yet that leap will never happen with a Thanos finger-snap! The entire wisdom of the Shtuka loom is upgrading our world thread by thread—keeping 99.9% of our shared fabric intact while knotting the future without betraying the past."
        },
        {
            track: 'poetry', file: 'jumeau-numerique-celeste.html', badge: 'Céleste · S²',
            fr: 'La Naissance du Jumeau Numérique Céleste',
            en: 'The Birth of the Celestial Digital Twin',
            enclave_title_fr: "Votre « Double Numérique » n'est pas un clone qui vous remplace : c'est votre phare sur la carte commune",
            enclave_title_en: 'Your "Digital Twin" Is Not a Clone Replacing You: It Is Your Lighthouse on the Shared Map',
            enclave_fr: "Chaque humain garde sa vie privée à l'intérieur de sa maison (sa couverture de Markov), tandis que son double pair-à-pair n'expose sur la sphère céleste commune S² que ses engagements vérifiés, ses canaux de réciprocité Lightning et son heure partagée.",
            enclave_en: "Each human keeps private life inside their home (Markov blanket), while their peer-to-peer twin exposes only verifiable commitments, bilateral Lightning reciprocity channels, and shared clock time on the celestial sphere S²."
        },
        // Track 5: Biophysical Analysis & Prognosis (Brown / Umber Theme)
        {
            track: 'analysis', file: 'hare-and-tortoise.html', badge: 'ANALYSE · IA',
            fr: "Le Lièvre et la Tortue : Pronostic sur la Fin de la Course à l'IA",
            en: 'The Hare and the Tortoise: Prognosis on the End of the AI Race',
            enclave_title_fr: "Pourquoi une course de sprint avec des superpuces jetables tous les 3 ans s'essouffle bien avant la ligne d'arrivée",
            enclave_title_en: 'Why a Megawatt Sprint Built on Disposable 3-Year Superchips Hits a Physical Wall Well Before the Finish Line',
            enclave_fr: "Les superpuces actuelles (CoWoS/HBM4) concentrent chaleur et métaux rares dans un assemblage irréversible, tandis que les transformateurs haute tension exigent des années de délai. À l'horizon 2029–2033, le Lièvre linéaire s'épuise sur le tapis roulant du remplacement ; seule la Tortue — bouclage Ouroboros, exergie 90 °C et IA frugale vérifiée — tient la distance.",
            enclave_en: "Modern CoWoS/HBM4 superchips fuse scarce elements inside irreversible packages while high-voltage transformers face multi-year queues. By 2029–2033, the linear Hare stalls on its own replacement treadmill; only the Tortoise—Ouroboros circularity, 90 °C exergy, and verified frugal AI—endures."
        },
        {
            track: 'analysis',
            file: 'vulnerability-scarcity.html',
            badge: 'CVE · BIP360',
            fr: "Être Rare ou ne pas l'Être : Thermodynamique des Failles, BIP-360 & Rareté Prouvée",
            en: 'To Be Scarce or Not to Be Scarce: Vulnerability Thermodynamics, BIP-360 & Proven Scarcity',
            enclave_title_fr: "Pourquoi colmater un mur poreux tous les mois ne tarit pas les fuites — et comment changer l'architecture de la maison",
            enclave_title_en: 'Why Patching a Porous Wall Every Month Rarely Stops the Leaks—and How to Redesign the Foundation',
            enclave_fr: "Pendant des années, on a espéré qu'en corrigeant des dizaines de failles informatiques chaque deuxième mardi du mois, il finirait par ne plus en rester. En pratique, empiler à grande vitesse du code non vérifié (surtout généré automatiquement) ouvre de nouvelles portes dérobées plus vite qu'on ne les ferme : c'est un échiquier où le défenseur recule sans cesse. La rareté des failles critiques ne se décrète pas par des rustines ; elle se construit sur les briques vitales grâce à trois verrous complémentaires : la preuve mathématique du code (Lean 4), des cadenas résistants aux futurs ordinateurs quantiques (comme Bitcoin BIP-360 bc1z) et un sceau de provenance infalsifiable (Qui · Quoi · Quand) contre les contrefaçons synthétiques.",
            enclave_en: "For years, many hoped that patching dozens of software flaws every second Tuesday of the month would eventually drain the bug supply. In practice, shipping millions of lines of unverified code—now accelerated by AI—opens hidden side doors faster than reactive patches close them, trapping defenders on the back foot. Vulnerability scarcity on critical systems is achieved not by endless band-aids, but through an architectural castling move built on three locks: mechanically checked mathematical proofs (Lean 4), quantum-resilient key commitments (such as Bitcoin BIP-360 bc1z), and verifiable cryptographic provenance (Who · What · When) against synthetic spoofing."
        }
    ];

    const TRACK_STARS = [
        {
            key: 'tetralogy',
            roman: 'I',
            fr: 'I. La Tétralogie Fondatrice',
            en: 'I. The Core Tetralogy',
            shortFr: 'I. Tétralogie',
            shortEn: 'I. Tetralogy',
            hex: '#ffb703',
            rgb: [1.0, 0.72, 0.08],
            orbitR: 7.4,
            baseAngle: 0.0,
            tiltX: 0.11,
            tiltZ: -0.05
        },
        {
            key: 'math',
            roman: 'II',
            fr: 'II. Temps Complexe & Spectre',
            en: 'II. Complex Time & Spectrum',
            shortFr: 'II. Spectre',
            shortEn: 'II. Spectrum',
            hex: '#00e5ff',
            rgb: [0.0, 0.90, 1.0],
            orbitR: 7.8,
            baseAngle: Math.PI * 0.4,
            tiltX: -0.12,
            tiltZ: 0.08
        },
        {
            key: 'ecology',
            roman: 'III',
            fr: 'III. Énergie, Forêt & Mega-POD',
            en: 'III. Energy, Forest & Mega-POD',
            shortFr: 'III. Écologie',
            shortEn: 'III. Ecology',
            hex: '#44ee77',
            rgb: [0.27, 0.93, 0.47],
            orbitR: 8.3,
            baseAngle: Math.PI * 0.8,
            tiltX: 0.09,
            tiltZ: 0.10
        },
        {
            key: 'poetry',
            roman: 'IV',
            fr: 'IV. Love, Poétique & Aquaphysique',
            en: 'IV. Love, Poetics & Aquaphysics',
            shortFr: 'IV. Poétique',
            shortEn: 'IV. Poetics',
            hex: '#ff2e93',
            rgb: [0.96, 0.25, 0.72],
            orbitR: 7.6,
            baseAngle: Math.PI * 1.2,
            tiltX: -0.10,
            tiltZ: -0.09
        },
        {
            key: 'analysis',
            roman: 'V',
            fr: 'V. Analyse & Diagnostic Biophysique',
            en: 'V. Biophysical Analysis & Prognosis',
            shortFr: 'V. Analyse',
            shortEn: 'V. Analysis',
            hex: '#b87a4b',
            rgb: [0.72, 0.48, 0.29],
            orbitR: 8.6,
            baseAngle: Math.PI * 1.6,
            tiltX: 0.13,
            tiltZ: -0.07
        }
    ];

    const PODCAST_CONFIG = {
        fr: {
            flag: '🇫🇷',
            code: 'FR',
            edition: 'ÉDITION FRANÇAISE · 432 Hz',
            playAria: 'Lire le podcast en français',
            pauseAria: 'Mettre le podcast en pause',
            svgArtwork: `
                <svg viewBox="0 0 48 48" width="32" height="32" fill="none" aria-hidden="true">
                    <circle cx="24" cy="24" r="9" stroke="#ffcc00" stroke-width="2.2" fill="rgba(255,204,0,0.18)"/>
                    <path d="M24 6v5M24 37v5M6 24h5M37 24h5M11.3 11.3l3.5 3.5M33.2 33.2l3.5 3.5M36.7 11.3l-3.5 3.5M14.8 33.2l-3.5 3.5" stroke="#ffcc00" stroke-width="2" stroke-linecap="round"/>
                    <path d="M11 26v-2a13 13 0 0 1 26 0v2" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
                    <rect x="8" y="24" width="5" height="9" rx="2.5" fill="#ff2e93"/>
                    <rect x="35" y="24" width="5" height="9" rx="2.5" fill="#ff2e93"/>
                </svg>`,
            variants: {
                public: {
                    src: '../assets/audio/thesunstandard-public-fr.mp3',
                    filename: 'thesunstandard-public-fr.mp3',
                    kicker: 'Podcast Grand Public · Vulgarisation',
                    title: "L'Étalon Solaire : Édition Grand Public sur <code>thesunstandard.net</code>",
                    desc: 'Sans équations : métaphores vivantes, énergie, sobriété, Fihavanana & avenir régénératif.',
                    dlLabel: 'Télécharger .MP3 (FR Public)'
                },
                long: {
                    src: '../assets/audio/thesunstandard-synthese-fr.mp3',
                    filename: 'thesunstandard-synthese-fr.mp3',
                    kicker: 'Format Podcast Audio · Version Longue',
                    title: "L'Étalon Solaire : Synthèse longue sur <code>thesunstandard.net</code>",
                    desc: 'Temps Thermique KMS · Éconophysique Solaire · Capital Life · Standard Wu Wei · Fihavanana & Bloc #1 000 000.',
                    dlLabel: 'Télécharger .MP3 (FR Long)'
                }
            }
        },
        en: {
            flag: '🇬🇧',
            code: 'EN',
            edition: 'ENGLISH EDITION · 432 Hz',
            playAria: 'Play English podcast',
            pauseAria: 'Pause English podcast',
            svgArtwork: `
                <svg viewBox="0 0 48 48" width="32" height="32" fill="none" aria-hidden="true">
                    <circle cx="24" cy="24" r="10" stroke="#00e5ff" stroke-width="2" fill="rgba(0,229,255,0.14)"/>
                    <ellipse cx="24" cy="24" rx="5" ry="10" stroke="#ffcc00" stroke-width="1.6"/>
                    <path d="M14.5 24h19M16 19h16M16 29h16" stroke="#00e5ff" stroke-width="1.4" stroke-linecap="round"/>
                    <path d="M10 26v-2a14 14 0 0 1 28 0v2" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
                    <rect x="7" y="24" width="5" height="9" rx="2.5" fill="#ffcc00"/>
                    <rect x="36" y="24" width="5" height="9" rx="2.5" fill="#ffcc00"/>
                </svg>`,
            variants: {
                public: {
                    src: '../assets/audio/thesunstandard-public-en.mp3',
                    filename: 'thesunstandard-public-en.mp3',
                    kicker: 'General Public Podcast · Plain Language',
                    title: 'The Sun Standard: Public Edition on <code>thesunstandard.net</code>',
                    desc: 'Zero equations: everyday analogies, energy, circularity, Fihavanana & regenerative future.',
                    dlLabel: 'Download .MP3 (EN Public)'
                },
                long: {
                    src: '../assets/audio/thesunstandard-synthesis-en.mp3',
                    filename: 'thesunstandard-synthesis-en.mp3',
                    kicker: 'Audio Podcast Format · Long Version',
                    title: 'The Sun Standard: Long Synthesis on <code>thesunstandard.net</code>',
                    desc: 'KMS Thermal Time · Solar Econophysics · Capital Life · Wu Wei Standard · Fihavanana & Block #1,000,000.',
                    dlLabel: 'Download .MP3 (EN Long)'
                }
            }
        }
    };

    // Shared hover bridge between the 4-column list and the 3D WebGL Planetary System
    let externalHoveredFile = null;

    function detectActiveLang() {
        if (document.body) {
            if (document.body.classList.contains('lang-en')) return 'en';
            if (document.body.classList.contains('lang-fr')) return 'fr';
            const bLang = (document.body.getAttribute('data-lang') || document.body.getAttribute('lang') || '').toLowerCase();
            if (bLang.startsWith('en')) return 'en';
            if (bLang.startsWith('fr')) return 'fr';
        }
        const hLang = (document.documentElement.getAttribute('lang') || '').toLowerCase();
        if (document.documentElement.classList.contains('lang-en')) return 'en';
        if (document.documentElement.classList.contains('lang-fr')) return 'fr';
        try {
            const saved = localStorage.getItem('sun-std-lang');
            if (saved === 'en' || saved === 'fr') return saved;
        } catch (e) {}
        return hLang.startsWith('en') ? 'en' : 'fr';
    }

    function formatAudioTime(sec) {
        if (!Number.isFinite(sec) || sec < 0) return '--:--';
        const total = Math.floor(sec);
        const hrs = Math.floor(total / 3600);
        const mins = Math.floor((total % 3600) / 60);
        const secs = total % 60;
        const mm = String(mins).padStart(2, '0');
        const ss = String(secs).padStart(2, '0');
        return hrs > 0 ? `${hrs}:${mm}:${ss}` : `${mm}:${ss}`;
    }

    function injectCorpusAtlas() {
        const topSlot = document.getElementById('corpus-atlas-top');
        const article = document.querySelector('article');
        const host = topSlot || article || document.querySelector('main');
        if (!host) return;
        
        const currentFile = window.location.pathname.split('/').pop() || 'index.html';
        const currentEntry = CORPUS.find(item => item.file === currentFile);
        const homeHref = document.querySelector('nav a.logo')?.getAttribute('href') || '../index.html';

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
                gap: 10px; margin-bottom: 1.25rem; padding-bottom: 0.85rem;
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

            /* === LECTEUR PODCAST EN LIGNE BILINGUE === */
            .atlas-podcast-card {
                --pod-accent: #ff2e93;
                --pod-accent-2: #ffcc00;
                --pod-glow: rgba(255, 46, 147, 0.24);
                position: relative;
                margin: 0 0 1.45rem;
                padding: 1.25rem 1.35rem;
                border-radius: 14px;
                background:
                    radial-gradient(circle at 0% 0%, var(--pod-glow) 0%, transparent 52%),
                    linear-gradient(135deg, rgba(20, 14, 32, 0.96) 0%, rgba(9, 12, 22, 0.98) 100%);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-left: 4px solid var(--pod-accent);
                box-shadow: 0 14px 36px rgba(0, 0, 0, 0.58), inset 0 1px 0 rgba(255, 255, 255, 0.06);
                transition: border-color 0.3s ease, box-shadow 0.3s ease;
            }
            .atlas-podcast-card.is-en {
                --pod-accent: #00e5ff;
                --pod-accent-2: #ffcc00;
                --pod-glow: rgba(0, 229, 255, 0.22);
            }
            .pod-top-row {
                display: flex; align-items: center; justify-content: space-between;
                gap: 1.1rem; flex-wrap: wrap; margin-bottom: 1rem;
            }
            .pod-brand-group {
                display: flex; align-items: center; gap: 1rem; flex: 1 1 420px; min-width: 0;
            }
            .pod-disc-orb {
                position: relative;
                width: 66px; height: 66px; flex-shrink: 0;
                border-radius: 16px;
                display: flex; align-items: center; justify-content: center;
                background: radial-gradient(circle at 30% 25%, rgba(255, 46, 147, 0.38), rgba(15, 8, 28, 0.95) 72%);
                border: 1.5px solid rgba(255, 204, 0, 0.45);
                box-shadow: 0 8px 22px rgba(0, 0, 0, 0.55), 0 0 18px var(--pod-glow);
                cursor: pointer;
                transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
            }
            .atlas-podcast-card.is-en .pod-disc-orb {
                background: radial-gradient(circle at 30% 25%, rgba(0, 229, 255, 0.36), rgba(8, 18, 32, 0.95) 72%);
            }
            .pod-disc-orb:hover {
                transform: scale(1.04) rotate(-2deg);
                border-color: var(--pod-accent-2);
            }
            .atlas-podcast-card.is-playing .pod-disc-orb {
                box-shadow: 0 0 26px var(--pod-glow), 0 0 12px rgba(255, 204, 0, 0.35);
                border-color: #ffcc00;
            }
            .pod-flag-chip {
                position: absolute; bottom: -6px; right: -6px;
                display: inline-flex; align-items: center; gap: 3px;
                padding: 2px 7px; border-radius: 999px;
                background: #0b0f1a; border: 1px solid var(--pod-accent);
                color: #ffffff; font-family: 'Fira Code', monospace;
                font-size: 0.64rem; font-weight: 800; line-height: 1.2;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.6);
            }
            .pod-eq-bars {
                position: absolute; top: 6px; right: 6px;
                display: flex; align-items: flex-end; gap: 2px; height: 11px;
                opacity: 0; transition: opacity 0.2s ease;
            }
            .atlas-podcast-card.is-playing .pod-eq-bars { opacity: 1; }
            .pod-eq-bars i {
                display: block; width: 2.5px; border-radius: 2px;
                background: #ffcc00; height: 3px;
                animation: podEqBounce 0.8s ease-in-out infinite alternate;
            }
            .pod-eq-bars i:nth-child(2) { animation-delay: 0.18s; background: var(--pod-accent); }
            .pod-eq-bars i:nth-child(3) { animation-delay: 0.34s; }
            @keyframes podEqBounce {
                0% { height: 3px; }
                100% { height: 11px; }
            }
            .pod-meta { min-width: 0; flex: 1; }
            .pod-kicker-row {
                display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 0.28rem;
            }
            .pod-kicker-text {
                font-family: 'Fira Code', monospace; font-size: 0.7rem; font-weight: 700;
                letter-spacing: 1.1px; text-transform: uppercase; color: #ffcc00;
            }
            .pod-lang-pill {
                font-family: 'Fira Code', monospace; font-size: 0.64rem; font-weight: 700;
                padding: 2px 8px; border-radius: 999px;
                background: rgba(255, 255, 255, 0.07);
                border: 1px solid rgba(255, 255, 255, 0.18);
                color: #f8fafc; cursor: pointer; transition: 0.2s;
            }
            .pod-lang-pill:hover {
                border-color: var(--pod-accent); color: #ffcc00;
            }
            .pod-version-switch {
                display: inline-flex; align-items: center; gap: 3px;
                padding: 2px; border-radius: 999px;
                background: rgba(4, 6, 12, 0.78);
                border: 1px solid rgba(255, 255, 255, 0.14);
            }
            .pod-ver-btn {
                border: none; background: transparent; color: #94a3b8;
                font-family: 'Fira Code', monospace; font-size: 0.64rem; font-weight: 700;
                padding: 3px 9px; border-radius: 999px; cursor: pointer;
                transition: all 0.2s ease; white-space: nowrap;
            }
            .pod-ver-btn:hover { color: #ffffff; }
            .pod-ver-btn.is-active {
                background: linear-gradient(135deg, var(--pod-accent-2), var(--pod-accent));
                color: #06080f;
                box-shadow: 0 0 12px var(--pod-glow);
            }
            .pod-title {
                margin: 0; font-size: 1.02rem; font-weight: 800; color: #ffffff;
                line-height: 1.35;
            }
            .pod-title code {
                font-family: 'Fira Code', monospace; font-size: 0.88em;
                color: var(--pod-accent-2); background: rgba(255, 204, 0, 0.09);
                padding: 1px 6px; border-radius: 5px;
            }
            .pod-desc {
                margin: 0.26rem 0 0; font-size: 0.8rem; color: #cbd5e1;
                line-height: 1.48; text-align: left !important;
            }
            .pod-dl-btn {
                display: inline-flex; align-items: center; gap: 8px;
                padding: 9px 16px; border-radius: 999px;
                background: linear-gradient(135deg, var(--pod-accent), rgba(255, 204, 0, 0.88));
                color: #07090f; font-family: 'Fira Code', monospace;
                font-size: 0.74rem; font-weight: 800; text-decoration: none;
                box-shadow: 0 6px 20px var(--pod-glow);
                transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
                white-space: nowrap; flex-shrink: 0;
            }
            .pod-dl-btn:hover {
                transform: translateY(-2px);
                filter: brightness(1.08);
                box-shadow: 0 10px 26px var(--pod-glow);
            }
            .pod-player-bar {
                display: flex; align-items: center; gap: 12px;
                padding: 0.7rem 0.9rem; border-radius: 11px;
                background: rgba(4, 6, 12, 0.72);
                border: 1px solid rgba(255, 255, 255, 0.08);
            }
            .pod-transport {
                display: flex; align-items: center; gap: 7px; flex-shrink: 0;
            }
            .pod-icon-btn {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.12);
                color: #e2e8f0; border-radius: 8px;
                height: 32px; padding: 0 8px;
                font-family: 'Fira Code', monospace; font-size: 0.68rem; font-weight: 700;
                display: inline-flex; align-items: center; justify-content: center; gap: 3px;
                cursor: pointer; transition: 0.18s ease;
            }
            .pod-icon-btn:hover {
                background: rgba(255, 255, 255, 0.12);
                border-color: var(--pod-accent); color: #ffffff;
            }
            .pod-play-btn {
                width: 42px; height: 42px; border-radius: 50%; border: none;
                background: linear-gradient(135deg, var(--pod-accent), var(--pod-accent-2));
                color: #06080e; display: inline-flex; align-items: center; justify-content: center;
                cursor: pointer; flex-shrink: 0;
                box-shadow: 0 0 18px var(--pod-glow);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }
            .pod-play-btn:hover {
                transform: scale(1.07);
                box-shadow: 0 0 26px var(--pod-glow);
            }
            .pod-time {
                font-family: 'Fira Code', monospace; font-size: 0.72rem;
                color: #94a3b8; min-width: 42px; text-align: center; flex-shrink: 0;
                user-select: none;
            }
            .pod-time.current { color: #ffffff; font-weight: 700; }
            .pod-scrubber-stage {
                position: relative; flex: 1; height: 32px;
                display: flex; align-items: center; min-width: 110px;
            }
            .pod-waveform {
                display: flex; align-items: center; justify-content: space-between;
                gap: 2px; width: 100%; height: 26px; pointer-events: none;
            }
            .pod-wf-bar {
                flex: 1; border-radius: 999px;
                background: rgba(255, 255, 255, 0.16);
                transition: background-color 0.15s ease, transform 0.2s ease;
            }
            .pod-wf-bar.is-played {
                background: linear-gradient(180deg, var(--pod-accent-2), var(--pod-accent));
                box-shadow: 0 0 6px var(--pod-glow);
            }
            .pod-seek-slider {
                position: absolute; inset: 0; width: 100%; height: 100%;
                opacity: 0; cursor: pointer; margin: 0; z-index: 3;
            }
            .pod-extras {
                display: flex; align-items: center; gap: 6px; flex-shrink: 0;
            }

            /* === SYSTÈME PLANÉTAIRE 3D WEBGL (GRANDE ÉTOILE JAUNE + 4 ÉTOILES-PISTES + 15 PLANÈTES) === */
            .atlas-galaxy-shell {
                position: relative;
                margin: 0 0 1.45rem;
                border-radius: 14px;
                overflow: hidden;
                border: 1px solid rgba(255, 204, 0, 0.32);
                background: #03050a;
                box-shadow: 0 18px 46px rgba(0, 0, 0, 0.78), inset 0 0 40px rgba(255, 204, 0, 0.06);
            }
            .atlas-galaxy-toolbar {
                display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
                gap: 8px; padding: 0.7rem 1rem;
                background: rgba(7, 10, 18, 0.94);
                border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            }
            .galaxy-focus-pills {
                display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
            }
            .galaxy-pill-btn {
                background: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.14);
                color: #cbd5e1;
                border-radius: 999px;
                padding: 4px 11px;
                font-family: 'Fira Code', monospace;
                font-size: 0.69rem; font-weight: 700;
                cursor: pointer; transition: 0.2s ease;
                display: inline-flex; align-items: center; gap: 5px;
            }
            .galaxy-pill-btn:hover {
                color: #ffffff;
                border-color: var(--pill-color, #ffcc00);
                background: rgba(255, 255, 255, 0.09);
            }
            .galaxy-pill-btn.is-active {
                color: #06080f;
                background: var(--pill-color, #ffcc00);
                border-color: var(--pill-color, #ffcc00);
                box-shadow: 0 0 14px rgba(255, 204, 0, 0.35);
            }
            .galaxy-cam-tools {
                display: flex; align-items: center; gap: 5px;
            }
            .galaxy-tool-btn {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.13);
                color: #e2e8f0; border-radius: 7px;
                height: 28px; min-width: 28px; padding: 0 7px;
                font-family: 'Fira Code', monospace; font-size: 0.72rem; font-weight: 700;
                cursor: pointer; transition: 0.18s;
            }
            .galaxy-tool-btn:hover {
                border-color: #ffcc00; color: #ffcc00;
            }
            .atlas-galaxy-viewport {
                position: relative;
                width: 100%;
                height: 460px;
                overflow: hidden;
                user-select: none;
                background: radial-gradient(circle at 50% 50%, #0b0f1e 0%, #030408 75%);
            }
            #atlas-galaxy-canvas {
                display: block;
                width: 100%;
                height: 100%;
                cursor: grab;
                touch-action: none;
            }
            #atlas-galaxy-canvas.is-dragging { cursor: grabbing; }
            #atlas-galaxy-canvas.is-pointer { cursor: pointer; }

            /* Calque d'étiquettes 3D projetées (GPU transform3d) */
            .atlas-galaxy-labels {
                position: absolute; inset: 0;
                pointer-events: none;
                overflow: hidden;
            }
            .gal-pin {
                position: absolute; top: 0; left: 0;
                transform: translate3d(-9999px, -9999px, 0);
                font-family: 'Fira Code', monospace;
                white-space: nowrap;
                pointer-events: auto;
                cursor: pointer;
                will-change: transform, opacity;
                transition: opacity 0.18s ease;
            }
            .gal-pin-inner {
                display: inline-flex; align-items: center; gap: 4px;
                transform: translate(-50%, -100%);
                padding: 2px 7px; border-radius: 999px;
                font-size: 0.62rem; font-weight: 700;
                background: rgba(5, 8, 16, 0.82);
                border: 1px solid rgba(255, 255, 255, 0.18);
                color: #e2e8f0;
                backdrop-filter: blur(4px);
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.65);
                transition: transform 0.16s ease, border-color 0.16s ease, background 0.16s ease;
            }
            .gal-pin.is-sun .gal-pin-inner {
                border-color: #ffcc00; color: #ffcc00;
                background: rgba(20, 14, 4, 0.88);
                font-size: 0.68rem; font-weight: 800;
                box-shadow: 0 0 16px rgba(255, 204, 0, 0.32);
            }
            .gal-pin.is-star .gal-pin-inner {
                font-size: 0.65rem; font-weight: 800;
                background: rgba(8, 12, 22, 0.88);
            }
            .gal-pin.is-current .gal-pin-inner {
                border-color: #ffcc00 !important;
                background: rgba(255, 204, 0, 0.22);
                color: #ffffff;
                box-shadow: 0 0 14px rgba(255, 204, 0, 0.45);
            }
            .gal-pin:hover .gal-pin-inner,
            .gal-pin.is-hovered .gal-pin-inner {
                transform: translate(-50%, -108%) scale(1.08);
                border-color: #ffffff !important;
                color: #ffffff;
                background: rgba(22, 28, 48, 0.96);
                z-index: 10;
            }
            .atlas-galaxy-ShellLabelsOff .gal-pin.is-planet:not(.is-current):not(.is-hovered) {
                opacity: 0 !important;
                pointer-events: none;
            }

            /* Barre d'inspection HUD en bas du système planétaire */
            .atlas-galaxy-hud {
                display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
                gap: 10px; padding: 0.68rem 1.05rem;
                background: rgba(7, 10, 18, 0.96);
                border-top: 1px solid rgba(255, 255, 255, 0.08);
                font-size: 0.8rem;
            }
            .galaxy-hud-info {
                display: flex; align-items: center; gap: 9px; min-width: 0; flex: 1;
            }
            .galaxy-hud-dot {
                width: 10px; height: 10px; border-radius: 50%;
                background: #ffcc00; box-shadow: 0 0 10px #ffcc00; flex-shrink: 0;
            }
            .galaxy-hud-text {
                color: #e2e8f0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
            }
            .galaxy-hud-text strong {
                color: #ffffff; font-weight: 700;
            }
            .galaxy-hud-hint {
                font-family: 'Fira Code', monospace; font-size: 0.68rem; color: #94a3b8;
            }
            .galaxy-hud-cta {
                font-family: 'Fira Code', monospace; font-size: 0.71rem; font-weight: 700;
                color: #ffcc00; text-decoration: none;
                padding: 4px 11px; border-radius: 999px;
                background: rgba(255, 204, 0, 0.12);
                border: 1px solid rgba(255, 204, 0, 0.4);
                transition: 0.2s; white-space: nowrap;
            }
            .galaxy-hud-cta:hover {
                background: #ffcc00; color: #05070d;
            }

            /* === GRILLE DES PISTES DE L'ATLAS === */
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
            .atlas-link:hover,
            .atlas-link.is-3d-hovered {
                border-color: rgba(255, 204, 0, 0.55); color: #fff; transform: translateX(3px);
                background: rgba(255, 204, 0, 0.08);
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

            @media (max-width: 760px) {
                .pod-top-row { flex-direction: column; align-items: stretch; }
                .pod-dl-btn { justify-content: center; width: 100%; }
                .pod-player-bar { flex-wrap: wrap; justify-content: space-between; }
                .pod-scrubber-stage { order: -1; flex: 1 1 100%; margin-bottom: 4px; }
                .atlas-galaxy-viewport { height: 370px; }
                .galaxy-hud-hint { display: none; }
            }
        `;
        document.head.appendChild(style);

        const anchorBefore = article
            ? (article.querySelector('.author-section') || article.querySelector('.article-navigation'))
            : null;

        // 1. Inject Plain-Language Enclave at the very end of the article content if not already hardcoded
        if (article && currentEntry && !document.getElementById('enclave-vulgarisation')) {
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

        // 2. Inject Unified Corpus Atlas + Podcast Player + 3D WebGL Planetary System
        if (!document.getElementById('sun-corpus-atlas')) {
            const renderCol = (trackObj) => {
                const links = CORPUS.filter(item => item.track === trackObj.key).map(item => {
                    const active = item.file === currentFile ? ' is-current' : '';
                    return `<a href="${item.file}" class="atlas-link${active}" data-atlas-file="${item.file}">
                        <span class="atlas-badge" style="color:${trackObj.hex}">${item.badge}</span>
                        <span lang="fr">${item.fr}</span>
                        <span lang="en">${item.en}</span>
                    </a>`;
                }).join('');
                return `<div class="atlas-col">
                    <h4 style="color:${trackObj.hex};"><span lang="fr">${trackObj.fr}</span><span lang="en">${trackObj.en}</span></h4>
                    ${links}
                </div>`;
            };

            const BAR_COUNT = 44;
            let waveformBarsHTML = '';
            for (let i = 0; i < BAR_COUNT; i++) {
                const h = Math.round(24 + 72 * Math.abs(Math.sin(i * 0.47 + 0.6) * 0.68 + Math.cos(i * 1.13) * 0.32));
                waveformBarsHTML += `<span class="pod-wf-bar" style="height:${Math.min(100, Math.max(20, h))}%;"></span>`;
            }

            const focusPillsHTML = TRACK_STARS.map(ts => {
                const count = CORPUS.filter(c => c.track === ts.key).length;
                return `<button type="button" class="galaxy-pill-btn" data-galaxy-focus="${ts.key}" style="--pill-color:${ts.hex};">
                    ★ <span lang="fr">${ts.shortFr} (${count})</span><span lang="en">${ts.shortEn} (${count})</span>
                </button>`;
            }).join('');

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

                <!-- LECTEUR PODCAST DYNAMIQUE FR / EN -->
                <div class="atlas-podcast-card" id="atlas-podcast-player" role="region" aria-label="Podcast Audio — The Sun Standard">
                    <audio id="atlas-pod-audio" preload="metadata"></audio>
                    <div class="pod-top-row">
                        <div class="pod-brand-group">
                            <div class="pod-disc-orb" id="atlas-pod-orb" title="Lire / Pause">
                                <div id="atlas-pod-svg"></div>
                                <div class="pod-eq-bars" aria-hidden="true"><i></i><i></i><i></i></div>
                                <span class="pod-flag-chip" id="atlas-pod-flag">🇫🇷 FR</span>
                            </div>
                            <div class="pod-meta">
                                <div class="pod-kicker-row">
                                    <span class="pod-kicker-text" id="atlas-pod-kicker"></span>
                                    <div class="pod-version-switch" role="group" aria-label="Format du podcast">
                                        <button type="button" class="pod-ver-btn is-active" id="atlas-pod-ver-public" data-ver="public">
                                            <span lang="fr">Grand public</span><span lang="en">Public</span>
                                        </button>
                                        <button type="button" class="pod-ver-btn" id="atlas-pod-ver-long" data-ver="long">
                                            <span lang="fr">Version longue</span><span lang="en">Long version</span>
                                        </button>
                                    </div>
                                    <button type="button" class="pod-lang-pill" id="atlas-pod-edition" title="Basculer la langue / Switch language"></button>
                                </div>
                                <h4 class="pod-title" id="atlas-pod-title"></h4>
                                <p class="pod-desc" id="atlas-pod-desc"></p>
                            </div>
                        </div>

                        <a id="atlas-pod-dl" class="pod-dl-btn" href="../assets/audio/thesunstandard-synthese-fr.mp3" download="thesunstandard-synthese-fr.mp3">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                                <polyline points="7 10 12 15 17 10"/>
                                <line x1="12" y1="15" x2="12" y2="3"/>
                            </svg>
                            <span id="atlas-pod-dl-text">Télécharger .MP3 (FR)</span>
                        </a>
                    </div>

                    <div class="pod-player-bar">
                        <div class="pod-transport">
                            <button type="button" class="pod-icon-btn" id="atlas-pod-back" title="-15s" aria-label="-15 secondes">↺ 15s</button>
                            <button type="button" class="pod-play-btn" id="atlas-pod-play" aria-label="Play">
                                <svg id="atlas-pod-play-icon" width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                                    <polygon points="6,4 20,12 6,20"/>
                                </svg>
                            </button>
                            <button type="button" class="pod-icon-btn" id="atlas-pod-fwd" title="+15s" aria-label="+15 secondes">15s ↻</button>
                        </div>

                        <span class="pod-time current" id="atlas-pod-cur">00:00</span>

                        <div class="pod-scrubber-stage">
                            <div class="pod-waveform" id="atlas-pod-waveform">${waveformBarsHTML}</div>
                            <input type="range" class="pod-seek-slider" id="atlas-pod-seek" min="0" max="1000" value="0" step="1" aria-label="Progression audio">
                        </div>

                        <span class="pod-time" id="atlas-pod-dur">--:--</span>

                        <div class="pod-extras">
                            <button type="button" class="pod-icon-btn" id="atlas-pod-speed" title="Vitesse de lecture / Playback speed">1×</button>
                            <button type="button" class="pod-icon-btn" id="atlas-pod-mute" title="Son / Mute" aria-label="Mute">🔊</button>
                        </div>
                    </div>
                </div>

                <!-- SYSTÈME PLANÉTAIRE 3D WEBGL : 1 ÉTOILE JAUNE CENTRALE -> 4 ÉTOILES-PISTES -> 17 PLANÈTES-ARTICLES -->
                <div class="atlas-galaxy-shell" id="atlas-galaxy-shell">
                    <div class="atlas-galaxy-toolbar">
                        <div class="galaxy-focus-pills">
                            <button type="button" class="galaxy-pill-btn is-active" data-galaxy-focus="sun" style="--pill-color:#ffcc00;">
                                ☀ <span lang="fr">Système Solaire (17)</span><span lang="en">Full Solar System (17)</span>
                            </button>
                            ${focusPillsHTML}
                        </div>
                        <div class="galaxy-cam-tools">
                            <button type="button" class="galaxy-tool-btn" id="galaxy-btn-pause" title="Pause / Orbite">⏸</button>
                            <button type="button" class="galaxy-tool-btn" id="galaxy-btn-labels" title="Afficher/Masquer les étiquettes">🏷️</button>
                            <button type="button" class="galaxy-tool-btn" id="galaxy-btn-zoom-in" title="Zoom +">＋</button>
                            <button type="button" class="galaxy-tool-btn" id="galaxy-btn-zoom-out" title="Zoom −">－</button>
                        </div>
                    </div>

                    <div class="atlas-galaxy-viewport" id="atlas-galaxy-viewport">
                        <canvas id="atlas-galaxy-canvas" aria-label="Carte céleste 3D WebGL interactive du corpus L'Étalon Solaire"></canvas>
                        <div class="atlas-galaxy-labels" id="atlas-galaxy-labels"></div>
                    </div>

                    <div class="atlas-galaxy-hud">
                        <div class="galaxy-hud-info">
                            <span class="galaxy-hud-dot" id="galaxy-hud-dot"></span>
                            <div class="galaxy-hud-text" id="galaxy-hud-text"></div>
                        </div>
                        <span class="galaxy-hud-hint">
                            <span lang="fr">🖱️ Glisser : orbiter 3D · Clic étoile : zoom · Clic planète : ouvrir</span>
                            <span lang="en">🖱️ Drag: 3D orbit · Click star: focus · Click planet: open</span>
                        </span>
                        <a class="galaxy-hud-cta" id="galaxy-hud-cta" href="${homeHref}"></a>
                    </div>
                </div>

                <div class="atlas-tracks">
                    ${TRACK_STARS.map(renderCol).join('')}
                </div>
            `;

            if (topSlot) {
                topSlot.appendChild(wrapper);
            } else if (article) {
                const navBlock = article.querySelector('.article-navigation');
                if (navBlock) {
                    navBlock.parentNode.insertBefore(wrapper, navBlock);
                } else {
                    article.appendChild(wrapper);
                }
            } else {
                host.appendChild(wrapper);
            }

            // Cross-hover from 4-column list to 3D planets
            wrapper.querySelectorAll('.atlas-link[data-atlas-file]').forEach(link => {
                link.addEventListener('pointerenter', () => {
                    externalHoveredFile = link.getAttribute('data-atlas-file');
                });
                link.addEventListener('pointerleave', () => {
                    if (externalHoveredFile === link.getAttribute('data-atlas-file')) {
                        externalHoveredFile = null;
                    }
                });
            });

            initPodcastController();
            initGalaxyWebGL(currentFile, currentEntry, homeHref);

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

    /* =========================================================================
       3D WEBGL PLANETARY & STELLAR SYSTEM ENGINE (ZERO DEPENDENCY)
       ========================================================================= */
    function initGalaxyWebGL(currentFile, currentEntry, homeHref) {
        const shell = document.getElementById('atlas-galaxy-shell');
        const viewport = document.getElementById('atlas-galaxy-viewport');
        const canvas = document.getElementById('atlas-galaxy-canvas');
        const labelsLayer = document.getElementById('atlas-galaxy-labels');
        const hudDot = document.getElementById('galaxy-hud-dot');
        const hudText = document.getElementById('galaxy-hud-text');
        const hudCta = document.getElementById('galaxy-hud-cta');
        if (!shell || !viewport || !canvas || !labelsLayer) return;

        const gl = canvas.getContext('webgl', { antialias: true, alpha: false }) ||
                   canvas.getContext('experimental-webgl');
        if (!gl) {
            shell.style.display = 'none';
            return;
        }

        // --- 1. Compile GLSL Shaders ---
        function compileShader(type, src) {
            const sh = gl.createShader(type);
            gl.shaderSource(sh, src);
            gl.compileShader(sh);
            if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
                gl.deleteShader(sh);
                return null;
            }
            return sh;
        }

        function createProgram(vsSrc, fsSrc) {
            const vs = compileShader(gl.VERTEX_SHADER, vsSrc);
            const fs = compileShader(gl.FRAGMENT_SHADER, fsSrc);
            if (!vs || !fs) return null;
            const p = gl.createProgram();
            gl.attachShader(p, vs);
            gl.attachShader(p, fs);
            gl.linkProgram(p);
            if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return null;
            return p;
        }

        const PRECISION_HEADER = `
            #ifdef GL_FRAGMENT_PRECISION_HIGH
            precision highp float;
            #else
            precision mediump float;
            #endif
        `;

        // Program A: 3D Spheres (Central Giant Yellow Star, 4 Track Stars, 15 Article Planets)
        const sphereProg = createProgram(`
            attribute vec3 a_pos;
            uniform mat4 u_vp;
            uniform vec3 u_center;
            uniform float u_radius;
            varying vec3 v_norm;
            varying vec3 v_world;
            void main() {
                v_norm = a_pos;
                v_world = u_center + a_pos * u_radius;
                gl_Position = u_vp * vec4(v_world, 1.0);
            }
        `, PRECISION_HEADER + `
            uniform vec3 u_color;
            uniform float u_kind;      // 0.0 = Central Sun, 1.0 = Track Star, 2.0 = Planet, 3.0 = Highlighted Planet
            uniform float u_time;
            uniform vec3 u_parentPos;
            uniform vec3 u_camPos;
            varying vec3 v_norm;
            varying vec3 v_world;

            void main() {
                vec3 N = normalize(v_norm);
                vec3 V = normalize(u_camPos - v_world);
                float ndv = max(dot(N, V), 0.0);

                if (u_kind < 1.5) {
                    // Self-luminous Star with 3D convective plasma granulation
                    float speed = (u_kind < 0.5) ? 1.35 : 1.85;
                    vec3 q = N * ((u_kind < 0.5) ? 5.5 : 7.0);
                    float gran1 = sin(q.x + u_time * speed) * cos(q.y - u_time * 0.9) * sin(q.z + u_time * 0.7);
                    float gran2 = sin(q.x * 2.3 - u_time * 1.7) * cos(q.z * 2.1 + u_time * 1.4);
                    float plasma = 0.5 + 0.32 * gran1 + 0.18 * gran2;

                    vec3 hotCore = vec3(1.0, 0.98, 0.88);
                    vec3 midCol = mix(u_color, hotCore, pow(ndv, 1.45) * 0.78 + plasma * 0.18);
                    vec3 limbCol = u_color * (0.75 + 0.45 * plasma);
                    vec3 finalStar = mix(limbCol, midCol, smoothstep(0.05, 0.85, ndv));
                    gl_FragColor = vec4(finalStar, 1.0);
                } else {
                    // Planet illuminated by Central Yellow Sun (0,0,0) + Parent Track Star (u_parentPos)
                    vec3 L_sun = normalize(-v_world);
                    vec3 L_star = normalize(u_parentPos - v_world);

                    float diffSun = max(dot(N, L_sun), 0.0);
                    float diffStar = max(dot(N, L_star), 0.0);

                    // Subtle atmospheric banding on planet surface
                    float bands = 0.88 + 0.12 * sin(N.y * 15.0 + sin(N.x * 4.0 + u_time * 0.4) * 1.4);
                    vec3 baseAlbedo = u_color * bands;

                    vec3 sunLight = vec3(1.0, 0.90, 0.62) * (0.14 + 0.72 * diffSun);
                    vec3 starLight = mix(u_color, vec3(1.0), 0.35) * (0.55 * diffStar);

                    // Specular glint + Fresnel atmosphere rim
                    vec3 H = normalize(L_sun + V);
                    float spec = pow(max(dot(N, H), 0.0), 26.0) * 0.38;
                    float rim = pow(1.0 - ndv, 2.4);
                    vec3 rimGlow = mix(u_color, vec3(1.0, 0.86, 0.35), (u_kind > 2.5) ? 0.6 : 0.2) * rim * ((u_kind > 2.5) ? 1.15 : 0.68);

                    vec3 col = baseAlbedo * (sunLight + starLight) + vec3(1.0, 0.95, 0.8) * spec + rimGlow;
                    gl_FragColor = vec4(col, 1.0);
                }
            }
        `);

        // Program B: Additive Volumetric Corona Billboards
        const glowProg = createProgram(`
            attribute vec2 a_quad;
            uniform mat4 u_vp;
            uniform vec3 u_center;
            uniform vec3 u_camRight;
            uniform vec3 u_camUp;
            uniform float u_size;
            varying vec2 v_uv;
            void main() {
                v_uv = a_quad;
                vec3 world = u_center + (u_camRight * a_quad.x + u_camUp * a_quad.y) * u_size;
                gl_Position = u_vp * vec4(world, 1.0);
            }
        `, PRECISION_HEADER + `
            uniform vec3 u_color;
            uniform float u_intensity;
            varying vec2 v_uv;
            void main() {
                float d = length(v_uv);
                if (d > 1.0) discard;
                float core = exp(-d * d * 5.2);
                float halo = pow(max(1.0 - d, 0.0), 2.4) * 0.55;
                float alpha = (core + halo) * u_intensity;
                vec3 col = mix(u_color, vec3(1.0, 0.97, 0.86), core * 0.65);
                gl_FragColor = vec4(col * alpha, alpha);
            }
        `);

        // Program C: 3D Orbit Lines & Rings
        const lineProg = createProgram(`
            attribute vec3 a_pos;
            uniform mat4 u_vp;
            void main() {
                gl_Position = u_vp * vec4(a_pos, 1.0);
            }
        `, PRECISION_HEADER + `
            uniform vec4 u_color;
            void main() {
                gl_FragColor = u_color;
            }
        `);

        // Program D: 3D Background Starfield
        const bgStarProg = createProgram(`
            attribute vec3 a_pos;
            attribute float a_seed;
            uniform mat4 u_vp;
            uniform float u_time;
            uniform float u_dpr;
            varying float v_twinkle;
            varying float v_seed;
            void main() {
                v_seed = a_seed;
                v_twinkle = 0.55 + 0.45 * sin(u_time * 1.9 + a_seed * 43.0);
                gl_Position = u_vp * vec4(a_pos, 1.0);
                gl_PointSize = (1.1 + mod(a_seed * 17.0, 1.8)) * u_dpr;
            }
        `, PRECISION_HEADER + `
            varying float v_twinkle;
            varying float v_seed;
            void main() {
                vec2 p = gl_PointCoord - vec2(0.5);
                float r = length(p);
                if (r > 0.5) discard;
                float soft = smoothstep(0.5, 0.05, r);
                vec3 tint = mix(vec3(0.85, 0.92, 1.0), vec3(1.0, 0.86, 0.58), fract(v_seed * 7.3));
                gl_FragColor = vec4(tint, soft * v_twinkle * 0.85);
            }
        `);

        if (!sphereProg || !glowProg || !lineProg || !bgStarProg) return;

        // --- 2. Build Reusable 3D Geometry Buffers ---
        // UV Sphere (26x18)
        const latBands = 18, lonBands = 26;
        const sphereVerts = [];
        const sphereIdx = [];
        for (let lat = 0; lat <= latBands; lat++) {
            const theta = (lat * Math.PI) / latBands;
            const sinT = Math.sin(theta), cosT = Math.cos(theta);
            for (let lon = 0; lon <= lonBands; lon++) {
                const phi = (lon * 2 * Math.PI) / lonBands;
                sphereVerts.push(Math.cos(phi) * sinT, cosT, Math.sin(phi) * sinT);
            }
        }
        for (let lat = 0; lat < latBands; lat++) {
            for (let lon = 0; lon < lonBands; lon++) {
                const first = lat * (lonBands + 1) + lon;
                const second = first + lonBands + 1;
                sphereIdx.push(first, second, first + 1, second, second + 1, first + 1);
            }
        }
        const sphereVbo = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, sphereVbo);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(sphereVerts), gl.STATIC_DRAW);

        const sphereIbo = gl.createBuffer();
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, sphereIbo);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(sphereIdx), gl.STATIC_DRAW);
        const sphereIndexCount = sphereIdx.length;

        // Billboard Quad
        const quadVbo = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, quadVbo);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]), gl.STATIC_DRAW);

        // Dynamic Line Buffer for Orbits
        const ORBIT_SEGMENTS = 72;
        const orbitScratch = new Float32Array(ORBIT_SEGMENTS * 3);
        const lineVbo = gl.createBuffer();

        // 3D Deep-Space Starfield (550 stars)
        const BG_STAR_COUNT = 550;
        const bgStarData = new Float32Array(BG_STAR_COUNT * 4);
        for (let i = 0; i < BG_STAR_COUNT; i++) {
            const u = Math.random() * 2 - 1;
            const phi = Math.random() * Math.PI * 2;
            const rad = 36 + Math.random() * 28;
            const s = Math.sqrt(1 - u * u);
            bgStarData[i * 4 + 0] = rad * s * Math.cos(phi);
            bgStarData[i * 4 + 1] = rad * u * 0.72;
            bgStarData[i * 4 + 2] = rad * s * Math.sin(phi);
            bgStarData[i * 4 + 3] = Math.random();
        }
        const bgStarVbo = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, bgStarVbo);
        gl.bufferData(gl.ARRAY_BUFFER, bgStarData, gl.STATIC_DRAW);

        // --- 3. Assemble Celestial Hierarchy (1 Central Sun + 4 Track Stars + 15 Article Planets) ---
        const bodies = [];

        const centralSun = {
            id: 'sun',
            kind: 'sun',
            fr: "L'Étalon Solaire (Grande Étoile Centrale)",
            en: 'The Sun Standard (Central Star)',
            badge: '☀ 432 Hz',
            hex: '#ffcc00',
            rgb: [1.0, 0.80, 0.05],
            radius: 1.48,
            pos: [0, 0, 0],
            href: homeHref
        };
        bodies.push(centralSun);

        const starMap = {};
        TRACK_STARS.forEach(ts => {
            const starBody = {
                id: `star-${ts.key}`,
                kind: 'star',
                trackKey: ts.key,
                roman: ts.roman,
                fr: ts.fr,
                en: ts.en,
                shortFr: ts.shortFr,
                shortEn: ts.shortEn,
                badge: `★ ${ts.roman}`,
                hex: ts.hex,
                rgb: ts.rgb,
                radius: 0.60,
                orbitR: ts.orbitR,
                baseAngle: ts.baseAngle,
                tiltX: ts.tiltX,
                tiltZ: ts.tiltZ,
                pos: [0, 0, 0]
            };
            starMap[ts.key] = starBody;
            bodies.push(starBody);
        });

        TRACK_STARS.forEach(ts => {
            const trackItems = CORPUS.filter(c => c.track === ts.key);
            trackItems.forEach((item, idx) => {
                const isCurrent = item.file === currentFile;
                const orbitR = 1.22 + idx * 0.36;
                const speed = (0.78 / Math.pow(orbitR, 0.85)) * (idx % 2 === 0 ? 1 : 0.88);
                bodies.push({
                    id: `planet-${item.file}`,
                    kind: 'planet',
                    file: item.file,
                    trackKey: ts.key,
                    parentStar: starMap[ts.key],
                    fr: item.fr,
                    en: item.en,
                    badge: item.badge,
                    hex: ts.hex,
                    rgb: ts.rgb,
                    isCurrent: isCurrent,
                    radius: isCurrent ? 0.31 : 0.23,
                    orbitR: orbitR,
                    speed: speed,
                    phase: idx * 2.39996, // Golden-angle distribution
                    inclX: ((idx % 3) - 1) * 0.14,
                    inclZ: ((idx % 2) - 0.5) * 0.12,
                    pos: [0, 0, 0]
                });
            });
        });

        // Create lightweight DOM Pins for 3D projection
        bodies.forEach(b => {
            const pin = document.createElement('div');
            pin.className = `gal-pin is-${b.kind}` + (b.isCurrent ? ' is-current' : '');
            const inner = document.createElement('span');
            inner.className = 'gal-pin-inner';
            if (b.kind === 'star') {
                inner.style.borderColor = b.hex;
                inner.style.color = b.hex;
            } else if (b.kind === 'planet' && !b.isCurrent) {
                inner.style.borderColor = b.hex + '66';
            }
            pin.appendChild(inner);

            pin.addEventListener('pointerenter', () => { hoveredBody = b; });
            pin.addEventListener('pointerleave', () => { if (hoveredBody === b) hoveredBody = null; });
            pin.addEventListener('click', (e) => {
                e.stopPropagation();
                activateBody(b);
            });

            labelsLayer.appendChild(pin);
            b.pinEl = pin;
            b.pinInnerEl = inner;
        });

        function refreshPinLabels() {
            const lang = detectActiveLang();
            bodies.forEach(b => {
                if (b.kind === 'sun') {
                    b.pinInnerEl.textContent = lang === 'en' ? '☀ THE SUN STANDARD' : "☀ L'ÉTALON SOLAIRE";
                } else if (b.kind === 'star') {
                    b.pinInnerEl.textContent = `★ ${lang === 'en' ? b.shortEn : b.shortFr}`;
                } else {
                    b.pinInnerEl.textContent = b.isCurrent
                        ? `★ ${b.badge}`
                        : b.badge;
                }
            });
        }

        // --- 4. 3D Matrix Utilities (Column-Major OpenGL) ---
        function mat4Perspective(fovy, aspect, near, far) {
            const f = 1.0 / Math.tan(fovy * 0.5);
            const nf = 1.0 / (near - far);
            const out = new Float32Array(16);
            out[0] = f / aspect;
            out[5] = f;
            out[10] = (far + near) * nf;
            out[11] = -1.0;
            out[14] = (2.0 * far * near) * nf;
            return out;
        }

        function mat4LookAt(eye, target, up) {
            let zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
            let len = Math.hypot(zx, zy, zz) || 1;
            zx /= len; zy /= len; zz /= len;

            let xx = up[1] * zz - up[2] * zy;
            let xy = up[2] * zx - up[0] * zz;
            let xz = up[0] * zy - up[1] * zx;
            len = Math.hypot(xx, xy, xz) || 1;
            xx /= len; xy /= len; xz /= len;

            const yx = zy * xz - zz * xy;
            const yy = zz * xx - zx * xz;
            const yz = zx * xy - zy * xx;

            const out = new Float32Array(16);
            out[0] = xx; out[1] = yx; out[2] = zx; out[3] = 0;
            out[4] = xy; out[5] = yy; out[6] = zy; out[7] = 0;
            out[8] = xz; out[9] = yz; out[10] = zz; out[11] = 0;
            out[12] = -(xx * eye[0] + xy * eye[1] + xz * eye[2]);
            out[13] = -(yx * eye[0] + yy * eye[1] + yz * eye[2]);
            out[14] = -(zx * eye[0] + zy * eye[1] + zz * eye[2]);
            out[15] = 1;
            return out;
        }

        function mat4Multiply(a, b) {
            const out = new Float32Array(16);
            for (let col = 0; col < 4; col++) {
                const b0 = b[col * 4], b1 = b[col * 4 + 1], b2 = b[col * 4 + 2], b3 = b[col * 4 + 3];
                out[col * 4 + 0] = a[0] * b0 + a[4] * b1 + a[8]  * b2 + a[12] * b3;
                out[col * 4 + 1] = a[1] * b0 + a[5] * b1 + a[9]  * b2 + a[13] * b3;
                out[col * 4 + 2] = a[2] * b0 + a[6] * b1 + a[10] * b2 + a[14] * b3;
                out[col * 4 + 3] = a[3] * b0 + a[7] * b1 + a[11] * b2 + a[15] * b3;
            }
            return out;
        }

        function projectWorld(p, vp, w, h) {
            const cx = vp[0] * p[0] + vp[4] * p[1] + vp[8]  * p[2] + vp[12];
            const cy = vp[1] * p[0] + vp[5] * p[1] + vp[9]  * p[2] + vp[13];
            const cz = vp[2] * p[0] + vp[6] * p[1] + vp[10] * p[2] + vp[14];
            const cw = vp[3] * p[0] + vp[7] * p[1] + vp[11] * p[2] + vp[15];
            if (cw <= 0.05) return { visible: false, x: -9999, y: -9999, depth: 9999 };
            const ndcX = cx / cw;
            const ndcY = cy / cw;
            return {
                visible: ndcX >= -1.15 && ndcX <= 1.15 && ndcY >= -1.15 && ndcY <= 1.15,
                x: (ndcX * 0.5 + 0.5) * w,
                y: (1.0 - (ndcY * 0.5 + 0.5)) * h,
                depth: cz / cw,
                cw: cw
            };
        }

        function computeOrbitPoint(center, radius, angle, tiltX, tiltZ, out) {
            const x0 = Math.cos(angle) * radius;
            const z0 = Math.sin(angle) * radius;
            const y = x0 * Math.sin(tiltZ) + z0 * Math.sin(tiltX);
            out[0] = center[0] + x0;
            out[1] = center[1] + y;
            out[2] = center[2] + z0;
        }

        // --- 5. Camera, Interaction & Focus State ---
        let camYaw = 0.62;
        let camPitch = 0.58;
        let camDist = 19.5;
        let targetDist = 19.5;
        let camTarget = [0, 0, 0];
        let focusMode = 'sun'; // 'sun' or trackKey
        let isPaused = false;
        let showPlanetLabels = true;
        let orbitalClock = 0;
        let hoveredBody = null;
        let lastHudSignature = '';

        const focusBtns = Array.from(shell.querySelectorAll('[data-galaxy-focus]'));
        function setFocusMode(mode) {
            focusMode = mode;
            targetDist = mode === 'sun' ? 19.5 : 7.6;
            focusBtns.forEach(btn => {
                btn.classList.toggle('is-active', btn.getAttribute('data-galaxy-focus') === mode);
            });
            updateHudBar(true);
        }

        focusBtns.forEach(btn => {
            btn.addEventListener('click', () => setFocusMode(btn.getAttribute('data-galaxy-focus')));
        });

        function activateBody(b) {
            if (!b) return;
            if (b.kind === 'sun') {
                if (focusMode !== 'sun') {
                    setFocusMode('sun');
                } else {
                    window.location.href = homeHref;
                }
            } else if (b.kind === 'star') {
                setFocusMode(focusMode === b.trackKey ? 'sun' : b.trackKey);
            } else if (b.kind === 'planet') {
                window.location.href = b.file;
            }
        }

        // Toolbar controls
        const btnPause = document.getElementById('galaxy-btn-pause');
        const btnLabels = document.getElementById('galaxy-btn-labels');
        const btnZoomIn = document.getElementById('galaxy-btn-zoom-in');
        const btnZoomOut = document.getElementById('galaxy-btn-zoom-out');

        btnPause.addEventListener('click', () => {
            isPaused = !isPaused;
            btnPause.textContent = isPaused ? '▶' : '⏸';
        });
        btnLabels.addEventListener('click', () => {
            showPlanetLabels = !showPlanetLabels;
            shell.classList.toggle('atlas-galaxy-ShellLabelsOff', !showPlanetLabels);
        });
        btnZoomIn.addEventListener('click', () => {
            targetDist = Math.max(4.5, targetDist * 0.8);
        });
        btnZoomOut.addEventListener('click', () => {
            targetDist = Math.min(30.0, targetDist * 1.25);
        });

        // Pointer drag orbit + screen-space picking
        let dragging = false;
        let downX = 0, downY = 0, lastX = 0, lastY = 0, dragTravel = 0;
        let screenProjections = [];

        canvas.addEventListener('pointerdown', (e) => {
            dragging = true;
            downX = lastX = e.clientX;
            downY = lastY = e.clientY;
            dragTravel = 0;
            canvas.classList.add('is-dragging');
            try { canvas.setPointerCapture(e.pointerId); } catch (err) {}
        });

        canvas.addEventListener('pointermove', (e) => {
            const rect = canvas.getBoundingClientRect();
            const mx = e.clientX - rect.left;
            const my = e.clientY - rect.top;

            if (dragging) {
                const dx = e.clientX - lastX;
                const dy = e.clientY - lastY;
                lastX = e.clientX;
                lastY = e.clientY;
                dragTravel += Math.hypot(dx, dy);
                camYaw -= dx * 0.0065;
                camPitch = Math.max(0.10, Math.min(1.42, camPitch + dy * 0.0055));
                return;
            }

            // Pick closest projected 3D sphere under pointer
            let best = null;
            let bestDist = Infinity;
            for (let i = 0; i < screenProjections.length; i++) {
                const sp = screenProjections[i];
                if (!sp.proj.visible) continue;
                const hitRadius = Math.max(15, (sp.body.radius * 420) / Math.max(2, sp.proj.cw));
                const d = Math.hypot(mx - sp.proj.x, my - sp.proj.y);
                if (d < hitRadius && d < bestDist) {
                    bestDist = d;
                    best = sp.body;
                }
            }
            hoveredBody = best;
            canvas.classList.toggle('is-pointer', Boolean(best));
        });

        function endPointer(e) {
            if (!dragging) return;
            dragging = false;
            canvas.classList.remove('is-dragging');
            try { canvas.releasePointerCapture(e.pointerId); } catch (err) {}
            if (dragTravel < 6 && hoveredBody) {
                activateBody(hoveredBody);
            }
        }
        canvas.addEventListener('pointerup', endPointer);
        canvas.addEventListener('pointercancel', endPointer);
        canvas.addEventListener('pointerleave', () => {
            if (!dragging) hoveredBody = null;
        });

        // Ctrl/Cmd + wheel zoom so normal page scrolling remains unobstructed
        canvas.addEventListener('wheel', (e) => {
            if (e.ctrlKey || e.metaKey || e.shiftKey) {
                e.preventDefault();
                targetDist = Math.max(4.5, Math.min(30.0, targetDist * (e.deltaY > 0 ? 1.1 : 0.9)));
            }
        }, { passive: false });

        function updateHudBar(force) {
            const lang = detectActiveLang();
            const activeExternal = externalHoveredFile
                ? bodies.find(b => b.file === externalHoveredFile)
                : null;
            const inspected = hoveredBody || activeExternal ||
                (focusMode !== 'sun' ? starMap[focusMode] : null) ||
                bodies.find(b => b.isCurrent) ||
                centralSun;

            const sig = `${lang}:${inspected.id}:${focusMode}`;
            if (!force && sig === lastHudSignature) return;
            lastHudSignature = sig;

            // Highlight matching link in 4-column list
            document.querySelectorAll('#sun-corpus-atlas .atlas-link[data-atlas-file]').forEach(a => {
                a.classList.toggle('is-3d-hovered', Boolean(hoveredBody && hoveredBody.file === a.getAttribute('data-atlas-file')));
            });

            hudDot.style.background = inspected.hex;
            hudDot.style.boxShadow = `0 0 10px ${inspected.hex}`;

            if (inspected.kind === 'sun') {
                hudText.innerHTML = lang === 'en'
                    ? `<strong>☀ The Sun Standard</strong> · Central Yellow Star (4 Track Stars &amp; 15 orbiting Articles)`
                    : `<strong>☀ L'Étalon Solaire</strong> · Grande Étoile Jaune centrale (4 Étoiles-Pistes &amp; 15 Articles en orbite)`;
                hudCta.textContent = lang === 'en' ? 'Portal Home →' : 'Accueil Portail →';
                hudCta.href = homeHref;
                hudCta.onclick = null;
            } else if (inspected.kind === 'star') {
                const count = CORPUS.filter(c => c.track === inspected.trackKey).length;
                hudText.innerHTML = lang === 'en'
                    ? `<strong>★ ${inspected.en}</strong> · Track Star (${count} orbiting article-planets)`
                    : `<strong>★ ${inspected.fr}</strong> · Étoile-Piste (${count} planètes-articles en orbite)`;
                const zoomedHere = focusMode === inspected.trackKey;
                hudCta.textContent = zoomedHere
                    ? (lang === 'en' ? '☀ Reset View' : '☀ Vue Globale')
                    : (lang === 'en' ? '🔭 Focus Star' : '🔭 Zoom Étoile');
                hudCta.href = '#atlas-galaxy-shell';
                hudCta.onclick = (ev) => {
                    ev.preventDefault();
                    setFocusMode(zoomedHere ? 'sun' : inspected.trackKey);
                };
            } else {
                const hereTag = inspected.isCurrent
                    ? (lang === 'en' ? ' · <em>(Current Page)</em>' : ' · <em>(Page actuelle)</em>')
                    : '';
                hudText.innerHTML = `<strong>🪐 [${inspected.badge}]</strong> ${lang === 'en' ? inspected.en : inspected.fr}${hereTag}`;
                hudCta.textContent = lang === 'en' ? 'Read Article →' : "Lire l'article →";
                hudCta.href = inspected.file;
                hudCta.onclick = null;
            }
        }

        // --- 6. Resize & Viewport Visibility Management ---
        let viewW = 1, viewH = 1, dpr = 1;
        function resizeCanvas() {
            dpr = Math.min(window.devicePixelRatio || 1, 2);
            viewW = Math.max(1, viewport.clientWidth);
            viewH = Math.max(1, viewport.clientHeight);
            const pw = Math.round(viewW * dpr);
            const ph = Math.round(viewH * dpr);
            if (canvas.width !== pw || canvas.height !== ph) {
                canvas.width = pw;
                canvas.height = ph;
                gl.viewport(0, 0, pw, ph);
            }
        }
        new ResizeObserver(resizeCanvas).observe(viewport);
        resizeCanvas();
        refreshPinLabels();

        window.addEventListener('sun-lang-change', () => {
            refreshPinLabels();
            updateHudBar(true);
        });
        const langObs = new MutationObserver(() => {
            refreshPinLabels();
            updateHudBar(true);
        });
        if (document.body) {
            langObs.observe(document.body, { attributes: true, attributeFilter: ['class', 'lang', 'data-lang'] });
        }

        // Pause WebGL loop when scrolled far away to save GPU resources
        let isVisibleInViewport = true;
        if ('IntersectionObserver' in window) {
            const io = new IntersectionObserver(entries => {
                isVisibleInViewport = entries.some(en => en.isIntersecting);
            }, { rootMargin: '250px' });
            io.observe(shell);
        }

        // --- 7. Uniform & Attribute Locations ---
        const locSphere = {
            pos: gl.getAttribLocation(sphereProg, 'a_pos'),
            vp: gl.getUniformLocation(sphereProg, 'u_vp'),
            center: gl.getUniformLocation(sphereProg, 'u_center'),
            radius: gl.getUniformLocation(sphereProg, 'u_radius'),
            color: gl.getUniformLocation(sphereProg, 'u_color'),
            kind: gl.getUniformLocation(sphereProg, 'u_kind'),
            time: gl.getUniformLocation(sphereProg, 'u_time'),
            parentPos: gl.getUniformLocation(sphereProg, 'u_parentPos'),
            camPos: gl.getUniformLocation(sphereProg, 'u_camPos')
        };

        const locGlow = {
            quad: gl.getAttribLocation(glowProg, 'a_quad'),
            vp: gl.getUniformLocation(glowProg, 'u_vp'),
            center: gl.getUniformLocation(glowProg, 'u_center'),
            camRight: gl.getUniformLocation(glowProg, 'u_camRight'),
            camUp: gl.getUniformLocation(glowProg, 'u_camUp'),
            size: gl.getUniformLocation(glowProg, 'u_size'),
            color: gl.getUniformLocation(glowProg, 'u_color'),
            intensity: gl.getUniformLocation(glowProg, 'u_intensity')
        };

        const locLine = {
            pos: gl.getAttribLocation(lineProg, 'a_pos'),
            vp: gl.getUniformLocation(lineProg, 'u_vp'),
            color: gl.getUniformLocation(lineProg, 'u_color')
        };

        const locBg = {
            pos: gl.getAttribLocation(bgStarProg, 'a_pos'),
            seed: gl.getAttribLocation(bgStarProg, 'a_seed'),
            vp: gl.getUniformLocation(bgStarProg, 'u_vp'),
            time: gl.getUniformLocation(bgStarProg, 'u_time'),
            dpr: gl.getUniformLocation(bgStarProg, 'u_dpr')
        };

        function drawOrbitRing(center, radius, tiltX, tiltZ, rgba) {
            for (let i = 0; i < ORBIT_SEGMENTS; i++) {
                const ang = (i / ORBIT_SEGMENTS) * Math.PI * 2;
                const x0 = Math.cos(ang) * radius;
                const z0 = Math.sin(ang) * radius;
                orbitScratch[i * 3 + 0] = center[0] + x0;
                orbitScratch[i * 3 + 1] = center[1] + x0 * Math.sin(tiltZ) + z0 * Math.sin(tiltX);
                orbitScratch[i * 3 + 2] = center[2] + z0;
            }
            gl.bindBuffer(gl.ARRAY_BUFFER, lineVbo);
            gl.bufferData(gl.ARRAY_BUFFER, orbitScratch, gl.DYNAMIC_DRAW);
            gl.vertexAttribPointer(locLine.pos, 3, gl.FLOAT, false, 0, 0);
            gl.uniform4f(locLine.color, rgba[0], rgba[1], rgba[2], rgba[3]);
            gl.drawArrays(gl.LINE_LOOP, 0, ORBIT_SEGMENTS);
        }

        // --- 8. Main 60 FPS WebGL Render Loop ---
        let lastFrameTime = performance.now();
        function renderFrame(now) {
            requestAnimationFrame(renderFrame);
            const dt = Math.min((now - lastFrameTime) * 0.001, 0.05);
            lastFrameTime = now;
            if (!isVisibleInViewport) return;

            const shaderTime = now * 0.001;
            const hoverSlowdown = (hoveredBody || externalHoveredFile) ? 0.12 : 1.0;
            if (!isPaused) {
                orbitalClock += dt * hoverSlowdown;
            }
            if (!dragging && !isPaused && !hoveredBody) {
                camYaw += dt * 0.045;
            }

            // Update 3D positions of the 4 Track Stars around the Central Yellow Star (0,0,0)
            TRACK_STARS.forEach((ts, idx) => {
                const sb = starMap[ts.key];
                const resonantAngle = sb.baseAngle + orbitalClock * 0.16 + 0.09 * Math.sin(orbitalClock * 0.45 + idx * 1.5);
                computeOrbitPoint(centralSun.pos, sb.orbitR, resonantAngle, sb.tiltX, sb.tiltZ, sb.pos);
            });

            // Update 3D positions of the 15 Article Planets around their respective Track Star
            bodies.forEach(b => {
                if (b.kind !== 'planet') return;
                const ang = b.phase + orbitalClock * b.speed;
                computeOrbitPoint(b.parentStar.pos, b.orbitR, ang, b.inclX, b.inclZ, b.pos);
            });

            // Smooth camera target & zoom interpolation
            const desiredTarget = (focusMode !== 'sun' && starMap[focusMode])
                ? starMap[focusMode].pos
                : centralSun.pos;
            const lerp = Math.min(1, dt * 5.5);
            camTarget[0] += (desiredTarget[0] - camTarget[0]) * lerp;
            camTarget[1] += (desiredTarget[1] - camTarget[1]) * lerp;
            camTarget[2] += (desiredTarget[2] - camTarget[2]) * lerp;
            camDist += (targetDist - camDist) * lerp;

            const cosP = Math.cos(camPitch), sinP = Math.sin(camPitch);
            const eye = [
                camTarget[0] + camDist * cosP * Math.cos(camYaw),
                camTarget[1] + camDist * sinP,
                camTarget[2] + camDist * cosP * Math.sin(camYaw)
            ];

            const projMat = mat4Perspective(0.74, viewW / viewH, 0.2, 160.0);
            const viewMat = mat4LookAt(eye, camTarget, [0, 1, 0]);
            const vpMat = mat4Multiply(projMat, viewMat);
            const camRight = [viewMat[0], viewMat[4], viewMat[8]];
            const camUp = [viewMat[1], viewMat[5], viewMat[9]];

            gl.clearColor(0.016, 0.022, 0.048, 1.0);
            gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

            // Pass 1: Background 3D Starfield
            gl.disable(gl.DEPTH_TEST);
            gl.enable(gl.BLEND);
            gl.blendFunc(gl.SRC_ALPHA, gl.ONE);
            gl.useProgram(bgStarProg);
            gl.bindBuffer(gl.ARRAY_BUFFER, bgStarVbo);
            gl.enableVertexAttribArray(locBg.pos);
            gl.vertexAttribPointer(locBg.pos, 3, gl.FLOAT, false, 16, 0);
            gl.enableVertexAttribArray(locBg.seed);
            gl.vertexAttribPointer(locBg.seed, 1, gl.FLOAT, false, 16, 12);
            gl.uniformMatrix4fv(locBg.vp, false, vpMat);
            gl.uniform1f(locBg.time, shaderTime);
            gl.uniform1f(locBg.dpr, dpr);
            gl.drawArrays(gl.POINTS, 0, BG_STAR_COUNT);
            gl.disableVertexAttribArray(locBg.seed);

            // Pass 2: 3D Orbital Rings (Heliocentric + Planetary + Current-Planet Saturn Ring)
            gl.enable(gl.DEPTH_TEST);
            gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
            gl.useProgram(lineProg);
            gl.enableVertexAttribArray(locLine.pos);
            gl.uniformMatrix4fv(locLine.vp, false, vpMat);

            TRACK_STARS.forEach(ts => {
                const sb = starMap[ts.key];
                drawOrbitRing(centralSun.pos, sb.orbitR, sb.tiltX, sb.tiltZ, [sb.rgb[0], sb.rgb[1], sb.rgb[2], 0.26]);
            });

            bodies.forEach(b => {
                if (b.kind !== 'planet') return;
                const isHi = b.isCurrent || b === hoveredBody || b.file === externalHoveredFile;
                const alpha = isHi ? 0.55 : (focusMode === b.trackKey ? 0.28 : 0.14);
                drawOrbitRing(b.parentStar.pos, b.orbitR, b.inclX, b.inclZ, [b.rgb[0], b.rgb[1], b.rgb[2], alpha]);
                if (isHi) {
                    drawOrbitRing(b.pos, b.radius * 1.95, 0.35, -0.2, [1.0, 0.82, 0.18, 0.88]);
                }
            });

            // Pass 3: Solid 3D Celestial Spheres
            gl.disable(gl.BLEND);
            gl.depthMask(true);
            gl.useProgram(sphereProg);
            gl.bindBuffer(gl.ARRAY_BUFFER, sphereVbo);
            gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, sphereIbo);
            gl.enableVertexAttribArray(locSphere.pos);
            gl.vertexAttribPointer(locSphere.pos, 3, gl.FLOAT, false, 0, 0);
            gl.uniformMatrix4fv(locSphere.vp, false, vpMat);
            gl.uniform1f(locSphere.time, shaderTime);
            gl.uniform3f(locSphere.camPos, eye[0], eye[1], eye[2]);

            bodies.forEach(b => {
                const isHi = b === hoveredBody || (b.file && b.file === externalHoveredFile);
                const scale = isHi ? 1.24 : 1.0;
                const kindCode = b.kind === 'sun'
                    ? 0.0
                    : (b.kind === 'star' ? 1.0 : ((b.isCurrent || isHi) ? 3.0 : 2.0));
                const pPos = b.kind === 'planet' ? b.parentStar.pos : centralSun.pos;

                gl.uniform3f(locSphere.center, b.pos[0], b.pos[1], b.pos[2]);
                gl.uniform1f(locSphere.radius, b.radius * scale);
                gl.uniform3f(locSphere.color, b.rgb[0], b.rgb[1], b.rgb[2]);
                gl.uniform1f(locSphere.kind, kindCode);
                gl.uniform3f(locSphere.parentPos, pPos[0], pPos[1], pPos[2]);
                gl.drawElements(gl.TRIANGLES, sphereIndexCount, gl.UNSIGNED_SHORT, 0);
            });

            // Pass 4: Additive Solar & Stellar Coronas
            gl.enable(gl.BLEND);
            gl.blendFunc(gl.SRC_ALPHA, gl.ONE);
            gl.depthMask(false);
            gl.useProgram(glowProg);
            gl.bindBuffer(gl.ARRAY_BUFFER, quadVbo);
            gl.enableVertexAttribArray(locGlow.quad);
            gl.vertexAttribPointer(locGlow.quad, 2, gl.FLOAT, false, 0, 0);
            gl.uniformMatrix4fv(locGlow.vp, false, vpMat);
            gl.uniform3f(locGlow.camRight, camRight[0], camRight[1], camRight[2]);
            gl.uniform3f(locGlow.camUp, camUp[0], camUp[1], camUp[2]);

            bodies.forEach(b => {
                const isHi = b === hoveredBody || (b.file && b.file === externalHoveredFile);
                if (b.kind === 'sun') {
                    const pulse = 1.0 + 0.05 * Math.sin(shaderTime * 2.4);
                    gl.uniform3f(locGlow.center, 0, 0, 0);
                    gl.uniform1f(locGlow.size, b.radius * 3.5 * pulse);
                    gl.uniform3f(locGlow.color, 1.0, 0.72, 0.08);
                    gl.uniform1f(locGlow.intensity, 0.95);
                    gl.drawArrays(gl.TRIANGLES, 0, 6);
                } else if (b.kind === 'star') {
                    gl.uniform3f(locGlow.center, b.pos[0], b.pos[1], b.pos[2]);
                    gl.uniform1f(locGlow.size, b.radius * (isHi ? 3.4 : 2.7));
                    gl.uniform3f(locGlow.color, b.rgb[0], b.rgb[1], b.rgb[2]);
                    gl.uniform1f(locGlow.intensity, isHi ? 0.95 : 0.75);
                    gl.drawArrays(gl.TRIANGLES, 0, 6);
                } else if (b.isCurrent || isHi) {
                    gl.uniform3f(locGlow.center, b.pos[0], b.pos[1], b.pos[2]);
                    gl.uniform1f(locGlow.size, b.radius * 3.0);
                    gl.uniform3f(locGlow.color, isHi ? 1.0 : b.rgb[0], isHi ? 0.85 : b.rgb[1], isHi ? 0.25 : b.rgb[2]);
                    gl.uniform1f(locGlow.intensity, 0.72);
                    gl.drawArrays(gl.TRIANGLES, 0, 6);
                }
            });
            gl.depthMask(true);

            // Pass 5: Project 3D Coordinates to Floating Interactive DOM Pins
            screenProjections = [];
            bodies.forEach(b => {
                const proj = projectWorld(b.pos, vpMat, viewW, viewH);
                screenProjections.push({ body: b, proj: proj });

                const isHi = b === hoveredBody || (b.file && b.file === externalHoveredFile);
                b.pinEl.classList.toggle('is-hovered', isHi);

                if (!proj.visible) {
                    b.pinEl.style.opacity = '0';
                    b.pinEl.style.transform = 'translate3d(-9999px, -9999px, 0)';
                    return;
                }

                // Declutter distant planet badges when viewing from afar unless focused/current/hovered
                let opacity = 1;
                if (b.kind === 'planet' && !b.isCurrent && !isHi) {
                    if (focusMode !== 'sun' && focusMode !== b.trackKey) {
                        opacity = 0.18;
                    } else if (viewW < 620 && focusMode === 'sun') {
                        opacity = 0;
                    } else {
                        opacity = 0.82;
                    }
                }
                const yOffset = Math.max(10, (b.radius * 370) / Math.max(2.5, proj.cw));
                b.pinEl.style.opacity = String(opacity);
                b.pinEl.style.pointerEvents = opacity < 0.1 ? 'none' : 'auto';
                b.pinEl.style.transform = `translate3d(${proj.x.toFixed(1)}px, ${(proj.y - yOffset).toFixed(1)}px, 0)`;
            });

            updateHudBar(false);
        }

        requestAnimationFrame(renderFrame);
    }

    /* =========================================================================
       BILINGUAL PODCAST PLAYER CONTROLLER
       ========================================================================= */
    function initPodcastController() {
        const card = document.getElementById('atlas-podcast-player');
        const audio = document.getElementById('atlas-pod-audio');
        if (!card || !audio) return;

        const orb = document.getElementById('atlas-pod-orb');
        const svgBox = document.getElementById('atlas-pod-svg');
        const flagChip = document.getElementById('atlas-pod-flag');
        const kickerEl = document.getElementById('atlas-pod-kicker');
        const editionBtn = document.getElementById('atlas-pod-edition');
        const titleEl = document.getElementById('atlas-pod-title');
        const descEl = document.getElementById('atlas-pod-desc');
        const dlBtn = document.getElementById('atlas-pod-dl');
        const dlText = document.getElementById('atlas-pod-dl-text');
        const playBtn = document.getElementById('atlas-pod-play');
        const playIcon = document.getElementById('atlas-pod-play-icon');
        const backBtn = document.getElementById('atlas-pod-back');
        const fwdBtn = document.getElementById('atlas-pod-fwd');
        const curEl = document.getElementById('atlas-pod-cur');
        const durEl = document.getElementById('atlas-pod-dur');
        const seekInput = document.getElementById('atlas-pod-seek');
        const wfBars = Array.from(document.querySelectorAll('#atlas-pod-waveform .pod-wf-bar'));
        const speedBtn = document.getElementById('atlas-pod-speed');
        const muteBtn = document.getElementById('atlas-pod-mute');

        const SPEEDS = [1, 1.25, 1.5, 1.75, 2];
        let speedIdx = 0;
        let activeTrackLang = null;
        let activeVersion = 'public'; // 'public' par défaut, 'long' pour la synthèse complète
        let isScrubbing = false;

        const verPublicBtn = document.getElementById('atlas-pod-ver-public');
        const verLongBtn = document.getElementById('atlas-pod-ver-long');

        function renderPlayIcon(playing) {
            card.classList.toggle('is-playing', playing);
            const cfg = PODCAST_CONFIG[activeTrackLang || 'fr'];
            playBtn.setAttribute('aria-label', playing ? cfg.pauseAria : cfg.playAria);
            playIcon.innerHTML = playing
                ? '<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>'
                : '<polygon points="6,4 20,12 6,20"/>';
        }

        function paintWaveform(ratio) {
            const clamped = Math.max(0, Math.min(1, ratio || 0));
            const activeBars = Math.round(clamped * wfBars.length);
            for (let i = 0; i < wfBars.length; i++) {
                wfBars[i].classList.toggle('is-played', i < activeBars);
            }
        }

        function syncTrack(lang, version, forceReload = false) {
            const normalizedLang = lang === 'en' ? 'en' : 'fr';
            const normalizedVer = version === 'long' ? 'long' : 'public';
            if (!forceReload && normalizedLang === activeTrackLang && normalizedVer === activeVersion) return;

            const wasPlaying = !audio.paused;
            activeTrackLang = normalizedLang;
            activeVersion = normalizedVer;

            const langCfg = PODCAST_CONFIG[normalizedLang];
            const varCfg = langCfg.variants[normalizedVer];

            card.classList.toggle('is-en', normalizedLang === 'en');
            svgBox.innerHTML = langCfg.svgArtwork;
            flagChip.textContent = `${langCfg.flag} ${langCfg.code}`;
            kickerEl.textContent = `🎧 ${varCfg.kicker}`;
            editionBtn.textContent = `${langCfg.flag} ${langCfg.edition}`;
            titleEl.innerHTML = varCfg.title;
            descEl.textContent = varCfg.desc;

            if (verPublicBtn) verPublicBtn.classList.toggle('is-active', normalizedVer === 'public');
            if (verLongBtn) verLongBtn.classList.toggle('is-active', normalizedVer === 'long');

            dlBtn.href = varCfg.src;
            dlBtn.setAttribute('download', varCfg.filename);
            dlText.textContent = varCfg.dlLabel;

            audio.pause();
            audio.src = varCfg.src;
            audio.playbackRate = SPEEDS[speedIdx];
            audio.load();

            curEl.textContent = '00:00';
            durEl.textContent = '--:--';
            seekInput.value = '0';
            paintWaveform(0);
            renderPlayIcon(false);

            if (wasPlaying) {
                audio.play().catch(() => {});
            }
        }

        function applyLanguage(lang) {
            syncTrack(lang, activeVersion);
        }

        if (verPublicBtn) verPublicBtn.addEventListener('click', () => syncTrack(activeTrackLang || detectActiveLang(), 'public'));
        if (verLongBtn) verLongBtn.addEventListener('click', () => syncTrack(activeTrackLang || detectActiveLang(), 'long'));

        function togglePlay() {
            if (audio.paused) {
                audio.play().catch(() => {});
            } else {
                audio.pause();
            }
        }

        playBtn.addEventListener('click', togglePlay);
        orb.addEventListener('click', togglePlay);

        backBtn.addEventListener('click', () => {
            if (Number.isFinite(audio.duration)) {
                audio.currentTime = Math.max(0, audio.currentTime - 15);
            }
        });

        fwdBtn.addEventListener('click', () => {
            if (Number.isFinite(audio.duration)) {
                audio.currentTime = Math.min(audio.duration, audio.currentTime + 15);
            }
        });

        speedBtn.addEventListener('click', () => {
            speedIdx = (speedIdx + 1) % SPEEDS.length;
            audio.playbackRate = SPEEDS[speedIdx];
            speedBtn.textContent = `${SPEEDS[speedIdx]}×`;
        });

        muteBtn.addEventListener('click', () => {
            audio.muted = !audio.muted;
            muteBtn.textContent = audio.muted ? '🔇' : '🔊';
        });

        editionBtn.addEventListener('click', () => {
            const nextLang = activeTrackLang === 'fr' ? 'en' : 'fr';
            if (typeof window.setLang === 'function') {
                window.setLang(nextLang);
            } else {
                applyLanguage(nextLang);
            }
        });

        seekInput.addEventListener('input', () => {
            isScrubbing = true;
            const ratio = Number(seekInput.value) / 1000;
            paintWaveform(ratio);
            if (Number.isFinite(audio.duration)) {
                curEl.textContent = formatAudioTime(ratio * audio.duration);
            }
        });

        seekInput.addEventListener('change', () => {
            const ratio = Number(seekInput.value) / 1000;
            if (Number.isFinite(audio.duration)) {
                audio.currentTime = ratio * audio.duration;
            }
            isScrubbing = false;
        });

        audio.addEventListener('loadedmetadata', () => {
            durEl.textContent = formatAudioTime(audio.duration);
        });

        audio.addEventListener('timeupdate', () => {
            if (isScrubbing) return;
            curEl.textContent = formatAudioTime(audio.currentTime);
            if (Number.isFinite(audio.duration) && audio.duration > 0) {
                const ratio = audio.currentTime / audio.duration;
                seekInput.value = String(Math.round(ratio * 1000));
                paintWaveform(ratio);
            }
        });

        audio.addEventListener('play', () => renderPlayIcon(true));
        audio.addEventListener('pause', () => renderPlayIcon(false));
        audio.addEventListener('ended', () => {
            renderPlayIcon(false);
            paintWaveform(1);
        });

        const syncFromPage = () => applyLanguage(detectActiveLang());
        window.addEventListener('sun-lang-change', syncFromPage);

        const langObserver = new MutationObserver(syncFromPage);
        if (document.body) {
            langObserver.observe(document.body, { attributes: true, attributeFilter: ['class', 'lang', 'data-lang'] });
        }
        langObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['class', 'lang', 'data-lang'] });

        syncFromPage();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', injectCorpusAtlas);
    } else {
        injectCorpusAtlas();
    }
})();