# FICHE PROCESS INDUSTRIELLE — FP-03 : ASSEMBLAGE EMS DOUBLE-FACE SMT SANS HALOGÈNE & FLIP-CHIP BARE-DIE (`SN100C`)

- **Document ID :** `LEM-EMS-FP-03` (Gamme d'Assemblage PCBA / Shop-Floor Traveler — Révision 1.0)
- **Sous-Traitant Cible :** Ligne SMT Haute Fiabilité certifiée **AS9100D** (*Circuitwise Electronics*, Bella Vista NSW, ou équivalent Spatial/Défense)
- **Normes d'Acceptation :** **IPC-A-610H Classe 3**, **J-STD-001H Classe 3**, **IPC-7525A** (Pochoirs étagés), **IPC/JEDEC J-STD-033D** (MSL), **Verrou Ouroboros `LEM-SPEC-DFB-00`**
- **Alliage Unique Autorisé :** Eutectique **`SN100C`** ($\text{Sn-0,7Cu-0,05Ni+60 ppm Ge}$, $T_f = 227,0\,^\circ\text{C}$ franc, **$0,00\,\%\text{ Pb}$, $0,00\,\%\text{ Ag}$**) avec flux **sans halogène `ROL0`** (`Br+Cl = 0 ppm` ajouté).

---

## 1. Philosophie d'Assemblage Double-Face & Interconnexion « Cu-Pillar + Clivable »

La lame `LEMURIA BLADE-X` ($220 \times 480 \times 2,40\text{ mm}$, masse nue $\sim 910\text{ g}$ dont $618,4\text{ g}$ de cuivre) présente deux défis EMS majeurs résolus par co-design (`ems_reflow_stencil_sim.py`) :
1. **Inertie thermique asymétrique :** chauffer simultanément $4$ plans internes de cuivre $4\text{ oz}$ et $132$ dies nus $3\text{ nm}$ ($8,0 \times 8,0 \times 0,55\text{ mm}$) sans dépasser $+2,0\text{ K/s}$ sur les céramiques `X8R` `1210` ni surchauffer le silicium au-delà de $246\,^\circ\text{C}$.
2. **Tenue en fatigue sur $85\,000\text{ h}$ ($10\text{ ans}$) sans *underfill* époxy permanent (`DFB-00`) :**
   - Chaque die nu $3\text{ nm}$ reçoit au niveau wafer des **piliers de cuivre (*Copper Pillars* de $85\,\mu\text{m}$)** coiffés d'une calotte hémisphérique `SN100C` ($60\,\mu\text{m}$), portant la hauteur libre de joint (*stand-off*) à **$h_s = 145\,\mu\text{m}$** au pas de $400\,\mu\text{m}$.
   - Après refusion et contrôle Rayons X 3D, **aucun underfill capillaire époxy** n'est injecté sous la puce : seuls **4 micro-points d'angle (*Corner-Staking Dots*, $0,35\text{ mg/coin}$)** d'un polymère thermoplastique sans halogène à ramollissement franc ($T_{\text{soft}} = 195\text{–}205\,^\circ\text{C}$) sécurisent la manipulation avant la pose du maintien axial par ressorts Belleville (Lot 7).
   - **Bilan de fatigue Coffin-Manson / Miner sur 10 ans :** grâce au CTE abaissé du PCB armé cuivre ($13,4\text{ ppm/K}$), au pilier $145\,\mu\text{m}$ et à l'asservissement isotherme du bain autour de $90\,^\circ\text{C}$ ($\Delta T_{\text{VRE}} \le 15\text{ K}$), l'indice de dommage cumulé de Miner sur $120$ cycles profonds de maintenance ($25 \leftrightarrow 93,5\,^\circ\text{C}$, $N_{50} = 1\,273$) et $3\,650$ cycles journaliers ($N_{50} = 22\,848$) plafonne à **$D_{\text{Miner}} = \mathbf{0,254} < 0,50$** — tout en se libérant intégralement au tambour centrifuge à **$235\,^\circ\text{C}$** (Palier 2 *Ouroboros*) !

---

## 2. Conception des Pochoirs Laser Étagés Nano-Coated (`IPC-7525A`)

Les deux pochoirs sont usinés laser dans un acier inoxydable à grain ultra-fin (`Fine-Grain 304`), électropolis puis revêtus d'un traitement hydrophobe/oléophobe sec polymérisé (**taux de transfert mesuré $\ge 92\,\%$**).

| Passe SMT | Famille de Composants | Poudre `SN100C` | Épaisseur Pochoir | Géométrie Ouverture | Area Ratio (`AR`) | Règle 5 Billes | Statut IPC-7525A |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Passe 1 · Face B (`L10`)** | `U_FPGA1` BGA256 ($0,8\text{ mm}$ pitch) | Type 4 ($20\text{–}38\,\mu\text{m}$) | $120\,\mu\text{m}$ | Cercle $\varnothing 400\,\mu\text{m}$ | **$0,833$** | $10,5$ | `PASS` ($\ge 0,66$) |
| **Passe 1 · Face B (`L10`)** | $33\times$ Isolateurs $\text{SiO}_2$ + $32\times$ Clamps | Type 4 ($20\text{–}38\,\mu\text{m}$) | $120\,\mu\text{m}$ | Rect. $280 \times 650\,\mu\text{m}$ (coins R50) | **$0,815$** | $7,4$ | `PASS` ($\ge 0,66$) |
| **Passe 1 · Face B (`L10`)** | $112\times$ MLCC `X8R` `1210` $150\,^\circ\text{C}$ | Type 4 ($20\text{–}38\,\mu\text{m}$) | $120\,\mu\text{m}$ | *Home-Plate* $950 \times 2\,200\,\mu\text{m}$ | **$2,765$** | $25,0$ | `PASS` (Anti-billes) |
| **Passe 1 · Face B (`L10`)** | $16\times$ Tantale Polymère HT `7343` | Type 4 ($20\text{–}38\,\mu\text{m}$) | $120\,\mu\text{m}$ | Fenêtré $2\,200 \times 2\,400\,\mu\text{m}$ | **$4,783$** | $57,9$ | `PASS` (Zéro flottaison) |
| **Passe 1 · Face B (`L10`)** | $16\times$ Inductances $820\text{ nH}$ $48\text{ A}$ | Type 4 ($20\text{–}38\,\mu\text{m}$) | **Step-Up $150\,\mu\text{m}$** | Grille $3\,200 \times 4\,200\,\mu\text{m}$ | **$6,054$** | $84,2$ | `PASS` (Planéité puissance) |
| **Passe 2 · Face A (`L1`)** | **$132\times$ Bare-Die $3\text{ nm}$ ($0,4\text{ mm}$ pitch)** | **Type 5 ($15\text{–}25\,\mu\text{m}$)** | **Step-Down $75\,\mu\text{m}$** | Cercle $\varnothing 220\,\mu\text{m}$ ($19\,008$ pads) | **$0,733$** | $8,8$ | `PASS` ($\ge 0,66$) |
| **Passe 2 · Face A (`L1`)** | $48\times$ FETs GaN WLCSP `EPC2053` | Type 5 ($15\text{–}25\,\mu\text{m}$) | $90\,\mu\text{m}$ | Barres LGA $240 \times 1\,050\,\mu\text{m}$ | **$1,085$** | $9,6$ | `PASS` (Voids $< 5\,\%$) |
| **Passe 2 · Face A (`L1`)** | $16\times$ Gate Drivers GaN `LMG1210Q1` | Type 5 ($15\text{–}25\,\mu\text{m}$) | $90\,\mu\text{m}$ | Rect. $230 \times 550\,\mu\text{m}$ + Pad Th. | **$0,901$** | $9,2$ | `PASS` ($\ge 0,66$) |
| **Passe 2 · Face A (`L1`)** | Connecteur Barklip $48\text{ V}$ + Préformes | Type 5 + Préformes | **Step-Up $140\,\mu\text{m}$** | Grille $65\,\%$ + Préformes `SN100C` | **$6,023$** | $>50$ | `PASS` ($38,5\text{ g}$ total) |

---

## 3. Gamme Opératoire d'Atelier EMS : Les 14 Postes Séquentiels (AS9100D)

### EMS-01 · Réception Traçabilité UID, Contrôle XRF Entrée & Étuvage sous Vide
- Scan du DataMatrix gravé laser `UID:LEM-BLADEX-10L-R1-xxxx` dans le MES (*Manufacturing Execution System* AS9100D) ; vérification du certificat ionique fondeur ($< 0,85\,\mu\text{g/cm}^2$ NaCl).
- Déballage des sachets MBB ; étuvage préventif sous vide/azote sec à **$115\,^\circ\text{C}$ pendant $6\text{ h}$** pour éliminer toute trace de vapeur d'eau dans les $2\,400\,\mu\text{m}$ d'Isola P95 avant double refusion.
- Mise à température ambiante contrôlée ($22,0 \pm 1,5\,^\circ\text{C}$, $45 \pm 5\,\%\text{ HR}$) des pots de pâte `SN100C` Type 4 et Type 5 pendant $4\text{ h}$ sans ouverture (malaxage doux $45\text{ s}$, viscosité cible Brookfield).

### EMS-02 · Montage sur Palette Porteuse Composite Sans Silice Libre — Passe 1 Face B (`L10_BOT`)
- Pose du PCB face inférieure vers le haut dans une palette d'assemblage en composite antistatique `Durostone / Ricocel` soutenant rigidement les $480\text{ mm}$ pour maintenir la flèche sous **$0,10\,\%$** à $245\,^\circ\text{C}$.

### EMS-03 · Sérigraphie Pâte `SN100C` Type 4 Face B & Inspection SPI 3D Automatisée 100 %
- Racle inox $60^\circ$, vitesse d'impression $35\text{ mm/s}$, pression $0,22\text{ N/mm}$, vitesse de démoulage lente contrôlée $0,5\text{ mm/s}$ sur les premiers $0,3\text{ mm}$, nettoyage automatique sous-pochoir à sec + vide tous les **2 cycles** (zéro solvant chloré).
- **Contrôle SPI 3D laser (`Koh Young KY8030-3`) sur $100\,\%$ des dépôts :** fenêtre d'acceptation stricte **Volume $100 \pm 25\,\%$**, **Hauteur $\pm 20\,\%$**, **Décalage XY $\le 35\,\mu\text{m}$**, pontage $= 0$. Tout panneau hors fenêtre est lavé par ultrasons eau DI/saponifiant biodégradable avant tout placement.

### EMS-04 · Placement Pick & Place Face B (`L10_BOT` : FPGA, Isolateurs, Clamps, X8R/Ta, Inductances)
- Pose haute précision ($\pm 22\,\mu\text{m}$ @ $3\sigma$) des $226$ composants passifs/actifs de Face B (`U_FPGA1`, `U_ISO01..33`, `U_BAL01..32`, `C_IN01..48`, `C_OUT01..64`, `C_TA01..16`, `L01..16`, `RT02..08` pairs).
- Vérification électrique en vol (*LCR meter* embarqué tête de pose) sur le 1er composant de chaque bobine MLCC `X8R` $150\,^\circ\text{C}$ et Tantale Polymère HT.

### EMS-05 · Refusion Convective Passe 1 sous Azote ($\text{N}_2 < 30\text{ ppm }\text{O}_2$)
- Passage dans le four tunnel **10 zones chauffantes + 3 zones de refroidissement azote** à **$v_{\text{conv}} = 0,83\text{ m/min}$** selon le profil vérifié `ems_10zone_n2_reflow_profile.csv` :
  - **Consignes des 10 zones ($\,^\circ\text{C}$) :** `Z1=63` $\to$ `Z2=110` $\to$ `Z3=152` $\to$ `Z4=174` $\to$ `Z5=184` $\to$ `Z6=196` $\to$ `Z7=226` $\to$ `Z8=252` $\to$ `Z9=251` $\to$ `Z10=212`, puis refroidissement `C1=148` $\to$ `C2=85` $\to$ `C3=38`.
  - **Métriques qualifiées par thermocouple embarqué (*KIC Explorer*) :** pente de chauffe max **$1,82\text{ K/s} < 2,0\text{ K/s}$** (zéro micro-fissure céramique `1210`), palier *soak* $155\text{–}195\,^\circ\text{C}$ de **$64\text{ s}$**, temps au-dessus du liquidus $227,0\,^\circ\text{C}$ (**TAL**) de **$56\text{ s}$**, pic joint **$244,4\,^\circ\text{C}$** ($\Delta T$ entre cœur $4\text{ oz}$ et BGA limité à **$1,3\text{ K}$**), refroidissement **$-2,15\text{ K/s}$** figeant une structure eutectique fine brillante propre au germanium du `SN100C`.

### EMS-06 · AOI 3D Post-Passe 1 & Retournement sur Palette à Cavités Usinées Face A (`L1_TOP`)
- Inspection AOI 3D complète de la Face B ; pose de la carte retournée dans une **palette de seconde passe à poches fraisées** soutenant fermement le stratifié entre les inductances `L01..16` afin d'encaisser sans flexion la pression de raclage de la Face A (aucune colle CMS n'est requise sur Face B : la tension superficielle du `SN100C` maintient largement les composants légers/moyens, et les inductances `L01..16` reposent sur des butées PEEK à jeu contrôlé de $50\,\mu\text{m}$).

### EMS-07 · Sérigraphie Fine-Pitch Pâte `SN100C` Type 5 Face A (`Step-Stencil 75 / 90 / 140 µm`) & SPI 3D Ultra-Haute Résolution
- Impression de la poudre `SN100C` **Type 5 ($15\text{–}25\,\mu\text{m}$)** à travers les $19\,008$ micro-ouvertures $\varnothing 220\,\mu\text{m}$ (épaisseur $75\,\mu\text{m}$, $\text{AR} = 0,733$). Nettoyage sous-pochoir systématique **à chaque carte**.
- **Contrôle SPI 3D résolution $5\,\mu\text{m}$ sur les $19\,008$ micro-dépôts Flip-Chip :** Volume cible **$2,62\text{ nL} \pm 20\,\%$**, décalage XY **$\le \pm 18\,\mu\text{m}$**.

### EMS-08 · Placement Flip-Chip Haute Précision ($\pm 12\,\mu\text{m}$) des $132$ Bare-Die $3\text{ nm}$ & $48$ FETs GaN WLCSP
- Tête *Flip-Chip / Die-Bonder* optique double caméra (*up/down-looking* sur les piliers Cu-SN100C du die nu et les mires locales NSMD de `L1_TOP`) :
  - Précision de placement XY **$\le \pm 12\,\mu\text{m}$ @ $3\sigma$**, rotation $\le \pm 0,08^\circ$, effort de pose contrôlé **$1,8 \pm 0,3\text{ N/die}$** avec buse antistatique PEEK poli miroir (zéro rayure sur la face arrière du silicium nu qui recevra la feuille d'indium $100\,\mu\text{m}$ !).
  - Pose des $48$ FETs GaN WLCSP `EPC2053` ($\pm 15\,\mu\text{m}$), des $16$ drivers `LMG1210Q1`, des sondes `RT` impaires, du connecteur *blind-mate* Barklip $48\text{ V}$ et des préformes `SN100C` de renfort courant ($150\text{ A}$).

### EMS-09 · Refusion Passe 2 sous Azote Ultra-Pur ($\text{N}_2 < 20\text{ ppm }\text{O}_2$, Option Vide en Pic)
- Même profil thermique 10 zones (`TAL = 56 s`, pic `244.4 °C`). Si la ligne dispose d'une chambre de dégazage sous vide en Zone 9 (*Vacuum Reflow* type *Rehm Kondenso* ou *Heller*, tirage doux à $80\text{ mbar}$ pendant $12\text{ s}$ à l'état liquide), activation recommandée pour abaisser le taux de micro-bulles (*voiding*) sous les barres thermiques des GaN `EPC2053` et du Barklip à **$< 2,5\,\%$**.

### EMS-10 · Nettoyage Sans Résidu Flux (`Defluxing` Aqueux Fermé) & Vérification Ionique
- Bien que le flux `ROL0` soit classé *No-Clean*, toute lame destinée à baigner $10\text{ ans}$ dans un ester polyol à $90\,^\circ\text{C}$ doit être **intégralement défluxée** pour éviter que les résidus colophaniques ne s'hydrolysent en acides organiques dans l'ester ($\text{TAN}$) :
  - Lavage en ligne par aspersion sous pression ($55\,^\circ\text{C}$) d'un agent aqueux biodégradable neutre sans halogène (*Zestron Vigon* dilué $15\,\%$ + rinçage cascade eau DI $18\text{ M}\Omega\cdot\text{cm}$ + séchage lames d'air chaud filtré HEPA + étuvage $105\,^\circ\text{C}$ / $30\text{ min}$).
  - Contrôle de propreté ionique post-lavage : **$< 0,75\,\mu\text{g/cm}^2\text{ NaCl}$ eq.**

### EMS-11 · Ancrage Clivable d'Angle (*Cleavable Corner-Staking*, Zéro Underfill Capillaire)
- Dépôt par valve piézoélectrique sans contact (*Jetting*) de **4 micro-gouttes ($0,35\text{ mg}$)** uniquement aux 4 sommets extérieurs de chacun des $132$ dies nus $3\text{ nm}$ (polymère thermoplastique sans halogène clivable à $T_{\text{soft}} = 200\,^\circ\text{C}$), laissant **$100\,\%$ de l'espace sous-puce libre** pour la circulation capillaire et le futur dépopulement centrifuge à $235\,^\circ\text{C}$.

### EMS-12 · Tomographie par Rayons X 3D Automatisée (3D AXI / Laminographie) — Critères IPC-A-610H Classe 3
Inspection volumétrique $100\,\%$ (`Nordson DAGE / Koh Young Zenith X-Ray`) sur les $19\,008$ joints Flip-Chip, les $48$ GaN WLCSP et le BGA256 FPGA :
- **Taux de vides (*Voiding*) individuel :** **$\le 8,0\,\%$** sur chaque micro-pilier Flip-Chip et barre GaN (trois fois plus exigeant que le plafond IPC Classe 3 standard de $25\,\%$) ; **$\le 12,0\,\%$** sur les patins massifs Barklip $48\text{ V}$.
- **Défauts *Head-in-Pillow* (HiP), Non-Wet Open (NWO) ou Pontage :** **$0$ défaut toléré** sur les $132$ dies.
- **Coplanarité & Hauteur de Stand-off ($h_s$) :** $145 \pm 12\,\mu\text{m}$ homogène sur les 4 coins de chaque die (inclinaison *tilt* du die $\le 15\,\mu\text{m}$ sur $8\text{ mm}$, indispensable pour un écrasement uniforme de la feuille d'indium $100\,\mu\text{m}$ au Lot 7 !).

### EMS-13 · Inspection Optique 3D Finale (AOI) & État de Surface Arrière des Dies Silicium
- Vérification optique haute résolution de l'état miroir de la face supérieure des $132$ dies nus $3\text{ nm}$ : zéro fissure d'arête (*die chipping* $< 25\,\mu\text{m}$ selon SEMI G69), zéro tache organique avant l'interface thermique Indium.

### EMS-14 · Test Électrique à Froid (*Boundary-Scan JTAG / Flying-Probe Kelvin*) & Transfert Cellule Thermique
- Avant tout montage des dissipateurs Cu OFHC (qui masqueraient l'accès mécanique Face A) :
  1. Alimentation limitée en courant du rail auxiliaire $3,3\text{ V}$ : vérification JTAG du FPGA `CertusPro-NX` et lecture de la chaîne SPI isolée à travers les $33$ isolateurs `ISO7741F-Q1` (réponse ID silicium des $132$ ASICs à basse tension $0,24\text{ V}$ / horloge lente $10\text{ MHz}$, puissance $< 15\text{ W}$ à sec en $< 400\text{ ms}$).
  2. Mesure Kelvin 4-fils de l'impédance de repos des $33$ domaines série et de l'absence de court-circuit sur les $16$ demi-ponts GaN.
  3. Validation de l'étape dans le dossier de lot numérique AS9100D et transfert direct en boîte antistatique sous azote vers l'îlot d'intégration thermomécanique Indium/Cuivre Poreux (`FP-04`, Lot 7).
