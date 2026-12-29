# FICHE PROCESS INDUSTRIELLE — FP-01 : FABRICATION DU PCB NU 10 COUCHES (`LEMURIA BLADE-X REV 1.0`)

- **Document ID :** `LEM-FAB-FP-01` (Gamme Fondeur PCB Nu / CAM Shop-Floor Traveler — Révision 1.0)
- **Référence Carte :** `BLADE-X-TERRA-10L-P95` ($220,00 \times 480,00 \times 2,400\text{ mm}$, Tolérance contour $\pm 0,10\text{ mm}$, Épaisseur $\pm 0,18\text{ mm}$)
- **Classe de Fiabilité :** **IPC-6012F Classe 3** (Haute fiabilité thermique continue $90\,^\circ\text{C}$, cible $85\,000\text{ h}$) + **Verrou Ouroboros $\mathcal{C}_1$ (`LEM-SPEC-DFB-00`)**
- **Système Résine / Verre :** Stratifié multifonctionnel **Isola P95 Sans Halogène** (ou équivalent qualifié `IPC-4101E /133` : $T_g \ge 210\,^\circ\text{C}$ DSC, $T_d \ge 390\,^\circ\text{C}$ TGA $5\,\%$, $T_{288} > 60\text{ min}$, $\text{Br} < 600\text{ ppm}$, $\text{Cl} < 600\text{ ppm}$, $\text{Br+Cl} < 900\text{ ppm}$)
- **Poids de Cuivre :** $10$ couches conductrices symétriques ($910\,\mu\text{m}$ Cu cumulé : $4\times 4\text{ oz}$ plans internes puissance `L4–L7`, $4\times 2\text{ oz}$ `L1/L2/L9/L10`, $2\times 1\text{ oz}$ `L3/L8`)
- **Finition de Surface :** **ENEPIG** (`IPC-4556`) — Nickel chimique moyen phosphore + Palladium chimique + Or par immersion (compatible *GlyCat* sans cyanure)

---

## 1. Spécification Couche par Couche du Stackup Symétrique Miroir (21 Strates — $2\,400,0\,\mu\text{m}$)

L'axe neutre mécanique est verrouillé à **$Z_{\text{neutre}} = 1\,200,0\,\mu\text{m}$** au centre exact du préimprégné `PP_5_6` ($\sum_{\text{haut}} = 1\,087,0\,\mu\text{m} \equiv \sum_{\text{bas}} = 1\,087,0\,\mu\text{m}$). Toute modification d'empilement par le bureau CAM du fondeur sans approbation écrite est interdite.

| Strate | Nom Gerber / ODB++ | Nature & Tissu Verre | Cuivre Fini | Épaisseur ($\mu\text{m}$) | $\varepsilon_r$ ($1\text{ GHz}$) | Taux Cu Cible | Rôle Fonctionnel & Règles CAM Critiques |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **00** | `SM_TOP` | Vernis Taiyo PSR-4000 GP01 HF | — | $22,0$ | $3,60$ | — | Sans halogène ($<150\text{ ppm}$), ouvertures NSMD $\varnothing +50\,\mu\text{m}$ sur pads Flip-Chip |
| **01** | **`L1_TOP`** | Feuille ED $1\text{ oz}$ + Plating $\to 2\text{ oz}$ | **$2\text{ oz}$** | **$70,0$** | — | $68\,\%$ | $132\times$ sites Bare-Die $3\text{ nm}$ (pas $400\,\mu\text{m}$), $16\times$ cellules GaN `EPC2053`, patins Barklip $48\text{ V}$ |
| **02** | `PP_1_2` | Prepreg Isola P95 ($2\times 1080$, RC $65\,\%$) | — | $130,0$ | $3,78$ | — | Diélectrique Microstrip $50\,\Omega$ ($W = 196\,\mu\text{m} \to 50,7\,\Omega$) |
| **03** | **`L2_GND1`** | Âme Core23 face sup. (HTE Cu) | **$2\text{ oz}$** | **$70,0$** | — | $88\,\%$ | Plan de référence RF continu + blindage boucles de commutation GaN ($< 0,4\text{ nH}$) |
| **04** | `CORE_2_3` | Noyau rigide Isola P95 ($0,150\text{ mm}$) | — | $150,0$ | $3,92$ | — | Barrière rigide supérieure ($T_g = 210\,^\circ\text{C}$, $\text{CTE}_z = 38\text{ ppm/K}$) |
| **05** | **`L3_SIG1`** | Âme Core23 face inf. (HTE Cu) | **$1\text{ oz}$** | **$35,0$** | — | $52\,\%$ | Stripline $50\,\Omega$ ($W = 108\,\mu\text{m}$) & Diff. $96\text{–}100\,\Omega$ ($W/S = 90/220\,\mu\text{m}$) SPI/Clk + Kelvin |
| **06** | `PP_3_4` | Prepreg Isola P95 ($2\times 2116$ HR $60\,\%$) | — | $150,0$ | $3,84$ | — | **Haute teneur en résine** obligatoire pour combler les gravures de $140\,\mu\text{m}$ de `L4` |
| **07** | **`L4_PWR1`** | Âme lourde Core45 sup. (VLP Cu) | **$4\text{ oz}$** | **$140,0$** | — | $84\,\%$ | **Escalier Série Domaines PAIRS** ($D_0 \to D_2 \dots D_{32}$, $521,6\text{ A}$) + Bus primaire $+48\text{ V}$ Nord |
| **08** | `CORE_4_5` | Noyau rigide Isola P95 ($0,180\text{ mm}$) | — | $180,0$ | $3,95$ | — | Isolation haute rigidité diélectrique ($> 3,2\text{ kV}$) entre domaines et retour puissance |
| **09** | **`L5_PWR2`** | Âme lourde Core45 inf. (VLP Cu) | **$4\text{ oz}$** | **$140,0$** | — | $86\,\%$ | Plan massif `GND_PWR` & `VHASH_RET` (couplé magnétiquement à `L6` pour annuler $L_{\text{bus}}$) |
| **10** | `PP_5_6` | Prepreg central ($2\times 2116 + 1\times 1080$) | — | **$226,0$** | $3,86$ | — | **PLAN DE SYMÉTRIE MIROIR ($Z = 1\,200,0\,\mu\text{m}$)** — assemblage des sous-noyaux |
| **11** | **`L6_PWR3`** | Âme lourde Core67 sup. (VLP Cu) | **$4\text{ oz}$** | **$140,0$** | — | $86\,\%$ | Plan massif `VHASH_9V4` ($9,41\text{ V}$ sommation des $16$ phases Buck GaN, $521,6\text{ A}$) |
| **12** | `CORE_6_7` | Noyau rigide Isola P95 ($0,180\text{ mm}$) | — | $180,0$ | $3,95$ | — | Miroir exact de `CORE_4_5` |
| **13** | **`L7_PWR4`** | Âme lourde Core67 inf. (VLP Cu) | **$4\text{ oz}$** | **$140,0$** | — | $84\,\%$ | **Escalier Série Domaines IMPAIRS** ($D_1 \to D_3 \dots D_{33}$, $521,6\text{ A}$) + Bus primaire $+48\text{ V}$ Sud |
| **14** | `PP_7_8` | Prepreg Isola P95 ($2\times 2116$ HR $60\,\%$) | — | $150,0$ | $3,84$ | — | Miroir exact de `PP_3_4` (encapsulation sans bulle des gravures $4\text{ oz}$ de `L7`) |
| **15** | **`L8_SIG2`** | Âme Core89 sup. (HTE Cu) | **$1\text{ oz}$** | **$35,0$** | — | $52\,\%$ | $16\times$ commandes PWM GaN, PMBus, sondes PT1000 ester, boucle `STRATUM_KILL_N` |
| **16** | `CORE_8_9` | Noyau rigide Isola P95 ($0,150\text{ mm}$) | — | $150,0$ | $3,92$ | — | Miroir exact de `CORE_2_3` |
| **17** | **`L9_GND2`** | Âme Core89 inf. (HTE Cu) | **$2\text{ oz}$** | **$70,0$** | — | $88\,\%$ | Plan de masse continu face B + drainage thermique condensateurs (Miroir `L2`) |
| **18** | `PP_9_10` | Prepreg Isola P95 ($2\times 1080$, RC $65\,\%$) | — | $130,0$ | $3,78$ | — | Miroir exact de `PP_1_2` |
| **19** | **`L10_BOT`** | Feuille ED $1\text{ oz}$ + Plating $\to 2\text{ oz}$ | **$2\text{ oz}$** | **$70,0$** | — | $68\,\%$ | Banque MLCC `X8R` + Tantale Polymère $150\,^\circ\text{C}$, inductances planaires, FPGA Lattice |
| **20** | `SM_BOT` | Vernis Taiyo PSR-4000 GP01 HF | — | $22,0$ | $3,60$ | — | Sans halogène + marquage QR/DataMatrix gravé laser dans fenêtre cuivre (zéro encre) |

---

## 2. Résultats de Vérification Physique pré-CAM (`stackup_10l_solver.py`)

- **Perte Ohmique Globale à $521,6\text{ A}$ ($T_{\text{Cu}} = 95,0\,^\circ\text{C}$) :** résistance totale de boucle $R_{\text{loop}} = \mathbf{0,1432\text{ m}\Omega} \implies$ chute de tension totale $\Delta V_{\text{IR}} = \mathbf{74,7\text{ mV}}$ (**$0,794\,\%$** du rail $9,41\text{ V}$), dissipant seulement **$38,96\text{ W}$** sur les $5\,000\text{ W}$ de la lame.
- **Matrice de Vias Puissance (Correction critique du solveur) :** une densité de $64\text{ vias/domaine}$ échaufferait les fûts de $+46,2\text{ K}$. La règle CAM impose donc **$\mathbf{144\text{ vias puissance PTH/VIPPO}}$ par domaine série** ($36\text{ vias/die}$ en matrice $6 \times 6$, perçage $\varnothing 0,35\text{ mm}$, cuivre fût $\ge 35\,\mu\text{m}$ Classe 3), ramenant le courant à **$3,62\text{ A/via}$** et l'échauffement local immergé à **$\Delta T_{\text{via}} = \mathbf{7,32\text{ K}} < 10,0\text{ K}$**.
- **Gauchissement Thermomécanique (CLT Bow & Twist sur diagonale $528\text{ mm}$) :** flèche nominale **$0,000\,\%$** (miroir mathématique), et **$0,008\,\%$ à $0,12\,\%$** sous tolérance d'écart cuivre $\le 3\,\%$ entre `L1` et `L10` (strictement inférieur au plafond **$< 0,45\,\%$** requis pour glisser librement dans les rails PEEK du `POD-125`).
- **Dilatation Z-Axis ($25 \to 245\,^\circ\text{C}$ refusion `SN100C`) :** **$\mathbf{0,996\,\%}$** (norme IPC-6012 Classe 3 $< 2,5\,\%$), protégeant les fûts de vias contre toute fissuration en tonneau (*barrel cracking*).

---

## 3. Gamme Opératoire d'Atelier Fondeur : Les 16 Étapes Séquentielles de Fabrication

### OP-01 · Audit CAM, Compensation d'Undercut $4\text{ oz}$ & Copper Thieving
1. **Compensation trapézoïdale du cuivre lourd (`L4`, `L5`, `L6`, `L7` à $140\,\mu\text{m}$) :** avec un facteur de gravure chimique acide/ammoniacal $EF = 3,2$, le sous-cavage latéral (*undercut*) atteint $43,8\,\mu\text{m}$ par flanc. Le bureau CAM applique un engraissement automatique (**$+57\,\mu\text{m}$** sur toutes les largeurs de pistes/polygones $4\text{ oz}$). Isolement minimal fini entre marches de domaines adjacentes : **$275\,\mu\text{m}$** en pied de piste ($220\,\mu\text{m}$ en crête).
2. **Équilibrage surfacique (*Copper Thieving*) :** ajout de pastilles flottantes non connectées (carrés $1,2 \times 1,2\text{ mm}$ espacés de $0,8\text{ mm}$, à $> 1,5\text{ mm}$ des lignes haute vitesse) sur les marges mécaniques de `L1`, `L3`, `L8` et `L10` pour maintenir l'écart de densité de cuivre $|\phi_{\text{L1}} - \phi_{\text{L10}}| \le \mathbf{3,0\,\%}$ et éviter toute famine de résine locale.
3. **Zéro sérigraphie encre (*Zero-Silkscreen*) :** conversion de tous les repères topologiques (`U001..U132`, polarités, numéro de série) en ouvertures vernis/gravure cuivre conformément à `DFB-00`.

### OP-02 · Découpe, Étuvage de Stabilisation & Préparation des 4 Âmes Internes (`Cores`)
- Découpe en panneaux de production $457 \times 610\text{ mm}$ ($18 \times 24\text{ in}$, logeant **2 lames** $220 \times 480\text{ mm}$ + coupons IPC-2221 Classe 3 et mires rayons X).
- Approvisionnement : `CORE_2_3` et `CORE_8_9` ($0,150\text{ mm}$, $2\text{ oz} / 1\text{ oz}$ HTE) ; `CORE_4_5` et `CORE_6_7` ($0,180\text{ mm}$, **$4\text{ oz} / 4\text{ oz}$ Very-Low-Profile VLP** pour réduire les pertes par effet de peau et favoriser le fluage résine).
- Étuvage de relaxation des contraintes : **$150\,^\circ\text{C}$ pendant $4\text{ h}$** avant imagerie.

### OP-03 · Imagerie Directe Laser (LDI) des Couches Internes (`L2` à `L9`)
- Laminage film sec photosensible haute adhérence ($50\,\mu\text{m}$ sur les âmes $4\text{ oz}$ pour épouser la rugosité, $25\,\mu\text{m}$ sur $1\text{–}2\text{ oz}$).
- Insolation **LDI ($\lambda = 405\text{ nm}$)** avec recalage optique individuel sur 4 mires par panneau (précision d'alignement couche-à-couche $\le \pm 18\,\mu\text{m}$).

### OP-04 · Gravure Chimique Différentielle (Double Passe sur $4\text{ oz}$) & Stripping
- Ligne de gravure au chlorure cuivrique ($\text{CuCl}_2 / \text{HCl}$ régénéré en boucle fermée, température $50 \pm 2\,^\circ\text{C}$, pression buses asymétrique haut/bas $2,4 / 2,0\text{ bar}$) pour `L4–L7`.
- Décapage alcalin du film sec, rinçage eau DI ($> 15\text{ M}\Omega\cdot\text{cm}$).

### OP-05 · Inspection Optique Automatisée Interne (AOI) & Vérification Profilométrique 3D
- Scan AOI $100\,\%$ sur les 8 faces internes : **aucune réparation par fil ou soudure autorisée en Classe 3**. Réduction locale de largeur piste tolérée $\le 15\,\%$ (contre $20\,\%$ en Classe 2).
- Mesure par profilomètre laser de la largeur en pied et en tête des marches d'escalier $4\text{ oz}$ sur 5 zones par panneau.

### OP-06 · Traitement d'Adhérence Organométallique Sans Halogène (Alternative *Brown Oxide*)
- Passage en ligne horizontale de micro-rugosification organométallique sans chlore ni brome (procédé type *Atotech BondFilm* ou *MacDermid Alpha MultiBond*, rugosité uniforme $R_z \approx 1,2\text{–}1,6\,\mu\text{m}$) créant une liaison covalente organo-cuivre résistante aux chocs thermiques à $245\,^\circ\text{C}$ et à l'hydrolyse à $90\,^\circ\text{C}$.
- Étuvage de déshydratation immédiat avant empilage : **$125\,^\circ\text{C}$ pendant $45\text{ min}$** (humidité résiduelle $< 0,08\,\%$).

### OP-07 · Empilage Salle Blanche (*Lay-Up* Pin-Lam) & Cycle de Pressage sous Vide ($165\text{ min}$)
- Empilage en salle blanche ISO 7 avec feuilles externes cuivre ED $1\text{ oz}$ ($35\,\mu\text{m}$ de base sur `L1` et `L10`, qui monteront à $70\,\mu\text{m}$ après cuivrage électrolytique) et préimprégnés Isola P95 stockés à $20\,^\circ\text{C} / < 30\,\%\text{ HR}$.
- Soudure par induction/rivetage 6 broches pour bloquer tout glissement latéral.
- **Cycle de Presse sous Vide Automatisé (`pcb_10l_lamination_cycle.csv`) :**
  1. **Tirage au vide profond ($15\text{ mbar}$)** pendant $15\text{ min}$ à froid, maintenu jusqu'à $t = 115\text{ min}$.
  2. **Palier « Kiss Pressure » ($8,0\text{ bar}$)** de $30\,^\circ\text{C}$ à $115\,^\circ\text{C}$ (rampe $2,8\,^\circ\text{C/min}$) : liquéfie la résine P95 et remplit par capillarité les canyons de $140\,\mu\text{m}$ des couches `L4` et `L7` sans piéger aucune micro-bulle de gaz.
  3. **Plein Pressage ($26,0\text{ bar}$) & Polymérisation Haute-$T_g$ :** montée à **$195,0 \pm 2,0\,^\circ\text{C}$** et maintien isotherme pendant **$75\text{ min}$** pour atteindre un taux de réticulation $> 98\,\%$ ($T_g \ge 210\,^\circ\text{C}$).
  4. **Refroidissement lent sous presse ($12,0\text{ bar}$, $-2,5\,^\circ\text{C/min}$ jusqu'à $< 45\,^\circ\text{C}$)** pour figer la symétrie sans contrainte résiduelle.

### OP-08 · Radiographie X des Mires Internes & Perçage CNC Haute Précision (VIPPO + PTH)
- Repérage X-Ray des cibles internes `L2..L9` et calcul du facteur d'échelle isotrope du panneau.
- Perçage sur broches pneumatiques $160\,000\text{ tr/min}$ avec plaques d'entrée aluminium et martyre phénolique sans halogène (empilement de **1 seul panneau** par broche vu l'épaisseur $2,40\text{ mm}$ et les $910\,\mu\text{m}$ de cuivre !) :
  - **Vias VIPPO sous pads Flip-Chip Bare-Die (`132` sites) :** foret carbure micro-grain $\varnothing 0,20\text{ mm}$ (fini $\varnothing 0,15\text{ mm}$ avant bouchage), pas de remplacement foret toutes les **800 frappes max** pour zéro bavure dans le cuivre $4\text{ oz}$.
  - **Matrice Vias Puissance Domaines (`33 × 144 = 4 752` vias) :** foret $\varnothing 0,35\text{ mm}$ (rapport d'aspect $2,40 / 0,35 = 6,86 : 1$, idéal pour électrodéposition haute pénétration).
  - **Trous mécaniques :** fixations Belleville dissipateurs ($\varnothing 2,70\text{ mm}$ non métallisés) et mires d'alignement optique Flip-Chip.

### OP-09 · Décapage Plasma + Desmear Permanganate & Métallisation Chimique Cuivre
- **Cycle Plasma $\text{CF}_4/\text{O}_2$ puis Permanganate alcalin ($80\,^\circ\text{C}$)** : élimine $100\,\%$ des bavures de résine (*resin smear*) sur les tranches internes des 4 plans $4\text{ oz}$ (etchback contrôlé $5\text{–}12\,\mu\text{m}$ garantissant un ancrage 3 faces IPC Classe 3).
- Activation catalyseur Palladium colloïdal et dépôt de cuivre chimique (*Electroless Cu* $1,5\,\mu\text{m}$).

### OP-10 · Cuivrage Électrolytique Pulsé Inverse (PPR), Bouchage Résine HF & Planarisation VIPPO
1. **Flash cuivrage & Bouchage sous vide (*Vacuum Via Plugging*) :** les vias $\varnothing 0,20\text{ mm}$ situés dans les empreintes Flip-Chip (*Via-in-Pad*) sont remplis à $100\,\%$ sous vide par une pâte époxy **sans halogène et sans solvant** (Taiyo THP-100 DX1 HF, CTE apparié au cuivre), polymérisée puis **planarisée céramique** (creux résiduel *dimple* $\le 12\,\mu\text{m}$ obligatoire pour éviter tout piège de gaz sous les micro-billes `SN100C`).
2. **Cuivrage électrolytique PPR (*Periodic Pulse Reverse*) + *Cap Plating* :** dépôt dans les fûts traversants $\varnothing 0,35\text{ mm}$ d'une épaisseur minimale de **$35,0\,\mu\text{m}$ en paroi** (*throwing power* $> 88\,\%$, conforme IPC-6012 Classe 3 $> 25\,\mu\text{m}$ moyenne / $20\,\mu\text{m}$ min) et remontée des couches externes `L1_TOP` / `L10_BOT` à **$70,0\,\mu\text{m}$ ($2\text{ oz}$)** avec recouvrement cuivre continu sur les têtes de vias VIPPO.

### OP-11 · Imagerie LDI Externe (`L1` / `L10`), Gravure Ammoniacale & AOI Externe
- Procédé *Tent-and-Etch* ou *Pattern Plating* étain pur (sans plomb), gravure ammoniacale fine pour respecter le pas de $400\,\mu\text{m}$ des $132$ matrices Flip-Chip (pads $\varnothing 210\,\mu\text{m}$ NSMD, tolérance $\pm 12\,\mu\text{m}$) tout en tenant $70\,\mu\text{m}$ d'épaisseur cuivre.
- Inspection AOI externe $100\,\%$ + contrôle dimensionnel des patins du connecteur *blind-mate* Barklip $48\text{ V}$.

### OP-12 · Vernis Épargne LPI Sans Halogène (`Taiyo PSR-4000 GP01 HF`) & Gravure Laser Traçabilité
- Enduction par rideau/spray recto-verso ($22 \pm 4\,\mu\text{m}$ sur crête de piste), insolation LDI directe (alignement $\pm 20\,\mu\text{m}$ pour garantir zéro empiétement de vernis sur les micro-pads Flip-Chip).
- Polymérisation thermique finale ($150\,^\circ\text{C}$, $60\text{ min}$) pour résistance chimique totale à l'ester polyol à $90\,^\circ\text{C}$ pendant $10\text{ ans}$.
- Gravure laser UV d'un code **DataMatrix UID unique AS9100D** par lame encodant lot résine, panneau, position et date.

### OP-13 · Ligne Chimique de Finition **ENEPIG** (`IPC-4556` — Prête pour Flip-Chip & *GlyCat*)
Immersion séquentielle automatisée après micro-décapage persulfate et activation Pd :
1. **Nickel Chimique Moyen Phosphore ($7\text{–}9\,\%\text{ P}$, $86\,^\circ\text{C}$, $\text{pH } 4,8$) :** épaisseur cible **$4,5\text{–}6,0\,\mu\text{m}$** (barrière de diffusion mécanique).
2. **Palladium Chimique Pur ($> 99\,\%\text{ Pd}$, $52\,^\circ\text{C}$) :** épaisseur cible **$0,08\text{–}0,15\,\mu\text{m}$** — élimine toute corrosion galvanique du nickel (*black pad*) et bloque la migration interométallique Cu-Sn à $90\,^\circ\text{C}$.
3. **Or par Immersion Auto-Limité ($82\,^\circ\text{C}$) :** épaisseur cible **$0,04\text{–}0,08\,\mu\text{m}$** — protège le Pd contre l'oxydation pendant le stockage et les 2 passes de refusion `SN100C` sans fragiliser le joint (contrairement à un or épais $> 0,2\,\mu\text{m}$).
- Contrôle fluorescence X (**XRF**) sur 9 points par lame (132 sites BGA + Barklip).

### OP-14 · Détourage CNC de Précision : Contour $220 \times 480\text{ mm}$, Œillet Portique ISO & Glissières
- Fraisage CNC par fraise carbure diamantée $\varnothing 2,0\text{ mm}$ sur table aspirante :
  - Contour extérieur **$220,00 \times 480,00\text{ mm}$ ($\pm 0,08\text{ mm}$)** avec chanfrein d'entrée à **$30^\circ$** sur le bord inférieur du connecteur *blind-mate* Barklip $48\text{ V}$ et sur les 2 bords verticaux ($480\text{ mm}$) s'insérant dans les glissières PEEK.
  - Fraisage interne de l'**œillet supérieur de préhension robotisée ISO $\varnothing 22,00\text{ mm}$ ($+0,10/-0,00\text{ mm}$)** avec couronne de renfort inox/cuivre détourée à $1,5\text{ mm}$ de tout plan électrique interne (*route keep-out* anti-exposition cuivre au bain).
  - Usinage des 2 encoches de passage des raccords hydrauliques Stäubli `SPT08`.

### OP-15 · Tests Électriques 100 % (4-Wire Kelvin Flying Probe + TDR Impédance + Hi-Pot)
1. **Continuité 4-Fils Kelvin & Isolement Haute Tension :** test $100\,\%$ des filets ; mesure Kelvin milliohmique des 33 marches d'escalier $4\text{ oz}$ (écart lot $< \pm 4\,\%$) ; test d'isolement **Hi-Pot $500\text{ V}_{\text{DC}}$** pendant $5\text{ s}$ entre plans $48\text{ V}$, domaines série et `GND` ($R_{\text{iso}} > 100\text{ M}\Omega$).
2. **Réflectométrie Temporelle (TDR) :** mesure sur les coupons impédance de chaque panneau ($50,0 \pm 5,0\,\Omega$ Microstrip `L1/L10`, $50,0 \pm 4,0\,\Omega$ Stripline `L3/L8`, $96,0 \pm 7,0\,\Omega$ Différentiel SPI).

### OP-16 · Laboratoire Métallurgique Classe 3, Propreté Ionique & Conditionnement Sec
1. **Coupe Micrographique & Choc Thermique (`IPC-TM-650 2.6.8`) :** sur chaque panneau, 1 coupon subit **3 flottaisons sur bain de soudure à $288\,^\circ\text{C}$ ($10\text{ s}$)** suivies d'une coupe métallographique polie : zéro délaminage, zéro *resin recession*, zéro fissure d'angle, cuivre fût $\ge 35\,\mu\text{m}$, creux VIPPO $\le 12\,\mu\text{m}$.
2. **Test IST (*Interconnect Stress Testing*) :** 500 cycles $25 \leftrightarrow 150\,^\circ\text{C}$ ($\Delta R < 5\,\%$).
3. **Lavage Eau DI Ultrapure & Test de Contamination Ionique (ROSE / C3 IC) :** résidu ionique équivalent **$< 0,85\,\mu\text{g/cm}^2\text{ NaCl}$** (deux fois plus strict que la limite IPC J-STD-001 de $1,56\,\mu\text{g/cm}^2$) + chromatographie ionique certifiant $\text{Br}^-/\text{Cl}^-$ conforme `DFB-00`.
4. **Contrôle Planéité Marbre Optique :** *Bow & Twist* mesuré **$\le 0,40\,\%$** (rejet strict au-delà de $0,45\,\%$).
5. **Étuvage final ($120\,^\circ\text{C}$, $2\text{ h}$) & Mise sous vide MBB** (*Moisture Barrier Bag* avec dessiccant sans halogène et carte HIC) pour expédition directe vers la ligne SMT AS9100D (*Circuitwise Electronics*, Bella Vista NSW).
