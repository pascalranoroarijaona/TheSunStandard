# FICHE PROCESS INDUSTRIELLE — FP-04 : SOUS-ENSEMBLE THERMOHYDRAULIQUE (FEUILLE D'INDIUM PUR $100\,\mu\text{m}$, CUIVRE POREUX OFHC FRITTÉ & SERRAGE BELLEVILLE)

- **Document ID :** `LEM-THM-FP-04` (Gamme Métallurgie des Poudres, Interface Métallique Indium & Qualification C-SAM — Révision 1.0)
- **Produit Cible :** `LEMURIA BLADE-X TERRA REV 1.0` ($132\times$ Bare-Die $3\text{ nm}$ dissipant $5,0\text{ kW}$ dans un flux guidé d'ester polyol $68,0 \to 90,0\,^\circ\text{C}$ à $7,27\text{ L/min}$)
- **Partenaires d'Exécution Cibles (Grand Sydney / NSW) :** **ANFF-NSW (UNSW Kensington)** pour le conditionnement sous vide/réduction Indium & microscopie acoustique C-SAM, atelier de frittage sous hydrogène Cu OFHC & assemblage mécanique certifié **AS9100D**.
- **Verrous Physiques Couplés :**
  1. **Exergie ($\mathcal{O}_2$) & Fuites CMOS ($\mathcal{O}_3$) :** maintenir l'écart jonction-fluide **$\Delta T_{jf} \le 3,5\text{ K}$** ($T_{j,\max} = \mathbf{92,64\,^\circ\text{C}} < 95,0\,^\circ\text{C}$ pour un ester sortant à $90,0\,^\circ\text{C}$) afin de contenir le courant de fuite sous-seuil à $14,5\,\%$ tout en maximisant le rendement de Carnot ($20,65\,\%$).
  2. **Circularité *Ouroboros* ($\mathcal{C}_1$, `DFB-00`) :** **$0,0\text{ g}$ de graisse silicone, $0,0\text{ g}$ d'adhésif thermique époxy**. Démontage $100\,\%$ réversible au Palier 1 ($165,0\,^\circ\text{C}$) avec récupération de $99,8\,\%$ de l'indium liquide et réemploi direct ($99,9\,\%$) des $132$ dissipateurs en cuivre OFHC.

---

## 1. Géométrie Optimisée du Dissipateur en Mousse de Cuivre OFHC Fritté (`LEM-CU-OFHC-POR-01`)

Lors de l'audit CFD Darcy-Forchheimer (`thermal_cfd_blade.py`), un plot carré sous-dimensionné de $12 \times 12\text{ mm}$ à $68\,\%$ de porosité donnait une efficacité d'ailette de $37,4\,\%$ et laissait monter $T_{j,\max}$ à $97,2\,^\circ\text{C}$. En exploitant l'empreinte réelle du pas KiCad ($15,6 \times 26,5\text{ mm}$, Lot 5), la géométrie verrouillée est un **bloc rectangulaire monolithique bimatière Cuivre OFHC Grade C10100 ($99,99\,\%\text{ Cu}$, $\text{O}_2 < 5\text{ ppm}$)** :

| Paramètre Géométrique & Poreux | Valeur Nominale & Tolérance | Justification Thermohydraulique & Masse (`Lot 2 Lock`) |
| :--- | :---: | :--- |
| **Emprise Semelle Massive OFHC** | $14,50 \times 20,00 \times 1,00\text{ mm}$ ($\pm 0,05\text{ mm}$) | Étalement thermique optimal depuis le die $8 \times 8\text{ mm}$ ; laisse $1,1\text{ mm}$ d'isolement X |
| **Dôme Poreux Fritté sur Semelle** | $14,50 \times 20,00 \times 5,00\text{ mm}$ ($\pm 0,08\text{ mm}$) | Guidé sans jeu excessif sous le capot-collecteur interne en PEEK 450G |
| **Porosité Ouverte Interconnectée ($\varepsilon$)** | **$58,0 \pm 2,5\,\%$** ($\varnothing_{\text{pore}} \approx 520\,\mu\text{m}$) | Hausse la conductivité du squelette fritté à $k_{\text{eff}} \approx 132\text{ W/m}\cdot\text{K}$ ($\eta_{\text{fin}} = 40,9\,\%$) |
| **Surface Mouillée Active par Die** | **$91,6\text{ cm}^2\text{/die}$** ($1,21\text{ m}^2$ pour $132$ dies !) | Abaisse la résistance dissipateur-ester à **$R_{\text{sink-f}} = 0,0727\text{ K/W}$** ($h \approx 4\,925\text{ W/m}^2\text{K}$) |
| **Épaulement Micro-Rainuré Face Basse** | Poche centrale $8,60 \times 8,60 \times 0,025\text{ mm}$ | Confine latéralement la feuille d'indium de $8,5 \times 8,5\text{ mm}$ contre tout fluage (*pump-out*) |
| ** Planéité & Rugosité Face Contact Die** | Planéité $\le 5\,\mu\text{m}$ · $R_a \le 0,4\,\mu\text{m}$ + Flash Au/Ni | Empêche la diffusion lente $\text{CuIn}_2$ à $90\,^\circ\text{C}$ et facilite le drainage à $165\,^\circ\text{C}$ |
| **Masse Unitaire & Masse Totale Lame** | $8,06\text{ g/u} \implies 1\,063,3\text{ g}$ (+ brides $= \mathbf{1\,140,0\text{ g}}$) | Concordance exacte avec le bilan matière du Lot 2 ($1\,140,0\text{ g}$ réemployés à $99,9\,\%$) |

### Bilan Hydraulique Darcy-Forchheimer en Ester Polyol ($68,0 \to 90,0\,^\circ\text{C}$)
- **Débit nominal pour $5,00\text{ kW}$ ($\Delta T_{\text{fluide}} = 22,0\text{ K}$) :** $\dot{m} = 0,1109\text{ kg/s}$, soit **$7,27\text{ L/min}$** (vitesse superficielle de Darcy $u_D = 0,129\text{ m/s}$).
- **Perte de charge totale de la lame ($\Delta P_{\text{blade}}$) :** **$29,53\text{ kPa}$** à travers les $11$ rangées de mousse poreuse + **$4,20\text{ kPa}$** dans la paire de raccords *dry-break* Stäubli `SPT08`, soit **$\Delta P_{\text{tot}} = \mathbf{33,73\text{ kPa}}$ ($0,337\text{ bar}$)**.
- **Puissance mécanique de pompage requise ($\eta_{\text{pompe}} = 72\,\%$) :** seulement **$5,68\text{ W}_{\text{e}}$ pour évacuer $5\,000\text{ W}_{\text{th}}$** (ratio auxiliaire hydraulique de **$0,114\,\%$**, garantissant le $\text{PUE} \le 1,014$ de la Matrice Inversée !).

---

## 2. Physique & Fenêtre Mécanique de l'Interface Indium Pur $99,99\,\%$ ($100\,\mu\text{m} \to \text{BLT } 78\,\mu\text{m}$)

L'indium pur Grade 4N ($99,99\,\%$, $k_{\text{In}} = 81,8\text{ W/m}\cdot\text{K}$, malléabilité extrême $\sigma_y \approx 1,8\text{ MPa}$ à chaud) surpasse de $15\times$ à $20\times$ les pâtes thermiques silicones, à condition de maîtriser deux phénomènes physiques en atelier :
1. **Élimination de la peau d'oxyde natif ($\text{In}_2\text{O}_3$ de $4\text{–}8\text{ nm}$) :** un simple assemblage à l'air ambiant laisse une barrière d'oxyde rigide et piège des micro-poches de gaz. Le procédé `THM-04/07` combine un décapage doux préalable et un **cycle d'amorçage thermo-plastique sous vide/vapeur réductrice à $151,0\,^\circ\text{C}$** ($5,6\text{ K}$ *sous* le point de fusion $156,6\,^\circ\text{C}$ : ramollissement homologue $T/T_m = 0,987\text{ K/K}$ provoquant un fluage intime sans goutter !).
2. **Serrage élastique à force constante par rondelles ressorts Belleville Inox 17-7 PH (`380 ± 60 kPa`) :**
   - Sur un die nu de $8,0 \times 8,0\text{ mm}$ ($64\text{ mm}^2$), la pression cible de **$380\text{ kPa}$ ($55\text{ psi}$)** correspond à une force axiale exacte de **$F_{\text{clamp}} = \mathbf{24,3 \pm 3,8\text{ N/die}}$**.
   - **Pourquoi des rondelles Belleville et jamais un serrage rigide en butée ?** Lors des cycles $25 \leftrightarrow 93,5\,^\circ\text{C}$ et de la réduction d'épaisseur de la feuille d'indium ($100\,\mu\text{m} \to \text{BLT stabilisée } 78\,\mu\text{m}$, soit $\Delta z = -22\,\mu\text{m}$), une vis rigide perdrait $80\,\%$ de sa précharge, tandis qu'un couple excessif ($> 1,5\text{ MPa}$) fissurerait le silicium $3\text{ nm}$ ou extruderait l'indium hors de l'interface. La pile Belleville (course utile $350\,\mu\text{m}$, raideur plate autour de $70\,\%$ de déflexion) maintient la pression à $\pm 6\,\%$ pendant $10\text{ ans}$, verrouillant **$\theta_{jc} = \mathbf{0,0355\text{ K/W}}$** ($\theta_{ja} = 0,1082\text{ K/W}$, $\Delta T_{jf,\max} = \mathbf{3,12\text{ K}}$ en service réel !).

---

## 3. Gamme Opératoire d'Atelier Thermomécanique : Les 12 Postes (`THM-01` à `THM-12`)

### THM-01 · Frittage en Phase Solide sous Hydrogène des $132$ Dissipateurs Cu OFHC Poreux
- Moulage de poudre/fibres sphériques calibrées de cuivre OFHC C10100 ($180\text{–}250\,\mu\text{m}$) directement sur la semelle massive usinée ($14,5 \times 20,0 \times 1,0\text{ mm}$).
- Cycle de frittage réducteur au four continu sous atmosphère **$95\,\%\text{ N}_2 / 5\,\%\text{ H}_2$ (Forming Gas) à $960\,^\circ\text{C}$ pendant $45\text{ min}$** : formation de cols métallurgiques purs (*neck-sintering*) sans aucun liant résiduel ni oxyde cuivreux.
- Reprise CNC à sec de la face semelle (planéité $\le 5\,\mu\text{m}$, poche anti-extrusion $25\,\mu\text{m}$) + barrière flash **Nickel chimique $2,0\,\mu\text{m}$ / Or immersion $0,05\,\mu\text{m}$** uniquement sur le carré de contact $8,6 \times 8,6\text{ mm}$ (empêche la formation d'interométallique $\text{Cu}_{11}\text{In}_9$ collant sur $85\,000\text{ h}$, garantissant la séparation instantanée au Palier 1 *Ouroboros* à $165\,^\circ\text{C}$ !).

### THM-02 · Purge Ultrasonique Haute Pression & Test de Perméabilité des Pores
- Lavage par cavitations ultrasoniques multi-fréquences ($40 / 80 / 120\text{ kHz}$) dans eau DI + acide citrique $2\,\%$ ($45\,^\circ\text{C}$), suivi d'un soufflage azote haute pression à contre-courant : **zéro particule libre $> 5\,\mu\text{m}$** (critique pour ne jamais envoyer une poussière de cuivre conductrice dans le bain diélectrique $48\text{ V}$ !).
- Test aéraulique unitaire sur banc de perte de charge : perméabilité mesurée $K = 2,72 \times 10^{-9}\text{ m}^2 \pm 8\,\%$.

### THM-03 · Découpe Laser/Étampe & Désoxydation Douce des Préformes d'Indium Pur $99,99\,\%$
- Manipulation exclusivement sous boîte à gants azote sec ($\text{O}_2 < 50\text{ ppm}$, gants nitrile sans poudre ni silicone) de préformes laminées `Indium Corp 4N` ($8,50 \times 8,50\text{ mm}$, épaisseur $100 \pm 3\,\mu\text{m}$, masse $52,8\text{ mg/u}$, soit $6,97\text{ g}$ pour $132$ sites).
- Micro-décapage de la peau d'$\text{In}_2\text{O}_3$ juste avant pose (< $15\text{ min}$ *floor-life* à l'air) : trempage $20\text{ s}$ dans une solution aqueuse d'**acide citrique $5\,\%$ ou HCl ultra-dilué $1\,\%$ sans halogène organique**, double rinçage méthanol/isopropanol anhydre électronique et séchage jet $\text{N}_2$ pur.

### THM-04 · Pose de la Plaque Dorsale Raidisseuse Isolée (*Backplate* Face B)
- Pose au dos de la carte (`L10_BOT`) d'un treillis raidisseur ajouré en PEEK 450G / Inox 316L (isolé par film PEEK $150\,\mu\text{m}$) répartissant symétriquement l'effort de réaction des $132 \times 24,3\text{ N} = \mathbf{3\,208\text{ N}}$ ($\sim 327\text{ kgf}$ répartis sur toute la lame !) sans créer aucune flexion locale sur les billes Flip-Chip ni sur les MLCC `X8R`.

### THM-05 · Placement Robotisé *Pick & Place* des $132$ Préformes d'Indium & $132$ Dissipateurs Cu OFHC
- Dépose optique centrée ($\pm 40\,\mu\text{m}$) de chaque feuille d'indium $8,5 \times 8,5\text{ mm}$ sur le dos miroir nettoyé plasma $\text{Ar/H}_2$ de chaque die nu $3\text{ nm}$.
- Pose verticale guidée par goupilles de centrage PEEK des $132$ dissipateurs rectangulaires Cu OFHC ($14,5 \times 20,0\text{ mm}$) sans aucun mouvement de rotation ni cisaillement latéral.

### THM-06 · Assemblage des Brides Traversantes & Serrage Calibré des Piles Ressorts Belleville
- Chaque pontet de maintien (1 pontet PEEK/Inox A4 par paire de dies, soit $66$ pontets bimétalliques à palonnier auto-alignant et $132$ piles de rondelles ressort **Belleville Inox 17-7 PH** empilées en série-parallèle + rondelles frein mécaniques **Nord-Lock Inox A4**, **zéro frein-filet liquide**) est vissé par visseuse électrique asservie angle + couple :
  - Approche en croix à $30\,\%$ de charge, puis serrage final à **écrasement contrôlé $\Delta s = 240 \pm 15\,\mu\text{m}$** (couple typique $0,38 \pm 0,02\text{ N}\cdot\text{m}$ sur filetage M2.5 roulé sec argenté/MoS2 propre), délivrant exactement **$24,0\text{–}24,6\text{ N/die}$ ($380\text{ kPa}$)**.

### THM-07 · Cycle de Diffusion Thermo-Plastique sous Vide (*Solid-State Vacuum Diffusion Wetting* à $151,0\,^\circ\text{C}$)
- La lame équipée est introduite dans une étuve sous vide ($10\text{ mbar}$ après 3 purges $\text{N}_2$ + trace réductrice $0,3\,\%$ vapeur d'acide formique $\text{HCOOH}$) et portée à **$151,0 \pm 1,5\,^\circ\text{C}$ pendant $25\text{ min}$** :
  - À $151,0\,^\circ\text{C}$ ($5,6\text{ K}$ **sous** le point de fusion $156,6\,^\circ\text{C}$ de l'indium !), l'indium reste à l'état solide mais entre en fluage superplastique ($T/T_m = 0,987$), expulsant sous vide $99\,\%$ des micro-aspérités gazeuses pour mouiller intimement le silicium et le flash $\text{Au/Ni}$ du dissipateur ($100\,\mu\text{m} \to \text{BLT } 78 \pm 4\,\mu\text{m}$) **sans jamais couler hors de l'épaulement de $25\,\mu\text{m}$**.

### THM-08 · Contrôle Non Destructif par Microscopie Acoustique à Balayage (**C-SAM 100 MHz**)
- Inspection par sonde ultrasonore focalisée $100\text{ MHz}$ à travers la semelle ou le dos local (ou thermographie active impulsionnelle *Flash-Thermography* IR haute cadence sur les $132$ sites) :
  - **Critère d'acceptation AS9100D (Panneau 3) :** taux global de cavités non mouillées (**Total Voiding**) **$\le 3,0\,\%$**, et plus grosse cavité contiguë unique **$\le 1,5\,\%$** (garantissant $T_{j,\max} \le 94,25\,^\circ\text{C} < 95,0\,^\circ\text{C}$ en rangée supérieure `R11`).
  - Tout site dépassant $3,0\,\%$ est repris individuellement à froid en $3\text{ min}$ par simple dévissage de son pontet Belleville (avantage majeur du montage sans colle !).

### THM-09 · Re-Vérification Dynamométrique Post-Fluage Initial
- Contrôle par jauge optique laser de la hauteur libre des $132$ piles Belleville après stabilisation de la BLT à $78\,\mu\text{m}$ : vérification que la force résiduelle est comprise dans la fenêtre verte **$[20,5\text{ N} .. 28,0\text{ N}]$ ($320\text{–}440\text{ kPa}$)**.

### THM-10 · Fermeture du Capot-Collecteur Guidé en PEEK 450G (`LEM-PEEK-MANIFOLD-R1`)
- Pose du capot supérieur usiné CNC en **Victrex PEEK 450G non chargé ($T_{\max} = 250\,^\circ\text{C}$, $0\text{ ppm}$ halogène)** muni de ses 11 déflecteurs d'entrée/sortie et de ses nervures inter-colonnes qui canalisent $100\,\%$ du débit d'ester ($7,27\text{ L/min}$) à travers les pores de $5,0\text{ mm}$ de hauteur sans *by-pass* au-dessus des dissipateurs (uniformité de débit transversal mesurée à **$\pm 4,2\,\%$** entre colonnes centrales `C6/C7` et colonnes de rive `C1/C12`, limitant l'écart transversal de température en rangée haute `R11` à **$0,93\text{ K}$** : $91,7\,^\circ\text{C}$ au centre vs $92,64\,^\circ\text{C}$ en rive !).

### THM-11 · Rinçage en Boucle Fermée d'Ester Polyol Chaud Filtré $1\,\mu\text{m}$ Absolue
- Connexion des raccords Stäubli `SPT08` à un banc de flush d'ester synthétique polyol déshydraté ($< 50\text{ ppm }\text{H}_2\text{O}$) à $80\,^\circ\text{C}$ sous $12\text{ L/min}$ ($1,65\times$ le débit nominal) à travers un filtre absolu $\beta_{1\,\mu\text{m}} > 5\,000$ pendant $10\text{ min}$, avec comptage laser de particules en ligne (classe de propreté fluide **ISO 4406 $\le 14/12/9$**).

### THM-12 · Signature Thermohydraulique Cold-Flow ($\Delta P$ @ $7,27\text{ L/min}$) & Transfert vers Banc FAT
- Mesure de la courbe caractéristique $\Delta P(Q)$ à $80\,^\circ\text{C}$ : à $Q = 7,27\text{ L/min}$, la perte de charge doit se situer dans la fenêtre **$33,7 \pm 2,5\text{ kPa}$** (une valeur $> 38\text{ kPa}$ signale une obstruction de canal ; une valeur $< 28\text{ kPa}$ signale un défaut d'appui du capot PEEK générant un *by-pass* hydraulique).
- Enregistrement de la courbe dans le passeport UID de la lame et transfert vers l'assemblage final *Blind-Mate* & Recette Usine FAT $5,0\text{ kW} / 90\,^\circ\text{C}$ (`FP-05`, Lot 8).
