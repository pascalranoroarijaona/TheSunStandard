# FICHE QUALITÉ & PREUVES FORMELLES — FP-07 : PLAN DE CONTRÔLE AS9100D (PFMEA 25 MODES), INVARIANTS LEAN 4 & COCKPIT INTERACTIF

- **Document ID :** `LEM-QA-FP-07` (Assurance Qualité Industrielle, Métrologie En Ligne & Vérification Formelle — Révision 1.0)
- **Référentiel Qualité :** **AS9100D / EN 9100**, **AIAG-VDA PFMEA**, **IPC-6012F Classe 3**, **IPC-A-610H Classe 3**, **Lean 4 Formal Kernel**
- **Bilan Statistique PFMEA (`PFMEA_Control_Plan_AS9100D.csv` — 25 Modes Critiques) :**
  - **RPN Initial ($S \times O \times D$ sans verrous co-design) :** Moyenne $= \mathbf{148,44}$, Médiane $= \mathbf{160,0}$, Min $= 84$, Max $= \mathbf{270}$ ($\sigma = 42,74$).
  - **RPN Résiduel (après verrous physiques & portes d'inspection 100 %) :** Moyenne $= \mathbf{15,04}$, Médiane $= \mathbf{16,0}$, Min $= 7$, Max $= \mathbf{32}$ ($\sigma = 7,31$) — soit un **abattement moyen du risque de $-89,9\,\%$**, avec $25/25$ modes résiduels strictement sous le seuil de sécurité de $35$.

---

## 1. Les 7 Portes de Contrôle Non-Négociables en Ligne (*100 % Inline Quality Gates*)

1. **Porte QG-1 (Réception Chimique `DFB-00`) :** Spectrométrie XRF systématique sur chaque lot de stratifié Isola P95, vernis Taiyo HF et pot de pâte `SN100C` ($\text{Br+Cl} < 900\text{ ppm}$, $\text{Ag} < 100\text{ ppm}$, $\text{Pb} < 100\text{ ppm}$).
2. **Porte QG-2 (Fondeur PCB Nu 10 Couches `FP-01`) :** AOI interne sur les 8 faces avant pressage, marbre optique laser $100\,\%$ (*Bow & Twist* $\le 0,40\,\%$), test électrique Kelvin 4-fils + Hi-Pot $500\text{ V}_{\text{DC}}$ et coupe micrographique après 3 chocs thermiques à $288\,^\circ\text{C}$ (cuivre fût $\ge 35\,\mu\text{m}$, creux VIPPO $\le 12\,\mu\text{m}$).
3. **Porte QG-3 (Sérigraphie Fine-Pitch `FP-03 EMS-07`) :** SPI 3D résolution $5\,\mu\text{m}$ asservisseur de ligne sur les $19\,008$ micro-dépôts Flip-Chip `SN100C` Type 5 ($2,62\text{ nL} \pm 20\,\%$).
4. **Porte QG-4 (Soudure Bare-Die & GaN `FP-03 EMS-12`) :** Tomographie **Rayons X 3D (AXI)** à $100\,\%$ des $132$ dies nus $3\text{ nm}$ et $48$ FETs GaN WLCSP (*voiding* $\le 8,0\,\%$, *tilt* $\le 15\,\mu\text{m}$) + propreté ionique après lavage $< 0,75\,\mu\text{g/cm}^2\text{ NaCl}$.
5. **Porte QG-5 (Interface Thermique Indium `FP-04 THM-08/12`) :** Microscopie acoustique **C-SAM $100\text{ MHz}$** après diffusion solide sous vide à $151,0\,^\circ\text{C}$ (*voids* totaux $\le 3,0\,\%$, bulle contiguë $\le 1,5\,\%$) + signature hydraulique $\Delta P = 33,7 \pm 2,5\text{ kPa}$ à $7,27\text{ L/min}$.
6. **Porte QG-6 (Recette Dynamique & Sûreté `FP-05 FAT-04/06`) :** Burn-In $24\text{ h}$ à $90,0\,^\circ\text{C}$ ($5,0\text{ kW}$, $33$ domaines $\in [280..291]\text{ mV}$), échelon AEMO Fast-FCAS $< 2,5\text{ ms}$, et **essai réel d'arrachement portique sous $104,2\text{ A}$ avec capteur Niveau 1 inhibé** ($0,000\text{ A}$ à l'ouverture des mâchoires $48\text{ V}$).
7. **Porte QG-7 (Bouclage Matière `FP-06 OUR-11/12`) :** Validation ICP-MS/OES des métaux régénérés ($\text{Cu} \ge 99,990\,\%$, $\text{In} \ge 99,990\,\%$, $\text{Au} \ge 99,95\,\%$) et test de lixiviation `TCLP` sur le *Shotcrete* géopolymère fibré E-glass ($50,7\text{ MPa}$).

---

## 2. Les 8 Théorèmes Constructifs Prouvés dans `AsicXManufacturingInvariants.lean`

Le fichier `formal/AsicXManufacturingInvariants.lean` s'exécute dans le noyau natif **Lean 4 sans aucun import externe (`0 Mathlib`), avec `0 sorry` et `0 axiome`** :

| # | Nom du Théorème Lean 4 | Propriété Physique / Industrielle Garantie |
| :-: | :--- | :--- |
| **1** | `stackup_10l_exact_2400um` | Somme exacte des 21 strates $= 2\,400\,\mu\text{m}$ et des 10 couches Cu $= 910\,\mu\text{m}$ |
| **2** | `stackup_10l_mirror_symmetry` | Invariance palindromique `reverse = id` des épaisseurs diélectriques et cuivre (zéro gauchissement B_ij) |
| **3** | `ouroboros_thermal_hierarchy` | Ordre strict des 11 seuils thermiques : $90,0 < 105,0 < 151,0 < 156,6 < 165,0 < 200,0 < 210,0 < 227,0 < 235,0 < 245,2 < 390,0\,^\circ\text{C}$ |
| **4** | `stage1_indium_preserves_sn100c` | Diffusion solide pure à $151,0\,^\circ\text{C}$ ; Indium fondu et `SN100C` solide ($>60\text{ K}$ marge) à $165,0\,^\circ\text{C}$ |
| **5** | `dfb_c1_accepts_blade_x_rejects_cots` | Acceptation formelle $\mathcal{C}_1$ de `BLADE-X` et rejet automatique du FR-4 bromé / `SAC305` / Époxy |
| **6** | `zero_arc_make_first_break_last` | $\forall z \ge 7,0\text{ mm}$, `ganHardwareEnabled z = false` même sous panne totale du capteur de loquet |
| **7** | `gan_16phase_360deg_orthogonality` | $16 \times 18\text{ ticks} = 288\text{ ticks}$ ($350\text{ kHz/ph}$ exact à $100,8\text{ MHz}$, ondulation sommée $5,60\text{ MHz}$) |
| **8** | `carnot_90c_strictly_dominates_65c` | Dominance exergétique stricte à $90\,^\circ\text{C}$ vs $65\,^\circ\text{C}$ ($\times 1,396$, soit $+39,6\,\%$ d'exergie Carnot) |
