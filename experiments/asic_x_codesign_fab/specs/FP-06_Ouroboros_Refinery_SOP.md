# FICHE PROCESS INDUSTRIELLE — FP-06 : USINE INVERSE DE DÉ-FABRICATION & RAFFINAGE HYDROMÉTALLURGIQUE *OUROBOROS* (`1 MW` $\to$ `50 MW`)

- **Document ID :** `LEM-REF-FP-06` (Gamme Opératoire de Dé-Fabrication Robotisée & Hydrométallurgie Douce — Révision 1.0)
- **Produit Entrant :** Lame `LEMURIA BLADE-X TERRA REV 1.0` en fin de cycle de service ($85\,000\text{ h}$ nominal, masse sèche de référence $2\,713,04\text{ g} + 13,22\text{ g}$ de film d'ester polyol après égouttage $90\text{ s}$ à $90\,^\circ\text{C}$)
- **Partenaires Scientifiques & Industriels Cibles (NSW / Australie) :** **UNSW SMaRT Centre (Kensington)** pour la cellule micro-usine e-waste & géopolymères, licence procédé alcalin sans cyanure **GlyCat** (Curtin / Mining & Process Solutions) et ingénierie cuves Inox 316L `AS 1210`.
- **Performance Système Modélisée (`ouroboros_plant_sizing_sim.py`) :**
  - **Taux global de valorisation matière en boucle fermée :** **$\sim 99,58\,\%$** ($2\,701,7\text{ g} / 2\,713,0\text{ g}$), dont **$57,4\,\%$ ($1\,557\text{ g}$) réemployés mécaniquement sans aucune dissolution chimique** et **$\sim 99,77\,\%$ de récupération sur les métaux stratégiques** ($\text{Cu, In, Sn, Ni, Au, Pd}$).
  - **Compacité souterraine remarquable :** même pour un site minier géant de **$50\text{ MW}$** ($10\,000$ lames installées, soit $\sim 2\,000\text{ lames/an}$ ou $6,67\text{ lames/jour}$ sur une rotation prudente de $5\text{ ans}$), le bioréacteur *Sulfolobus* complet ne mesure que **$162\text{ Litres}$** ($12,1\text{ L}$ pour un site pilote de $1\text{ MW}$ !) et ne consomme en moyenne que **$700\text{ W}_{\text{e}}$ continus** ($14\text{ W}_{\text{e}}$ pour $1\text{ MW}$), chauffés gratuitement par **$1,06\text{ kW}_{\text{th}}$** prélevés sur le collecteur d'ester à $90\,^\circ\text{C}$.

---

## 1. Dimensionnement Multi-Échelle de la Micro-Raffinerie Souterraine (`0,1 MW` à `50 MW`)

Les estimations de dimensionnement ci-dessous supposent une rotation préventive de $20\,\%$ du parc par an ($5\text{ ans}$, $300\text{ j/an}$ opérés, temps de séjour $48\text{ h}$ en bioréacteur CSTR à $10\,\%\text{ m/v}$ de densité de pulpe et remplissage cuve à $75\,\%$) :

| Échelle Site IT | Parc Installé | Flux Fin de Vie | Cuve *Sulfolobus* ($65\,^\circ\text{C}$) | Cuve *GlyCat* ($55\,^\circ\text{C}$) | Courant *Electrowinning* | Charge Élec. Moyenne | Cuivre Pur + Réemployé | Or + Pd Régénérés | *Shotcrete* Mine Produit |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$0,1\text{ MW}$** | $20$ lames | $4\text{ /an}$ | $12,1\text{ L}$ (Batch) | $2,0\text{ L}$ | $0,4\text{ A}_{\text{DC}}$ | $1\text{ W}_{\text{e}}$ | $7,1\text{ kg/an}$ | $0,34\text{ g/an}$ | $11\text{ kg/an}$ |
| **$1,0\text{ MW}$** | $200$ lames | $40\text{ /an}$ ($0,13\text{/j}$) | **$12,1\text{ L}$** | **$2,0\text{ L}$** | **$3,7\text{ A}_{\text{DC}}$** | **$14\text{ W}_{\text{e}}$** | **$70,2\text{ kg/an}$** | **$3,48\text{ g/an}$** | **$0,11\text{ t/an}$** |
| **$10,0\text{ MW}$** | $2\,000$ lames | $400\text{ /an}$ ($1,33\text{/j}$) | **$32,4\text{ L}$** | **$2,0\text{ L}$** | **$36,8\text{ A}_{\text{DC}}$** | **$140\text{ W}_{\text{e}}$** | **$701,9\text{ kg/an}$** | **$34,8\text{ g/an}$** | **$1,15\text{ t/an}$** |
| **$50,0\text{ MW}$** | $10\,000$ lames | $2\,000\text{ /an}$ ($6,67\text{/j}$) | **$162,0\text{ L}$** | **$8,0\text{ L}$** | **$184,2\text{ A}_{\text{DC}}$** | **$700\text{ W}_{\text{e}}$** | **$3\,509,6\text{ kg/an}$** | **$174,0\text{ g/an}$** | **$5,73\text{ t/an}$** |

---

## 2. Gamme Opératoire Inverse : Les 12 Postes de la Micro-Raffinerie (`OUR-01` à `OUR-12`)

### OUR-01 · Réception Portique, Lecture Passeport UID & Diagnostic Santé Silicium
- Lecture du code laser `UID:LEM-BLADEX-10L-R1-xxxx` et interrogation de la boîte noire FPGA (`fault_code_latched`) : identification exacte des domaines sains (orientés vers le *re-binning* secondaire au Palier 2) et pesée d'entrée comparée à la masse sèche initiale (`MEC-06`).

### OUR-02 · Palier 0 ($80\,^\circ\text{C}$, Chambre Fermée Sous Vide Partiel, $6\text{ min}$) — Dégraissage & Régénération Ester
- Aspersion en enceinte close d'acétate d'éthyle bio-sourcé tiède ($60\,^\circ\text{C}$) dissolvant les $13,22\text{ g}$ de film d'ester polyol retenus dans les pores de cuivre OFHC.
- Évaporation flash sous vide partiel ($180\text{ mbar}$, $68\,^\circ\text{C}$) : le solvant distillé est condensé et recirculé à $> 99,4\,\%$ (perte d'appoint limitée à $1,85\text{ g/lame}$), tandis que l'ester polyol purifié percole sur une colonne de **Biochar activé** (neutralisation $\text{TAN} < 0,03\text{ mg KOH/g}$, filtration $1\,\mu\text{m}$) avant retour direct vers la réserve des cuves `POD-125`.

### OUR-03 · Démontage Mécanique Automatisé Sans Colle (PEEK, `SPT08`, Piles Belleville)
- Broche robotisée dévissant à sec les fixations Nord-Lock Inox A4 du capot-collecteur Victrex PEEK 450G, des 2 raccords Stäubli `SPT08`, de la bague ISO $\varnothing 22\text{ mm}$ et des $66$ pontets à rondelles Belleville (**$410,0\text{ g}$ déposés en $90\text{ s}$**, lavés aux ultrasons et contrôlés dimensionnellement pour réemploi direct à $99,9\,\%$).

### OUR-04 · Palier 1 ($165,0 \pm 2,5\,^\circ\text{C}$, Étuve $\text{N}_2 + 0,5\,\%\text{ HCOOH}$, $12\text{ min}$) — Drainage Capillaire de l'Indium Pur 4N
- La carte portant ses $132$ dissipateurs Cu OFHC posés libres sur leurs joints d'indium entre dans l'étuve inerte ($\text{O}_2 < 25\text{ ppm}$) dopée à $0,5\,\%\text{ vol.}$ de vapeur d'acide formique ($0,42\text{ g/lame}$ réduisant tout film d'$\text{In}_2\text{O}_3$).
- À **$165,0\,^\circ\text{C}$** ($+8,4\text{ K}$ au-dessus de $T_{f,\text{In}} = 156,6\,^\circ\text{C}$, mais **$62,0\text{ K}$ sous le liquidus `SN100C` de $227,0\,^\circ\text{C}$** !), un peigne robotisé soulève verticalement les $132$ blocs de mousse de cuivre OFHC (**$1\,140,0\text{ g}$** intacts grâce à la barrière flash $\text{Ni/Au}$ de `THM-01`), tandis que l'indium liquide ($\mu = 1,75\text{ mPa}\cdot\text{s}$) s'écoule par gouttière graphite chauffée vers une lingotière sous azote (**$6,956\text{ g}$ collectés à $99,990\,\%$ de pureté**, prêts à être relaminés en bande de $100\,\mu\text{m}$).

### OUR-05 · Palier 2 ($235,0 \pm 2,5\,^\circ\text{C}$, Rotor Centrifuge $\text{N}_2$ $450\text{ tr/min}$, $4\text{ min}$) — Dépopulement `SN100C`
- À $200\,^\circ\text{C}$ pendant la montée IR courte sous $\text{N}_2$, les 4 micro-points d'angle thermoplastiques clivables (`EMS-11`) perdent toute cohésion mécanique.
- À **$235,0\,^\circ\text{C}$**, la mise en rotation à $450\text{ tr/min}$ ($45\,g$) sépare instantanément par force centrifuge :
  1. **$38,04\text{ g}$ d'eutectique liquide `SN100C`** projeté sur la couronne collectrice refroidie (analysé ICP-OES puis ré-atomisé en poudre Type 4/5) ;
  2. les **$132$ Bare-Die $3\text{ nm}$**, les **$48$ FETs GaN `EPC2053`**, le **FPGA**, les **$65$ isolateurs/clamps** et les **$144$ passifs `X8R`/Tantale/Inductances**, réceptionnés intacts dans un panier annulaire amorti en maille PEEK.

### OUR-06 · Tri Optique IA Haute Cadence & Re-Qualification Secondaire des Composants
- Vision industrielle + testeur à pointes automatisé triant les composants dépopulés : les inductances ferrite HT, condensateurs tantale/X8R sains et dies fonctionnels alimentent une filière de seconde vie (micro-chauffages domestiques *BitTerrarium™* / *BitPlant™* basse puissance $17\text{–}140\text{ W}$ !), tandis que les puces hors tolérances rejoignent le lot de raffinage silicium/tantale.

### OUR-07 · Cisaillage & Broyage Humide Fermé du Stratifié Nu 10 Couches (`Isola P95` + Cuivre $911\text{ g}$)
- Le PCB intégralement dépopulé ($911,07\text{ g}$, ne contenant plus que du cuivre pur $618,4\text{ g}$, le tri-couche ENEPIG $\text{Ni/Pd/Au}$ $1,47\text{ g}$, la fibre E-glass $180,5\text{ g}$ et la résine P95 sans halogène $110,7\text{ g}$) est fragmenté sous brouillard d'eau distillée MOF-303 dans un broyeur à couteaux carbure avec tamis de classification **$D_{80} = 650\,\mu\text{m}$** (zéro émission de poussière siliceuse aérienne, délaminage complet exposant les tranches des 4 plans de cuivre $4\text{ oz}$).

### OUR-08 · Palier 3A ($65,0 \pm 1,0\,^\circ\text{C}$, $\text{pH } 1,70$, $48\text{ h}$) — Biolixiviation Thermophile *Sulfolobus metallicus*
- Introduction dans la cuve CSTR en Inox 316L double enveloppe (maintenue gratuitement à **$65,0\,^\circ\text{C}$** par échangeur piqué sur le retour d'ester à $90\,^\circ\text{C}$, densité de pulpe $10\,\%\text{ m/v}$ soit $9,11\text{ L/lame}$, $[\text{Fe}^{3+}/\text{Fe}^{2+}] = 9,0\text{ g/L}$) :
  - Bullage fin d'air enrichi ($155,1\text{ g }\text{O}_2 + 28,5\text{ g }\text{CO}_2$ par lame) nourrissant la souche autotrophe *Sulfolobus metallicus*.
  - En l'absence totale de brome (`Isola P95`) et d'ions $\text{Ag}^+$ (`SN100C` $0\,\%\text{ Ag}$), **$99,6\,\%$ du cuivre** ($615,93\text{ g}$) et $97,5\,\%$ du nickel chimique passent en solution sous forme de sulfates en **$48\text{ h}$**, laissant l'Or, le Palladium et la fibre de verre intacts en phase solide.

### OUR-09 · Filtration Solide/Liquide & Électrodéposition Cathodique (*Electrowinning* Cuivre $99,992\,\%$)
- Séparation sur filtre-presse automatique + lavage à contre-courant par **$1,88\text{ L/lame}$** d'eau distillée MOF-303 ($EC = 0\,\mu\text{S/cm}$).
- Le filtrat riche en $\text{CuSO}_4$ traverse la cellule d'électrodéposition à anode dimensionnellement stable ($\text{IrO}_2\text{/Ti}$, $V_{\text{cell}} = 2,05\text{ V}$, rendement faradique $94\,\%$, charge **$552,7\text{ Ah/lame}$** soit seulement **$1,133\text{ kWh}_{\text{e}}\text{/lame}$**) :
  - Dépôt sur cathode mère en inox 316L d'une feuille détachable de **Cuivre Grade A à $99,992\,\%$** ($615,93\text{ g}$) directement livrable au fondeur de feuilles cuivre ED (Lot 3).
  - L'anode régénère simultanément $97,5\,\%$ de l'acide sulfurique ($\text{H}_2\text{SO}_4$ d'appoint limité à **$23,77\text{ g/lame}$**) qui retourne en boucle fermée au bioréacteur `OUR-08` (avec purge périodique d'un sel propre de $\text{NiSO}_4\cdot 6\text{H}_2\text{O}$).

### OUR-10 · Palier 3B ($55,0 \pm 1,5\,^\circ\text{C}$, $\text{pH } 10,5$, $24\text{ h}$) — Lixiviation Alcaline Douce Sans Cyanure (*GlyCat* : Or & Palladium)
- Le gâteau solide lavé ($291,3\text{ g}$ contenant $39\text{ mg}$ d'Or et $49\text{ mg}$ de Palladium exposés) est mis en suspension ($L/S = 3:1$, soit $0,90\text{ L/lame}$) dans le réacteur alcalin chauffé gratuitement à **$55,0\,^\circ\text{C}$** :
  - Solution de **glycine $0,5\text{ M}$** ajustée à $\text{pH } 10,5$ ($2,10\text{ g }\text{NaOH}$) activée par $3,40\text{ g}$ eq. $\text{H}_2\text{O}_2$ et catalysée par les traces résiduelles de ions cuivriques.
  - Extraction sélective en $24\text{ h}$ de **$99,2\,\%$ de l'Or** et **$98,6\,\%$ du Palladium** sous forme de diglycinates solubles ; adsorption sur cartouche de **$4,50\text{ g}$ de charbon actif**, recirculation à $96,5\,\%$ du bain de glycine (appoint net limité à **$1,18\text{ g/lame}$** d'acide aminé comestible !), puis élution/réduction livrant l'éponge d'Or $99,96\,\%$ et le sel de Palladium pour les bains ENEPIG (`OP-13`, Lot 3).

### OUR-11 · Contrôle Analytique de Qualification Boucle Fermée (*Closed-Loop Purity Gates*)
Aucun lot de métal régénéré n'est réinjecté en fabrication amont sans validation ICP-MS / XRF conforme aux seuils suivants (`ouroboros_closed_loop_purity_specs.csv`) :
- **Cuivre cathodique $\to$ Lot 3 :** $\ge 99,990\,\%$ (`Cu-CATH-1`, $\text{Bi} < 1\text{ ppm}$, $\text{Pb} < 2\text{ ppm}$).
- **Indium capillaire $\to$ Lot 7 :** $\ge 99,990\,\%$ (`Grade 4N`, $\text{Sn} < 30\text{ ppm}$, $\text{Cu} < 15\text{ ppm}$).
- **Alliage `SN100C` $\to$ Lot 6 :** $\text{Cu } 0,70 \pm 0,05\,\%$, $\text{Ni } 0,05 \pm 0,01\,\%$, $\text{Ge } 60 \pm 15\text{ ppm}$ (réajusté par dopage maître), $\text{Ag} < 50\text{ ppm}$, $\text{Pb} < 50\text{ ppm}$.
- **Or & Palladium $\to$ Lot 3 ENEPIG :** $\text{Au} \ge 99,95\,\%$, $\text{Pd} \ge 99,80\,\%$.

### OUR-12 · Palier 4 ($25\,^\circ\text{C}$) — Formulation du Béton Projeté Géopolymère (*Mine Shotcrete*) & Test `TCLP`
- La pulpe minérale finale rincée ($286,4\text{ g/lame}$, composée à $62\,\%$ de micro-fibres de verre E-glass $\text{SiO}_2\text{-Al}_2\text{O}_3\text{-CaO}$ et à $38\,\%$ de résine P95 inerte sans halogène) subit un test de lixiviation réglementaire **`TCLP / AS 4439.3`** ($\text{Cu} < 0,5\text{ mg/L}$, $\text{Ni} < 0,1\text{ mg/L}$, $\text{Br}^-/\text{Cl}^-$ non détectés).
- **Formulation optimale pour $1\,000\text{ kg}$ de *Shotcrete* géopolymère souterrain (Dosage optimal à $10,0\,\%\text{ m/m}$, Panneau 3) :**
  - $380\text{ kg}$ de cendres volantes aluminosilicatées Classe F + $160\text{ kg}$ de métakaolin réactif ;
  - $190\text{ kg}$ de solution activatrice alcaline (silicate de sodium $\text{SiO}_2/\text{Na}_2\text{O} = 2,0$ + eau) ;
  - $170\text{ kg}$ de sable siliceux fin ($0\text{–}2\text{ mm}$) ;
  - **$100\text{ kg}$ de pulpe fibreuse E-glass / P95 Ouroboros** (soit le résidu exact de $349$ lames par tonne de béton projeté !).
- **Propriétés mécaniques à 28 jours :** résistance en compression **$f_{ck} = \mathbf{50,7\text{ MPa}}$** ($+10,2\,\%$ vs témoin non fibré à $46,0\text{ MPa}$), résistance en flexion 3-points **$f_{ctm} = \mathbf{6,00\text{ MPa}}$** (**$+25,0\,\%$** grâce au pontage des micro-fissures par les fibres E-glass !) et affaissement au cône *slump* de **$123\text{ mm}$** directement pompable par buse de projection humide pour le soutènement des galeries minières à $-25\text{ m}$. **Déchet ultime mis en décharge : $0,00\text{ kg}$.**
