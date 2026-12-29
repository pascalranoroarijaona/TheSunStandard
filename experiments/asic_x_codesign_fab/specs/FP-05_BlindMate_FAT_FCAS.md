# FICHE PROCESS INDUSTRIELLE — FP-05 : INTÉGRATION MÉCANIQUE BLIND-MATE ZÉRO-ARC (`POD-125`), RECETTE USINE (FAT) & QUALIFICATION RÉSEAU AEMO FCAS

- **Document ID :** `LEM-FAT-FP-05` (Gamme d'Assemblage Final, Métrologie ISO GPS & Protocole de Recette Usine — Révision 1.0)
- **Produit Cible :** Lame `LEMURIA BLADE-X TERRA REV 1.0` ($5,0\text{ kW}$, $90,0\,^\circ\text{C}$) accostée dans le châssis modulaire immergé `POD-125` ($25$ lames $= 125\text{ kW}_{\text{IT}}$, cuve Inox 316L certifiée `AS 1210`)
- **Partenaires d'Exécution Cibles (Grand Sydney / NSW) :** **Cicada Innovations (South Eveleigh)** pour le portique mécatronique zéro-arc, chaudronnerie Inox 316L **Wetherill Park / Hunter Valley**, et banc d'essai dynamique $90\,^\circ\text{C}$.
- **Objectifs de Qualification :**
  1. **Accostage aveugle sans opérateur humain sous terre (`Cpk > 6,0`) :** insertion et extraction verticales par portique robotisé en $< 6\text{ min}$ (incluant $90\text{ s}$ d'égouttage gravitaire laissant seulement **$13,2\text{ g}$** de film d'ester grâce à la viscosité de $3,8\text{ cSt}$ à $90\,^\circ\text{C}$).
  2. **Immunité physique contre l'arc électrique ($E_{\text{arc}} = 0,00\text{ J}$) :** double barrière matérielle *Last-Make / First-Break* éteignant les 16 phases GaN en **$2,4\,\mu\text{s}$**, soit **$70,0\text{ ms}$ avant** l'ouverture des contacts $48\text{ V} / 104,2\text{ A}$.
  3. **Certification Réseau AEMO Fast-FCAS :** effacement de $-4,08\text{ kW/lame}$ ($-816\text{ kW/MW}$) en **$< 2,0\text{ ms}$** de bout en bout SCADA (contre $1\,000\text{ ms}$ exigés par le marché australien `Fast Raise / Contingency 6s`).

---

## 1. Chaîne de Cotes Fonctionnelles ISO GPS & Cinématique d'Accostage Blind-Mate

### 1.1 Séquencement Spatial Vertical d'Engagement & d'Extraction (Axe $Z$)
Lorsqu'une lame descend ($Z : 26\text{ mm} \to 0\text{ mm}$) ou remonte ($Z : 0\text{ mm} \to 26\text{ mm}$), les quatre fonctions mécaniques, hydrauliques et électriques ne s'engagent jamais simultanément mais selon un **ordre géométrique invariant** :

| Cote Verticale $Z$ | Événement à l'Insertion (Descente) | Événement à l'Extraction (Montée) | Fonction de Sécurité Physique |
| :---: | :--- | :--- | :--- |
| **$Z = 24,00\text{ mm}$** | Engagement cônes goupilles Inox 316L $\varnothing 10\text{ mm}$ | Libération finale des goupilles de guidage | Aligne l'axe X/Y à $\le 0,18\text{ mm}$ avant tout contact |
| **$Z = 11,50\text{ mm}$** | Ouverture clapets secs Stäubli `SPT08` | **Fermeture étanche Dry-Break `SPT08`** | Boucle d'ester établie avant puissance / fermée sans goutte ($<0,02\text{ mL}$) |
| **$Z = 7,00\text{ mm}$** | Engagement mâchoires $+48\text{ V}$ & `GND_PWR` | **Séparation mâchoires $48\text{ V}$ ($I = 0,000\text{ A}$)** | Contact puissance établi à vide (Buck GaN encore bloqué !) |
| **$Z = 3,50\text{ mm}$** | Contact broche courte `STRATUM_KILL_N` | **Rupture physique `STRATUM_KILL_N` (Niv. 2)** | Coupe matériellement `EN_KILL_N` des 16 drivers GaN en $2,4\,\mu\text{s}$ |
| **$Z = 0,40\text{ mm}$** | Fermeture loquet portique (`unlatch_sw = 0`) | **Ouverture capteur loquet (`unlatch_sw = 1`, Niv. 1)** | Pré-coupure FPGA dès la prise en main par la pince robot |
| **$Z = 0,00\text{ mm}$** | Lame en butée PEEK + Démarrage *Soft-Start* $12\text{ s}$ | Position nominale verrouillée ($5,0\text{ kW}$) | Zéro contrainte axiale sur le PCB (portée sur épaulements PEEK) |

### 1.2 Vérification Monte-Carlo ($N = 50\,000$) de la Chaîne de Cotes Radiale (`blindmate_tolerance_fat_sim.py`)
Une fois les 2 goupilles coniques $\varnothing 10\text{ mm}$ (`h6/H7`) engagées dans le fond de panier du `POD-125`, l'empilement des 6 maillons de tolérances (usinage CNC PEEK compensé à $90\,^\circ\text{C}$, référentiel Inox 316L détensionné, pion PCB, pose connecteurs et dilatation différentielle sur $\Delta T = 22\text{ K}$) donne :
- **Désalignement radial RSS à $3\sigma$ :** **$\mathbf{0,179\text{ mm}}$** ($99,99^{\text{e}}$ centile Monte-Carlo $= 0,206\text{ mm}$).
- **Pire-cas arithmétique absolu :** **$\mathbf{0,413\text{ mm}}$** — strictement inférieur au rattrapage flottant garanti des embases Stäubli **`SPT08` ($\pm 0,70\text{ mm}$, $C_{pk} = \mathbf{6,82}$)** et du connecteur **`Barklip BK150` ($\pm 1,00\text{ mm}$, $C_{pk} = \mathbf{10,01}$)**. Risque de grippage mécanique sous portique virtuellement nul.

---

## 2. Gamme d'Intégration Mécanique Finale (`MEC-01` à `MEC-06`)

### MEC-01 · Usinage CNC Compensé à Chaud des Glissières & du Collecteur Victrex PEEK 450G
- Matière : plaques certifiées **Victrex PEEK 450G vierge non halogéné** ($T_g = 143\,^\circ\text{C}$, $T_m = 343\,^\circ\text{C}$, service continu $250\,^\circ\text{C}$, compatible $100\,\%$ ester polyol).
- **Compensation thermique FAO :** à $80\text{–}90\,^\circ\text{C}$ ($\Delta T \approx +62\text{ K}$ par rapport à la salle métrologie $20\,^\circ\text{C}$), le PEEK ($\alpha \approx 47\text{ ppm/K}$) se dilate de $+0,29\,\%$ contre $+0,10\,\%$ pour le châssis Inox 316L ($\alpha = 16,5\text{ ppm/K}$). L'entraxe des 2 logements `SPT08` ($120,00\text{ mm}$ nominal à $85\,^\circ\text{C}$) est donc usiné à **$119,77\text{ mm}$ à $20\,^\circ\text{C}$** pour tomber pile à $0,00\text{ mm}$ d'écart au point de fonctionnement !
- Recuit de stabilisation post-ébauche PEEK ($200\,^\circ\text{C}$ / $4\text{ h}$, descente $-10\,^\circ\text{C/h}$) avant passe de finition CNC ($\pm 0,04\text{ mm}$).

### MEC-02 · Montage de l'Œillet de Préhension Portique ISO $\varnothing 22,0\text{ mm}$ & Bague Inox 316L
- Sertissage mécanique sans colle d'une bague épaulée fendue en Inox 316L dans l'alésage supérieur $\varnothing 22,0\text{ mm}$ (`Y = 46 mm`) protégeant la tranche d'Isola P95 contre l'usure lors des cycles d'accrochage du doigt portique (épreuve de traction statique qualifiée à $1\,500\text{ N}$ pour une lame pesant $2,71\text{ kg}$, coefficient de sécurité $> 55$).

### MEC-03 · Intégration des 2 Raccords Dry-Break Stäubli `SPT08` Joints FKM/FFKM
- Montage des embases mâles `SPT08-FV-316L-BM` équipées de joints élastomères fluorés haute température qualifiés ester synthétique (FKM Perfluoro / FFKM) sur semelles flottantes épaulées (jeu radial libre contrôlé $\pm 0,70\text{ mm}$, rappel au centre par anneau ressort PEEK).
- Serrage mécanique freiné exclusivement par rondelles **Nord-Lock Inox A4** ($12,5\text{ N}\cdot\text{m}$, marquage trait laser d'inviolabilité, **zéro frein-filet anaérobie** conformément à `DFB-00`).

### MEC-04 · Contrôle Tridimensionnel MMT (CMM) & Gabarit « Go / No-Go » `POD-125`
- Palpage sur machine à mesurer tridimensionnelle (MMT) :
  - Coplanarité et retrait exact de la lame courte `STRATUM_KILL_N` : **$-3,50 \pm 0,12\text{ mm}$** par rapport au bord d'attaque des lames $+48\text{ V}$ / `GND`.
  - Test d'insertion à blanc sans effort sur un gabarit maître instrumenté répliquant un slot du `POD-125` : effort total d'accostage (vainquant les ressorts des 2 clapets `SPT08` + mâchoires Barklip) compris dans **$[65\text{ N} .. 95\text{ N}]$**.

### MEC-05 · Épreuve d'Étanchéité Hydraulique & Hélium sous $4,5\text{ bar}$ ($3\times P_{\text{max}}$)
- Mise sous pression interne du canal guidé PEEK + raccords `SPT08` à **$4,50\text{ bar}$** ($13\times$ la perte de charge nominale de $0,337\text{ bar}$) à l'azote sec dopé $5\,\%$ Hélium pendant $15\text{ min}$ : chute de pression $\Delta P = 0,00\text{ bar}$, taux de fuite spectromètre hélium **$< 1 \times 10^{-6}\text{ mbar}\cdot\text{L/s}$**.

### MEC-06 · Pesée Certifiée de Référence *Ouroboros*
- Pesée au dixième de gramme de la lame sèche finie ($2\,713,0 \pm 15,0\text{ g}$) inscrite dans le passeport numérique UID pour boucler l'audit massique lors de son futur recyclage en fin de vie (Lot 9).

---

## 3. Procédure de Recette Usine (FAT — *Factory Acceptance Test*, `FAT-01` à `FAT-08`)

Aucune lame ne quitte le site d'assemblage sans avoir validé les 8 épreuves séquentielles suivantes sur le banc `POD-TEST-15KW` :

### FAT-01 · Isolement Diélectrique à Froid & Programmation Sécurisée du FPGA `CertusPro-NX`
- Test Mégohmmètre $250\text{ V}_{\text{DC}}$ entre (`VBUS_48V` + `GND_PWR`) et le châssis mécanique Inox 316L / bague portique : **$R_{\text{iso}} > 500\text{ M}\Omega$**.
- Flashage par JTAG du bitstream signé `asic_x_exergy_controller_top.bit` (SHA-256 vérifié) et verrouillage des registres de seuils thermiques ($T_{\text{max}} = 105,0\,^\circ\text{C}$, $V_{\text{dom,max}} = 328\text{ mV}$).

### FAT-02 · Insertion Robotisée dans le Bain d'Ester Polyol Préchauffé à $68,0\,^\circ\text{C}$
- Descente automatique par portique à $40\text{ mm/s}$ : vérification qu'tant que $Z > 0,40\text{ mm}$, `blade_state == ST_ROBOT_ZEROARC (3)` et courant $48\text{ V}$ mesuré $= \mathbf{0,000\text{ A}}$.
- Établissement du débit nominal de **$7,27 \pm 0,15\text{ L/min}$** ($\Delta P$ lue $= 33,7 \pm 2,5\text{ kPa}$, signal `ester_flow_ok == 1`).

### FAT-03 · Validation de la Rampe *Soft-Start* Anti-Inrush ($12,0\text{ s}$)
- Autorisation de démarrage : les 16 phases GaN (`350 kHz/ph`, déphasées de $22,5^\circ = 18\text{ ticks}$ d'horloge $100,8\text{ MHz}$) montent progressivement le bus `VHASH` de $0$ à $9,405\text{ V}$ en $520\text{ ms}$, puis la PLL grimpe de $220$ à $580\text{ MHz}$ en $12,0\text{ s}$.
- **Critère :** aucun dépassement de courant d'appel (*inrush overshoot* $= 0,0\,\%$ au-dessus des $104,6\text{ A}$ nominaux sur le bus $48\text{ V}$).

### FAT-04 · Burn-In Dynamique Pleine Puissance $24\text{ h}$ à Haute Exergie ($90,0\,^\circ\text{C}$ / $5,0\text{ kW}$)
- Maintien pendant **$24\text{ h}$ continues** sous $P_{\text{in}} = 5,00 \pm 0,05\text{ kW}$ :
  - Asservissement PI FPGA verrouillant la sortie d'ester à **$90,0 \pm 0,3\,^\circ\text{C}$** (rendement de Carnot certifié $20,65\,\%$).
  - Lecture PMBus des **33 tensions Kelvin de domaines série** : toutes comprises dans **$[280,0 .. 291,0]\text{ mV}$** (écart crête-à-crête $\le 11,0\text{ mV}$).
  - Hashrate SHA-256 soutenu sans erreur matérielle (`HW_ERR < 0,001 %`) : **$\ge 426,0\text{ TH/s}$** (efficacité globale prise $\le 11,74\text{ J/TH}$ à $90,0\,^\circ\text{C}$ !).

### FAT-05 · Essai de Qualification Réseau **AEMO Fast-FCAS** à l'Oscilloscope Numérique
- Injection d'une impulsion `fcas_curtail_req` (simulant une chute de fréquence du réseau NEM australien sous $49,85\text{ Hz}$) :
  - **Temps de chute matériel mesuré sur shunt $48\text{ V}$ ($90\,\% \to 10\,\%$ de l'échelon $-4,08\text{ kW}$) :** **$\le 50\,\mu\text{s}$** (simulé à $2,4\,\mu\text{s}$).
  - **Temps total boucle SCADA / fibre optique jusqu'à réduction effective de puissance :** **$\le 2,5\text{ ms}$** (objectif interne $< 10\text{ ms}$, exigence AEMO $< 1\,000\text{ ms}$).
  - Vérification de l'excursion sur `VHASH_9V4` : surtension transitoire **$\le +90\text{ mV}$** ($+77,7\text{ mV}$ nominal Lot 4), suivie d'une reprise sans erreur PLL dès relâchement du signal FCAS.

### FAT-06 · Essai Réel d'Arrachement Robotisé Sous Pleine Charge de $104,2\text{ A}$ (*Hot-Unlatch Live Test*)
- **Test décisif de sûreté :** alors que la lame débite $5,0\text{ kW}$ ($104,2\text{ A}$ sous $48\text{ V}$), le capteur `gantry_unlatch_sw` est volontairement inhibé (simulation de panne capteur Niveau 1 !) et le portique soulève la lame à **$50\text{ mm/s}$** :
  - À $Z = +3,50\text{ mm}$, l'ouverture de la broche courte `STRATUM_KILL_N` doit annuler le courant $48\text{ V}$ en **$< 10\,\mu\text{s}$**.
  - Enregistrement oscilloscope haute cadence sur les mâchoires $48\text{ V}$ lors de leur séparation à $Z = +7,00\text{ mm}$ ($70\text{ ms}$ plus tard) : **$I_{48\text{V}} = 0,000\text{ A}$, $V_{\text{arc}} = 0,0\text{ V}$, zéro piqûre d'érosion au microscope optique $\times 50$ sur le plaquage du Barklip**.

### FAT-07 · Validation de l'Égouttage Gravitaire $90\text{ s}$ & Contrôle Qualité Fluide Post-Burn-In
- Suspension de la lame par le portique à $90\,^\circ\text{C}$ pendant **$90\text{ s}$** au-dessus de la cuve : pesée différentielle confirmant une rétention résiduelle d'ester **$< 15,0\text{ g}$** ($13,2\text{ g}$ théorique Jeffreys à $3,8\text{ cSt}$), zéro goutte tombant après transfert hors cuve.
- Prélèvement d'un échantillon d'ester : rigidité diélectrique **$> 55\text{ kV} / 2,5\text{ mm}$**, indice d'acide **$\text{TAN} < 0,03\text{ mg KOH/g}$**, teneur en eau Karl-Fischer **$< 60\text{ ppm}$**.

### FAT-08 · Scellement des Bouchons Stäubli `SPT08` & Signature Cryptographique du Passeport Lame
- Pose de bouchons de transport PEEK propres sur les raccords `SPT08` et d'un fourreau antistatique sur le Barklip (la lame reste pré-mouillée intérieurement d'un film protecteur d'ester anhydre).
- Signature numérique (`SHA-256` / Nostr Trinity) du certificat FAT complet attaché à l'UID laser de la lame.
