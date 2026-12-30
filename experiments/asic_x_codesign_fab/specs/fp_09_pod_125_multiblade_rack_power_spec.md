# FP-09 — `POD-125` Multi-Blade Rack Architecture, `5×5` Power Island Independence & Hermetic Bulkhead Spec

**Document ID:** `specs/FP-09_POD125_Multiblade_Rack_Power.md` (Lot 13 — Rev 1.0)  
**Companion Solver:** `sim/pod125_multiblade_rack_sim.py`  
**Applicable Assembly:** `LEMURIA POD-125` (`25 × BLADE-X REV 1.0` = `125.0 kW` IT nominal; `8 × POD-125` = `1.00 MW` subterranean module)  
**Referenced Standards:** `IEC 62368-1` / `AS/NZS 62368.1` · `AS 1210` · `IPC-6012F Class 3` · `DFB-00` (Zero-Adhesive / Zero-Halogen)

---

## 1. Architectural Purpose: Eliminating Monolithic 48V Blast Radius & Common-Cause Outages

Placing 25 high-density `5.0 kW` blades (`104.17 A` each at `48.0 V`) onto a single end-fed `2,604.17 A` busbar inside an immersion tank creates three severe failure modes:
1. **Sympathetic Brownout & Fault Energy:** A single blade input short on a monolithic `2.6 kA` bus draws tens of kiloamperes from parallel rectifiers and neighboring input capacitors, collapsing the `48 V` rail below `UVLO` (`42.0 V`) and resetting all 24 healthy blades.
2. **Trapped Dry-Trough Ohmic Heat:** Carrying `2,604.17 A` end-to-end along a `1.10 m` (`40 × 10 mm` = `400 mm²`/pole) copper bar dissipates **`285.46 W`** of $I^2R$ heat inside a sealed chamber and creates **`161.20 mV`** of slot-to-slot DC drop skew.
3. **Immersion Fluid Ingress Risk:** Relying on single O-ring seals under warm, low-viscosity (`3.8 cSt` @ `80–90 °C`) polyol ester allows gradual capillary weeping onto high-current DC conductors.

`FP-09` resolves all three by partitioning `POD-125` into **five galvanically isolated `25.0 kW` Power Islands (`5 × 5` topology)** above a **double-barrier, positive-pressure (`+8.50 kPa` dry $\text{N}_2$) lower trough**, paired with a **`DN50` Tichelmann (`Z-flow`) reverse-return hydraulic manifold**.

---

## 2. Mechanical & Double-Barrier Wet/Dry Envelope (`POD-125`)

* **Tank Internal Envelope:** `1,320 mm (L) × 360 mm (W) × 680 mm (H)` in `316L` stainless steel (`400 L` synthetic polyol ester charge per pod; `3,200 L` per `1.0 MW` 8-pod cluster), `44.0 mm` center-to-center blade pitch across `25` vertical PEEK-guided slots (`SLOT-01` .. `SLOT-25`).
* **Three-Zone Vertical Stratification at Bottom Bulkhead:**
  1. **Zone W (Wet Immersion Sump, `P_hydro = 5.38 kPa` @ `580 mm` ester depth):** Houses the `25 × 2` `Stäubli SPT08` dry-break fluid couplings (`FFKM` perfluoroelastomer seals) and tapered `Ø10 mm` `316L` alignment pins.
  2. **Zone I (Atmospheric Interstitial Weep Gallery, `0.0 kPa` gauge):** A `12 mm` machined air/drain gap between the wet sump plate and the dry power bulkhead, sloped `2°` to dual optical/capacitive liquid-ingress sensors (`LIC-01/02`). Any seal weep drains harmlessly to a sight-glass trap without touching `48 V` live parts.
  3. **Zone D (Dry Pressurized 48V Trough, `+8.50 kPa` dry $\text{N}_2$ / desiccated air):** Gasketed `316L` lower cassette lined with `3.0 mm` `Victrex PEEK 450G` phase barriers (`DFB-00` compliant, bolted with `A4` Nord-Lock washers, zero adhesive). Because `P_ZoneD (+8.50 kPa) > P_ZoneW (5.38 kPa)` (`+3.12 kPa` net outward margin), gas pressure opposes inward ester migration.

---

## 3. `5 × 5` Galvanically Isolated Power Islands & `N+1` PSU Independence

Each `POD-125` is divided into **5 independent Power Islands (`ISL-A` through `ISL-E`)**, each serving **5 adjacent blades (`25.0 kW` nominal / `520.83 A` @ `48.0 V`)**:

| Parameter | Monolithic 25-Blade Bus (Rejected) | `5 × 5` Center-Fed Islands (`FP-09` Baseline) | Delta / Engineering Gain |
| :--- | :---: | :---: | :--- |
| **Upstream PSU Architecture** | Bulk `125 kW` central rectifier | `5×` isolated shelves, each `5+1` (`N+1`) `5.5 kW` SiC LLC (`380 Vdc -> 48 Vdc`) | Fault blast radius capped at `<= 5` blades (`0%` cross-island DC coupling) |
| **`N+1` / `N` Loading** | Single fault domain | **`75.76%`** load @ `6` bricks (`98.6%` peak $\eta$) · **`90.91%`** @ `5` bricks (`1` brick failed) | Hot-swappable PSU brick service with zero hash drop |
| **Busbar Cross-Section** | `40 × 10 mm` (`400 mm²`/pole, `7.88 kg` Cu) | `30 × 8 mm` (`240 mm²`/pole, center-fed, `4.43 kg` Cu) | **`-43.8%` copper mass** (`260.4 A` max half-branch current) |
| **Total Pod Busbar $I^2R$ Loss** | `285.46 W` (`85 °C`) | **`4.31 W`** (`0.86 W` per island) | **`-98.49%` trapped trough heat** (no active trough cooling fan required) |
| **Max Slot-to-Slot $\Delta V$** | `161.20 mV` | **`2.48 mV`** | Uniform `48.0 V` input across all 25 GaN buck stages |

---

## 4. Within-Island Blade-to-Blade Independence (Per-Slot Solid-State Isolator)

To ensure a dead short on one blade (e.g., `SLOT-07`) never disturbs the other 4 blades sharing `ISL-B` (`SLOT-06, 08, 09, 10`), each of the 25 slots incorporates an identical **Per-Slot Protection & Telemetry Card (`LEM-SLOT-EFUSE-150A`)** bolted directly beneath its `Stäubli Barklip BK150` feedthrough:

1. **Controlled `di/dt` Damping Choke (`1.50 µH` powder core, non-saturating to `300 A`):** Caps initial fault current slew rate at `di/dt = 48 V / 1.50 µH = 32.0 A/µs`, preventing instantaneous island capacitor collapse.
2. **Bidirectional Back-to-Back MOSFET/SiC Smart eFuse (`155.0 A` hardware comparator, `1.80 µs` gate turn-off):**
   - Under a `3.50 mΩ` terminal short from `104.17 A` nominal load, `155.0 A` trip is crossed at **`1.60 µs`** and current extinguishes to `0.0 A` at **`3.40 µs`** (`I_peak = 212.0 A`, fault let-through energy **`0.311 mJ`**, `72 V` active clamp snubber energy **`33.71 mJ`**).
   - **Neighbor Immunity:** Island `48.0 V` bus (`7.2 mF` solid polymer/film across `6` LLC bricks) dips by only **`24.8 mV`** (`V_min = 47.975 V` vs `42.0 V` blade UVLO = **`5.98 V` margin**). All 4 neighboring blades continue hashing uninterrupted.
3. **Reverse-Blocking Ideal-Diode (`OR-ing` FET):** Prevents the `225.6 µF` `X8R` input bank of healthy blades from back-feeding into a faulted slot or sagging upstream brick.
4. **Zero-Inrush Hot-Insert Pre-Charge (`3.30 Ω` pulse resistor + bypass FET):** Charges a newly inserted blade's `48 V` input bus at `14.55 A` peak (`99%` charged in **`3.43 ms`**), engaged only after mechanical latch switch confirmation and recessed `-3.50 mm` `STRATUM_KILL_N` mate.
5. **Optical Control & Power-Modulation Independence:** Each blade's `CertusPro-NX` FPGA communicates over isolated `SiO2` / optical CAN-FD & SPI-over-LVDS links, allowing independent per-blade power modulation (`0.92 kW` FCAS floor to `5.00 kW` nominal, or staggered `N`-blade shedding) without shared ground loops.

---

## 5. `DN50` Tichelmann (`Z-Flow`) Hydraulic Independence & `N-k` Hot-Swap Stability

* **Reverse-Return Manifold:** `DN50 Schedule 10S` (`ID 52.5 mm`) `316L` supply (`68.0 °C` bottom) and return (`90.0 °C` top) headers routed in **Tichelmann `Z-flow`** (first blade fed is last blade returned, equalizing hydraulic path length across all 25 slots).
* **Uniformity Verification (`181.75 L/min` pod flow):** Slot flows span `[7.2652 .. 7.2784] L/min` (**`0.1818%` max skew** vs `0.529%` in direct `U-flow`) at `ΔP_pod = 34.03 kPa`.
* **Hot-Swap Hydraulic Decoupling:** Extracting 1 to 3 blades simultaneously (`Stäubli SPT08` valves self-sealing at `Z = 11.5 mm` with `< 0.02 mL` film) shifts pod VFD pump speed along a constant-`ΔP` (`34.0 kPa`) setpoint so the remaining `22–24` blades maintain `7.27 ± 0.01 L/min` and `90.0 °C` Carnot exergy output without thermal transient.

---

## 6. Continuous Isolation & Trough Health Interlocks

* **Per-Island Active `R_iso` Monitor:** Injects a low-frequency (`1.2 Hz`, `±12 V` current-limited `< 0.5 mA`) measurement signal between each floating `48 V` island (`ISL-A..E`) and `316L` chassis earth:
  - `R_iso >= 500 kΩ`: Normal (`GREEN`).
  - `100 kΩ <= R_iso < 500 kΩ`: Maintenance warning (`AMBER` — schedule island inspection).
  - `R_iso < 100 kΩ` or Zone D pressure `< +6.0 kPa` or Zone I weep sensor wet: Immediate `STRATUM_KILL_N` assertion + upstream `380 Vdc` contactor open on the affected island only (`20` blades on the remaining `4` islands stay online).