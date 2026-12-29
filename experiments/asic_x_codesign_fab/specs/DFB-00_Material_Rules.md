# SPÉCIFICATION INDUSTRIELLE — DFB-00 : RÈGLES MATÉRIAUX & MÉTALLURGIE « DESIGN-FOR-BIOLEACHING » (OUROBOROS)

- **Document ID :** `LEM-SPEC-DFB-00` (Révision 1.0 — Verrouillage Fondeur, PCB & EMS)
- **Produit Cible :** Lame d'immersion `LEMURIA BLADE-X TERRA REV 1.0` ($220 \times 480 \times 2,40\text{ mm}$, $10$ couches, $5,0\text{ kW}$, $90,0\,^\circ\text{C}$)
- **Normes Applicables :** `IEC 61249-2-21` (Sans Halogène), `IPC-4101E /133`, `IPC-4556` (ENEPIG), `IPC-J-STD-006C` (`SN100C`), `AS9100D` (Traçabilité lot matière)
- **Objectif Système ($\mathcal{C}_1$) :** Garantir une récupération en boucle quasi-fermée visée à **$\sim 99,6\,\%$ en masse globale** ($2\,701,7\text{ g}$ valorisés sur $2\,713,0\text{ g}$) et **$\sim 99,8\,\%$ sur les métaux stratégiques** ($1\,801,2\text{ g} / 1\,805,3\text{ g}$), **sans pyrométallurgie**, en utilisant la chaleur fatale à $90\,^\circ\text{C}$ des lames actives pour chauffer les bioréacteurs de fin de vie.

---

## 1. Hiérarchie Thermique Stricte des Transitions de Phase (Loi d'Étagement Ouroboros)

Toute l'architecture matérielle de la lame obéit à une chaîne d'inégalités thermiques monotones garantissant que chaque opération de fabrication (à l'aller) et de dé-fabrication (au retour) mobilise **une seule interface physique à la fois**, sans contamination croisée entre l'Indium, l'Étain et le Stratifié :

$$T_{\text{ester,op}}\;(90,0\,^\circ\text{C}) \;<\; T_{j,\max}\;(108,0\,^\circ\text{C}) \;<\; T_{\text{fluage,In}}\;(118,0\,^\circ\text{C}) \;<\; T_{f,\text{In}}\;(156,6\,^\circ\text{C}) \;<\; \mathbf{T_{\text{Palier 1}}\;(165,0\,^\circ\text{C})} \;<\; T_{g,\text{P95}}\;(210,0\,^\circ\text{C}) \;<\; T_{f,\text{SN100C}}\;(227,0\,^\circ\text{C}) \;<\; \mathbf{T_{\text{Palier 2}}\;(235,0\,^\circ\text{C})} \;\ll\; T_{d,\text{P95}}\;(390,0\,^\circ\text{C})$$

### Pourquoi l'alliage standard `SAC305` ($\text{Sn}_{96,5}\text{Ag}_{3,0}\text{Cu}_{0,5}$) est formellement banni au profit du `SN100C` ($\text{Sn-0,7Cu-0,05Ni+Ge}$)
1. **Écart franc de $+70,4\text{ K}$ avec l'Indium ($227,0\,^\circ\text{C}$ vs $156,6\,^\circ\text{C}$) :** contre $217\,^\circ\text{C}$ (pâteux dès $217\,^\circ\text{C}$) pour le `SAC305`, le `SN100C` est un eutectique franc à fusion nette à $227,0\,^\circ\text{C}$. Au Palier 1 ($165 \pm 5\,^\circ\text{C}$), la pression de vapeur et la mobilité de l'étain sont nulles : l'indium pur ($99,99\,\%$) s'écoule sans dissoudre les billes BGA sous-jacentes.
2. **Zéro Argent ($\text{Ag}^+$) bactéricide au Palier 3A :** les ions argent $\text{Ag}^+$ libérés en milieu sulfurique acide sont de puissants biocides membranaires pour les archées thermoacidophiles. Comme le démontre `ouroboros_kinetics_sim.py`, des traces résiduelles de brasure `SAC305` ($3,0\,\%\text{ Ag}$) font chuter l'extraction du cuivre à $48\text{ h}$ de **$99,6\,\%$ à $\sim 64,8\,\%$**. Le `SN100C` ($0,00\,\%\text{ Ag}$, stabilisé par $500\text{ ppm}$ de $\text{Ni}$ et $60\text{ ppm}$ de $\text{Ge}$) est biologiquement neutre pour *Sulfolobus metallicus*.
3. **Tenue au fluage à $90\,^\circ\text{C}$ :** la microstructure interométallique fine $(\text{Cu,Ni})_6\text{Sn}_5$ stabilisée au germanium bloque la croissance fragile de $\text{Cu}_3\text{Sn}$ (cavités de Kirkendall) pendant $85\,000\text{ h}$ à $T_j = 93,5\,^\circ\text{C}$.

---

## 2. Matrice des Substances Interdites (« Blacklist DfB ») & Substituts Qualifiés

Tout sous-traitant PCB ou EMS doit signer un certificat de conformité matière (*Certificate of Conformance* — CoC) interdisant strictement les composés suivants :

| Famille Chimique / Composant Banni | Seuil Maximal Toléré | Raison du Rejet Biophysique / Métallurgique | Substitut Qualifié `LEMURIA BLADE-X` |
| :--- | :--- | :--- | :--- |
| **Retardateurs bromés / chlorés (TBBPA, PVC)** | $\text{Br} < 600\text{ ppm}$, $\text{Cl} < 600\text{ ppm}$, $\text{Br+Cl} < 900\text{ ppm}$ | Relargage de $\text{Br}^-/\text{HBr}$ lysant la membrane de *Sulfolobus* (chute rendement Cu à $< 1\,\%$) et dioxines si chauffé | Stratifié **Isola P95** + Vernis **Taiyo PSR-4000 GP01 HF** (ignifugation minérale $\text{Al(OH)}_3$ / phosphinates liés) |
| **Boîtiers plastiques BGA surmoulés (EMC)** | **$0,0\text{ g}$** sur les $132$ ASICs SHA-256 | L'époxy chargée silice à $85\,\%$ empêche l'accès direct au die ($\theta_{jc} \times 6$) et génère une boue non clivable | **Bare-Die Flip-Chip $3\text{ nm}$** direct sur pads ENEPIG + dissipateur Cu OFHC pressé |
| **Underfill époxy capillaire permanent** | **$0,0\text{ g}$** sous matrice ASIC | Empêche le dépopulement centrifuge à $235\,^\circ\text{C}$ (arrachement des pads cuivre) | **Zéro underfill** (pression axiale Belleville maintenue) ou *corner-dots* thermoplastiques clivables à $205\,^\circ\text{C}$ |
| **Pâtes thermiques silicones (PDMS / ZnO)** | **$0,0\text{ g}$** dans toute la cuve | Empoisonnement irréversible des surfaces avant soudure/biolixiviation et pollution de l'ester polyol | Préforme laminée d'**Indium pur $99,99\,\%$ ($100\,\mu\text{m}$)** désoxydée, mouillée sous compression |
| **Brasures au Plomb ou à l'Argent (`SnPb`, `SAC305`)** | $\text{Pb} < 100\text{ ppm}$, $\text{Ag} < 100\text{ ppm}$ | Toxicité $\text{Pb}^{2+}$ aquifère + effet bactéricide $\text{Ag}^+$ sur le bioréacteur à $65\,^\circ\text{C}$ | Eutectique **`SN100C`** ($\text{Sn-0,7Cu-0,05Ni-0,006Ge}$, Nihon Superior) avec flux sans halogène `ROL0` |
| **Condensateurs électrolytiques liquides (Alu)** | **$0$ pièce** sur la carte | Assèchement en $< 12\,000\text{ h}$ à $90\,^\circ\text{C}$ + solvants organiques/borates polluant le bain ester | Céramiques MLCC **`X8R` $150\,^\circ\text{C}$** ($\text{BaTiO}_3$) + **Tantale Polymère HT $150\,^\circ\text{C}$** (KEMET T598/T541) |
| **Encre sérigraphique époxy & Frein-filet liquide** | **$0,0\text{ g}$** | Micro-plastiques/acrylates insolubles dans les bains hydrométallurgiques | **Gravure laser directe** dans ouvertures cuivre/LPI + rondelles frein mécaniques **Nord-Lock Inox A4** |

---

## 3. Spécification Chimique & Cinétique des 4 Paliers de Raffinage Souterrain

### Palier 0 ($80\,^\circ\text{C}$, $6\text{ min}$) — Récupération Fermée du Film d'Ester Polyol
- **Entrée :** Lame extraite du `POD-125` après $90\text{ s}$ d'égouttage gravitaire au-dessus du bain à $90\,^\circ\text{C}$ (viscosité cinématique $\nu = 3,8\text{ cSt} \implies$ film résiduel limité à $\sim 14,5\text{ g}$).
- **Procédé :** Pulvérisation en chambre fermée d'un solvant bio-sourcé léger à bas point d'ébullition (acétate d'éthyle ou éthanol anhydre redistillé sous vide partiel à $65\,^\circ\text{C}$, recyclé à $> 99,5\,\%$), suivi d'une percolation de l'ester récupéré sur cartouche de **Biochar activé** pour piéger les acides organiques ($\text{TAN} < 0,05\text{ mg KOH/g}$).
- **Sortie :** $14,38\text{ g}$ d'ester polyol régénéré, surface PCB sèche exempte de film lipidique (indispensable pour ne pas hydrophober le broyat au Palier 3A).

### Palier 1 ($165,0 \pm 3,0\,^\circ\text{C}$, $\text{N}_2 < 30\text{ ppm }\text{O}_2$, $12\text{ min}$) — Dépose Mécanique & Refusion Capillaire de l'Indium
- **Mécanisme :** Déverrouillage automatisé des écrous Inox A4 / rondelles Belleville du collecteur thermique ($410,0\text{ g}$ de PEEK + Inox 316L/A4 + raccords Stäubli SPT08 déposés intacts en $90\text{ s}$). Passage en étuve azote légèrement activée (traces de vapeur d'acide formique $\text{HCOOH}$ à $0,5\,\%\text{ vol.}$ réduisant instantanément la peau nanométrique d'$\text{In}_2\text{O}_3$ en formiate volatil sans résidu ionique) :
  $$\text{In}_2\text{O}_3\text{(s)} + 6\,\text{HCOOH(g)} \xrightarrow{165\,^\circ\text{C}} 2\,\text{In(l)} + 3\,\text{H}_2\text{O(g)} + 3\,\text{CO}_2\text{(g)} + 3\,\text{CO(g)} \quad (\text{assisté sous balayage }\text{N}_2)$$
- **Séparation :** À $165\,^\circ\text{C}$ ($+8,4\text{ K}$ au-dessus de $T_{f,\text{In}} = 156,6\,^\circ\text{C}$, viscosité $\mu_{\text{In}} \approx 1,75\text{ mPa}\cdot\text{s}$), les $1\,140,0\text{ g}$ de dissipateurs en cuivre poreux OFHC sont soulevés verticalement ; l'indium liquide est drainé par rainures capillaires en graphite vers un creuset récepteur (**$6,956\text{ g} / 6,970\text{ g}$ récupérés, soit $99,8\,\%$ à une pureté de $99,99\,\%$**, directement relaminable en feuille de $100\,\mu\text{m}$). La brasure `SN100C` ($T_f = 227,0\,^\circ\text{C}$) demeure $100\,\%$ solide ($62\text{ K}$ de marge sous liquidus).

### Palier 2 ($235,0 \pm 3,0\,^\circ\text{C}$, Tambour Centrifuge Inerte $\text{N}_2$, $450\text{ tr/min}$, $4\text{ min}$) — Dépopulement `SN100C`
- **Mécanisme :** La carte nue de ses dissipateurs est montée verticalement dans un rotor chauffé par infrarouge court sous $\text{N}_2$ à $235,0\,^\circ\text{C}$ ($+8,0\text{ K}$ au-dessus de $T_{f,\text{SN100C}}$, mais $+25\text{ K}$ au-dessus de $T_g$ sans jamais approcher $T_d = 390\,^\circ\text{C}$). L'accélération radiale ($a_c = \omega^2 R \approx 45\,g$ à $R = 0,20\text{ m}$) vainc la tension superficielle de l'étain fondu ($\gamma \approx 0,54\text{ N/m}$) et éjecte proprement :
  - $38,04\text{ g}$ d'alliage `SN100C` collecté en gouttière annulaire ($98,8\,\%$) ;
  - les **$132$ dies nus Silicium $3\text{ nm}$** ($15,80\text{ g}$), les **$32$ FETs GaN `EPC2053` + FPGA** ($14,20\text{ g}$) et les **condensateurs X8R/Tantale** ($162,0\text{ g}$), amortis dans un panier maillé en PEEK pour tri optique automatisé.

### Palier 3A ($65,0 \pm 1,5\,^\circ\text{C}$, $\text{pH } 1,70$, $48\text{ h}$) — Bioréacteur Thermophile *Sulfolobus metallicus* (Cuivre 10 Couches)
- **Préparation mécanique :** Le stratifié nu Isola P95 ($910,9\text{ g}$ contenant $618,4\text{ g}$ de cuivre interne/externe + traces ENEPIG) est cisaillé puis broyé sous eau à $D_{80} \approx 650\,\mu\text{m}$ pour délameler les $10$ couches et exposer les tranches des $4$ plans massifs de cuivre $4\text{ oz}$ ($140\,\mu\text{m}$).
- **Stœchiométrie bio-catalytique :** En réacteur agité chauffé gratuitement à **$65,0\,^\circ\text{C}$** par un échangeur à plaques piqué sur le collecteur d'ester à $90\,^\circ\text{C}$ des lames voisines en service (densité de pulpe $10\,\%\text{ m/v}$, aération enrichie $1,5\,\%\text{ CO}_2$ pour la croissance autotrophe de l'archée, $[\text{Fe}_{\text{tot}}] = 9\text{ g/L}$) :
  $$4\,\text{Fe}^{2+} + \text{O}_2 + 4\,\text{H}^+ \xrightarrow{\text{Sulfolobus metallicus }(65\,^\circ\text{C},\;E_a = 54,5\text{ kJ/mol})} 4\,\text{Fe}^{3+} + 2\,\text{H}_2\text{O} \quad (\text{cinétique }\times 9,38\text{ vs }30\,^\circ\text{C})$$
  $$\text{Cu}^0\text{(s)} + 2\,\text{Fe}^{3+}\text{(aq)} \longrightarrow \text{Cu}^{2+}\text{(aq)} + 2\,\text{Fe}^{2+}\text{(aq)} \quad (\Delta E^\circ = +0,43\text{ V})$$
- **Électrodéposition (Electrowinning) :** Le lixiviat riche en $\text{CuSO}_4$ ($\sim 38\text{ g/L }\text{Cu}^{2+}$) alimente en boucle fermée une cellule d'électrolyse à membrane régénérant l'acide sulfurique tout en déposant **$615,93\text{ g}$ de cuivre cathodique Grade A à $99,99\,\%$** ($99,6\,\%$ d'extraction en $48\text{ h}$, consommation électrique $1,27\text{ kWh/lame}$), prêt à être électrodéposé en feuilles ED pour les futurs PCB ! L'or ($0,039\text{ g}$) et le palladium ($0,049\text{ g}$) de l'ENEPIG restent quantitativement insolubles dans le résidu solide.

### Palier 3B ($55,0 \pm 2,0\,^\circ\text{C}$, $\text{pH } 10,5$, $24\text{ h}$) — Lixiviation Alcaline Douce Sans Cyanure (*GlyCat* : Or & Palladium)
- **Mécanisme :** Le gâteau solide lavé (débarrassé à $99,6\,\%$ de son cuivre, ne laissant que les paillettes sub-microniques d'$\text{Au}$ et $\text{Pd}$ sur la silice/résine) passe dans une solution aqueuse de **glycine $0,5\text{ M}$** ($\text{NH}_2\text{CH}_2\text{COOH}$, acide aminé comestible, non volatil et recyclable) ajustée à $\text{pH } 10,5$ ($\text{NaOH}$) avec $0,5\text{–}1,0\,\%$ de $\text{H}_2\text{O}_2$ (catalysée par les traces résiduelles de $\text{Cu}(\text{gly})_2$ !) :
  $$4\,\text{Au}^0 + 8\,\text{NH}_2\text{CH}_2\text{COO}^- + \text{O}_2 + 2\,\text{H}_2\text{O} \xrightarrow{55\,^\circ\text{C}} 4\,\big[\text{Au}(\text{NH}_2\text{CH}_2\text{COO})_2\big]^- + 4\,\text{OH}^-$$
- **Récupération :** Adsorption sur charbon actif de noix de coco (ou résine échangeuse d'ions sélective), élution et réduction donnant **$99,2\,\%$ de l'Or** et **$98,6\,\%$ du Palladium** en $24\text{ h}$, tandis que le bain de glycine appauvri est intégralement recirculé.

### Palier 4 ($25\,^\circ\text{C}$) — Upcycling Minéral de la Trame Fibre de Verre E-Glass en Béton Projeté Géopolymère
- **Mécanisme :** La pulpe finale rincée à neutralité ($180,5\text{ g}$ de micro-fibres de verre E-glass $\text{SiO}_2\text{-Al}_2\text{O}_3\text{-CaO}$ + $110,7\text{ g}$ de poudre thermodurcie P95 totalement exempte de brome et de métaux lourds, vérifiée par test de lixiviation `TCLP / AS 4439.3`) est incorporée à hauteur de $8\text{ à }12\,\%$ massique dans un liant géopolymère alcali-activé (cendres volantes / métakaolin + silicate de sodium).
- **Usage sur site :** Projeté en *Shotcrete* fibré bas-carbone pour consolider les parois rocheuses de la galerie minière à $-25\text{ m}$ (gain de résistance en flexion $+18\text{–}24\,\%$ grâce au pontage micro-fibreux E-glass). **Zéro mise en décharge.**

---

## 4. Synthèse Comptable Certifiée par Lame (`LEMURIA BLADE-X TERRA`)

- **Masse totale d'une lame équipée :** $2\,713,04\text{ g}$
- **Réemploi mécanique direct sans chimie (Palier 1 : Cu OFHC poreux + PEEK/Inox + Indium) :** $1\,556,96\text{ g}$ (**$57,4\,\%$ de la lame réassemblée telle quelle !**)
- **Raffinage hydrométallurgique & métallurgique doux (Paliers 2, 3A, 3B) :** $858,32\text{ g}$ (**taux de récupération des métaux stratégiques : $99,77\,\%$**)
- **Valorisation minérale géopolymère (Palier 4) :** $286,42\text{ g}$
- **Masse totale bouclée :** **$2\,701,70\text{ g} / 2\,713,04\text{ g}$ ($\mathbf{99,58\,\%}$)** — perte résiduelle non récupérée limitée à $11,34\text{ g/lame}$ (fines de filtration et humidité liée).
- **Dépense électrique totale de dé-fabrication :** **$2,62\text{ kWh}_{\text{e}}\text{/lame}$** (dont $1,27\text{ kWh}_{\text{e}}$ pour l'électrodéposition du cuivre pur), assistée par **$3,80\text{ kWh}_{\text{th}}$ de chaleur fatale gratuite** prélevée sur le bain à $90\,^\circ\text{C}$, évitant **$\sim 14,8\text{ kg }\text{CO}_2\text{e/lame}$** par rapport à une fonderie pyrométallurgique secondaire.
