# FICHE FINANCIÈRE & INDUSTRIELLE — FP-08 : CHIFFRAGE NRE, CAPEX PAR VOLUME (`25 kW` $\to$ `50 MW`), CRÉDIT MATIÈRE *OUROBOROS* & MODÈLE TCO 10 ANS

- **Document ID :** `LEM-FIN-FP-08` (Modèle d'Industrialisation Fabless Grand Sydney / NSW, Fiscalité R&D & TCO 10 Ans — Révision 1.0)
- **Réconciliation Source :** Réconcilié au centime près avec la nomenclature `bom_avl_master_rev1.csv` du Lot 4 ($3\,841,47\text{ \$/lame}$ en Proto $5\text{u}$ ; $2\,211,72\text{ \$/lame}$ en Pilote $200\text{u}$) et l'audit matière `ouroboros_dfb_audit.json` des Lots 2 & 9 ($2\,713,04\text{ g/lame}$).
- **Convention Monétaire :** Chiffrage principal en **USD** doublé en **AUD** au taux budgétaire de référence $1,00\text{ USD} = 1,52\text{ AUD}$. *(Note : les estimations du crédit d'impôt ATO R&D Tax Incentive à $43,5\,\%$ et des subventions NSW TechVouchers sont indicatives et doivent être confirmées avec un expert-comptable agréé en Australie selon l'éligibilité et le plafond de chiffre d'affaires $< 20\text{ M AUD}$.)*

---

## 1. Décomposition du Coût Unitaire Lame par Échelle de Production (`5` $\to$ `10 000` Lames)

| Jalon Industriel | Volume Lames | Puissance IT | BOM Matière AVL (`USD`) | Assemblage EMS & FAT 90°C (`USD`) | Coût Unitaire Livré (`USD` / `AUD`) | Crédit Fin de Vie *Ouroboros* (`USD`) | Coût Net Cycle de Vie Lame (`USD`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Phase A · Proto Labo (TRL 4–5)** | $5$ | $25\text{ kW}$ | $\$3\,841,47$ | $\$480,00$ | **$\$4\,321,47$** (`6 569 A$`) | $-\$430,21$ | **$\$3\,891,26$** |
| **Phase B · Pilote Mine (TRL 7)** | $200$ | $1,0\text{ MW}$ | $\$2\,211,72$ | $\$185,00$ | **$\$2\,396,72$** (`3 643 A$`) | $-\$430,21$ | **$\$1\,966,51$** |
| **Phase C1 · Série + MPW (TRL 8)** | $2\,000$ | $10,0\text{ MW}$ | $\$1\,769,52$ | $\$135,00$ | **$\$1\,904,52$** (`2 895 A$`) | $-\$430,21$ | **$\$1\,474,31$** |
| **Phase C2 · Mine Pleine (TRL 9)** | $10\,000$ | $50,0\text{ MW}$ | $\$1\,459,78$ | $\$105,00$ | **$\$1\,564,78$** (`2 378 A$`) | $-\$430,21$ | **$\$1\,134,57$** |

---

## 2. Budget Consolidé Clé-en-Main par Phase (Incluant NRE, Pods Inox 316L, Portique & Raffinerie *Ouroboros*)

| Poste Budgétaire Consolidé | Phase A · Proto `25 kW` (`5` lames) | Phase B · Pilote `1,0 MW` (`200` lames) | Phase C1 · Série `10 MW` (`2 000` lames) | Phase C2 · Mine `50 MW` (`10 000` lames) |
| :--- | :---: | :---: | :---: | :---: |
| **1. Sous-Total Lames Livrées & Testées FAT** | $\$21\,607$ | $\$479\,344$ | $\$3\,809\,040$ | $\$15\,647\,800$ |
| **2. Frais Fixes NRE, Outillages, Masques MPW & Certif.** | $\$14\,800$ | $\$38\,500$ | $\$295\,000$ *(incl. MPW 3nm)* | $\$420\,000$ |
| **3. Pods Inox 316L, Ester Polyol, Portique & Unité Ouroboros** | $\$12\,400$ | $\$164\,000$ | $\$1\,320\,000$ | $\$5\,850\,000$ |
| **CAPEX BRUT TOTAL (`USD`)** | **$\$48\,807$** | **$\$681\,844$** | **$\$5\,424\,040$** | **$\$21\,917\,800$** |
| **CAPEX BRUT TOTAL (`AUD` @ 1,52)** | **`74 187 A$`** | **`1 036 403 A$`** | **`8 244 541 A$`** | **`33 315 056 A$`** |
| *(-) Crédit Fiscal R&D ATO Estimé (43,5 % sur part éligible)* | $-\$19\,533$ *(92% élig.)* | $-\$183\,893$ *(62% élig.)* | $-\$188\,757$ *(MPW seul)* | $\$0$ *(0% supposé)* |
| *(-) Subvention Co-Financée NSW TechVouchers* | $-\$9\,800$ | $\$0$ | $\$0$ | $\$0$ |
| **TRÉSORERIE NETTE IMMOBILISÉE (`USD` / `AUD`)** | **$\$19\,475$** (`29 601 A$`) | **$\$497\,951$** (`756 885 A$`) | **$\$5\,235\,283$** (`7,96 M A$`) | **$\$21\,917\,800$** (`33,32 M A$`) |
| **CAPEX Brut / Net par kW IT Installé (`USD/kW`)** | $\$1\,952$ / $\$779\text{ /kW}$ | **$\$682$ / $\$498\text{ /kW}$** | **$\$542$ / $\$524\text{ /kW}$** | **$\$438\text{ /kW}$** |

---

## 3. Grand-Livre de Récupération Économique *Ouroboros* en Fin de Cycle (`$430,21` Net / Lame)

Contrairement à une carte COTS bromée/moulée dont la valeur résiduelle à la ferraille plafonne autour de $\sim \$35$, le démontage sans colle au Palier 1 permet de **réemployer directement les sous-ensembles mécaniques et fluidiques les plus coûteux de la BOM** :
- **Dissipateurs mousse Cu OFHC frittés (`132×`, neuf $\$191,40$) :** crédit net de réemploi **$\$168,43$** ($88\,\%$ après décapage citrique et re-flash $\text{Ni/Au}$).
- **Raccords Dry-Break Stäubli `SPT08` Inox 316L (`2×`, neuf $\$152,00$) :** crédit net **$\$130,72$** ($86\,\%$ après remplacement préventif des joints FFKM).
- **Collecteur/Glissières Victrex PEEK 450G + Piles Belleville/Nord-Lock (neuf $\$102,50$) :** crédit net **$\$87,13$** ($85\,\%$).
- **Corps cuivre connecteur Barklip $150\text{ A}$ (neuf $\$42,00$) :** crédit net **$\$27,30$**.
- **Métaux purs raffinés sur site (Cuivre $99,992\,\%$ $\$6,90$ + Indium 4N & `SN100C` $\$8,34$ + Or/Pd *GlyCat* $\$5,15$) + Passifs HT & Shotcrete évité ($\$14,80$) :** **$\$35,19$**.
- **Moins coût complet d'opération de dé-fabrication (`2,62 kWh` + réactifs nets + QC ICP-MS) :** **$-\$18,56\text{/lame}$**.
- **Crédit net certifié par lame :** **$\$430,21$ (`653,92 A$`)**, soit **$19,45\,\%$ du coût matière BOM 200u récupéré** ($\mathbf{\$86\,042}$ sur un module de $1,0\text{ MW}$).

---

## 4. Comparaison TCO & VAN 10 Ans (`1,0 MW IT`, $8\,600\text{ h/an}$, Taux d'Actualisation $8\,\%$)

Sous hypothèses constantes de référence (*hashprice* $\$52\text{/PH/s/j}$, électricité VRE $\$0,042\text{/kWh}$, valorisation exergie thermique $\$0,085\text{/kWh}_{\text{ex}}$, prime réseau AEMO Fast-FCAS $\$38\text{/kW/an}$) :
- **EBITDA opérationnel annuel `BLADE-X` ($1,0\text{ MW}$, $85,54\text{ PH/s}$ à $11,69\text{ J/TH}$, $\text{PUE} = 1,014$) :** **$\$1\,402\,150\text{/an}$** (Revenus : Hash $\$1\,593\,955$ + Exergie $90\,^\circ\text{C}$ $\$150\,952$ + FCAS $\$38\,000$ ; OPEX : Élec $-\$366\,257$ + Maint. $-\$14\,500$).
- **EBITDA opérationnel annuel `COTS Hydro` ($1,0\text{ MW}$, $72,46\text{ PH/s}$ à $13,8\text{ J/TH}$, bain $60\,^\circ\text{C}$, $\text{PUE} = 1,065$) :** **$\$1\,003\,005\text{/an}$**, pénalisé en outre par **deux remplacements matériels complets** aux Années 5 et 9 ($-\$273\,000$ chacun) dus à l'assèchement des condensateurs liquides ($\sim 38\,000\text{ h}$).
- **Remboursement du surcoût CAPEX initial :** le surcoût brut non subventionné de `BLADE-X` face au COTS ($+\$291\,844$, soit $\$681\,844$ vs $\$390\,000$) est intégralement remboursé en **$8,8\text{ mois}$** grâce au gain d'EBITDA de $+\$399\,145\text{/an}$ (et en seulement **$3,2\text{ mois}$** après crédit R&D australien !).
- **Valeur Actuelle Nette (VAN / NPV à $8\,\%$ sur 10 ans) :** **$\$8\,750\,214$** pour `BLADE-X` sans aucune aide fiscale (**$\$8\,934\,108$** avec R&D Tax Offset) contre **$\$6\,017\,876$** pour le parc COTS Hydro — soit un **avantage net actualisé de $+\$2\,732\,338$ par mégawatt installé**.
