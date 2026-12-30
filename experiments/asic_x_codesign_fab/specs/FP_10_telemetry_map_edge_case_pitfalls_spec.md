# FP-10 — End-to-End Telemetry Register Map, Dual-Mode Immersion Hygiene & 12 Hidden Edge-Case Mitigations

**Document ID:** `specs/FP-10_Telemetry_EdgeCases_Pitfalls.md` (Lot 14 — Rev 1.0)  
**Companion Solver:** `sim/telemetry_edge_cases_pitfalls_sim.py`  
**Applicable Stack:** `LEMURIA BLADE-X REV 1.0` (`5.0 kW` Dual-Mode Blade) + `LEMURIA POD-125` (`25` Blades / `5×5` Power Islands / `125.0 kW` Rack)  
**Referenced Standards:** `IEC 62368-1` · `IEC 60296 / ASTM D974` (Ester TAN & Moisture) · `ISO 4406` · `IPC-9701A` · `AS9100D PFMEA` · `AEMO Fast-FCAS`

---

## 1. Architectural Scope: Monitoring Every Physical Boundary Across Blade, Island & Pod

Operating 25 bare-die `3 nm` flip-chip blades (`132` dies/blade = `3,300` dies/pod) inside a `90.0 °C` synthetic polyol ester bath above a `+8.50 kPa` $\text{N}_2$-purged `48 V` dry trough introduces coupled failure modes across **electro-thermal, hydraulic, chemical, and mechanical** domains. `FP-10` defines:

1. **The Dual-Mode `J_HYD1 / J_HYD2` Hydraulic Convention** (Dry-Bench Closed-Loop Cartridge Mode for Phase A lab/domestic testing vs. Flooded-Tank Directed-Flow + Face-B Sweep Mode inside `POD-125`).
2. **The 4-Tier Telemetry & Interlock Register Map** (`1,819` physical/derived telemetry points per `POD-125`, sampled from `100 ns` hardware comparators down to `0.1 Hz` fluid chemistry monitors).
3. **Twelve Non-Obvious Edge Cases & Design Pitfalls (`EC-01` .. `EC-12`)** audited and mitigated quantitatively via `sim/telemetry_edge_cases_pitfalls_sim.py`.

---

## 2. Dual-Mode `J_HYD1 / J_HYD2` Immersion & Face-B Cooling Architecture

Every `BLADE-X` ships dry (`2.71 kg`) and supports two distinct hydraulic configurations without PCB or coupler changes:

* **Mode A — Dry-Bench / Domestic `5 kW` Nano-Node (Closed-Hood Cartridge):**
  - Top `Victrex PEEK 450G` weir port is sealed with a bolted `PEEK + FFKM` cap; a rear `PEEK` blister plate encloses Face B (`L10_BOT`).
  - `J_HYD1` (`Stäubli SPT08` Left) injects `68.0 °C` ester (`7.27 L/min`), routing `88%` (`6.40 L/min`) upward through the `132` porous OFHC copper foam blocks and `12%` (`0.87 L/min`) across Face-B inductors/caps before returning out `J_HYD2` (`SPT08` Right) at `90.0 °C`.
  - Enables full `5.0 kW` Factory Acceptance Testing (`FAT`) at `Circuitwise` / `UNSW` without submerging the blade in a `400 L` tank.
* **Mode B — Subterranean `POD-125` Flooded-Bath + Directed-Flow Rack:**
  - Top `PEEK` weir is left open `60 mm` below the `90.0 °C` free surface of the `400 L` `POD-125` bath (`580 mm` wetted depth).
  - `J_HYD1` injects `6.55 L/min` at `34.03 kPa` directly under the `PEEK` guided-flow hood through the `58%`-porosity copper foam (`68.0 -> 90.0 °C`), spilling over the top weir into the upper return launder.
  - `J_HYD2` injects a **`0.72 L/min` (`10%`) `68.0 °C` Face-B boundary-layer sweep jet** upward across `L10_BOT` (`16×` MnZn inductors, `128×` `150 °C` `X8R`/Ta caps, `32×` active clamps, `CertusPro-NX` FPGA), holding Face-B components at **`73.8 °C`** (vs. `158.4 °C` if left in stagnant air without bath immersion).

---

## 3. Four-Tier Telemetry Register & Hardware Interlock Map (`POD-125`)

All safety trips follow a **two-stage escalation** (`WARN / DERATE` $\rightarrow$ `HARD TRIP`) where critical electrical/arc protections execute in hardware (`FPGA` / analog comparator) independent of Linux/SCADA software polling:

### Tier 1 — Per-Blade Telemetry (`70` channels × `25` blades = `1,750` pts/pod)

| Register / Signal | Sensor Hardware | Sample Rate | Nominal Window | `WARN` (Auto-Derate) | `TRIP` (Hard Cutoff) | Action on `TRIP` |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `V_DOM[01..33]` | `33×` Diff Kelvin ADC (`L3_SIG1`) | `100 kSPS` | `285 ± 5 mV` | `< 260` or `> 305 mV` | **`> 328 mV`** (`< 800 ns`) | Engage `±24 A` shunt bypass + PLL drop |
| `I_BAL[01..32]` | `32×` Clamp shunt sense | `10 kSPS` | `[-6 .. +6] A` | `|I_bal| > 16.0 A` | **`|I_bal| > 22.5 A`** | Flag open/degraded die in domain $k$; derate `I_stack` |
| `T_RTD[01..08]` | `8×` `PT1000` (`R01`, `R06`, `R11`, `Face-B`, `GaN`) | `100 Hz` | `68.0 .. 93.5 °C` | `T_R11 > 96.5 °C` | **`T_die_est >= 108.0 °C`** | `gan_buck_enable <= 0` in `10 ns` (`Fault`) |
| `V_48V_IN / I_IN` | Hall/Shunt + Kelvin at `Barklip` | `200 kSPS` | `48.0 V` / `104.2 A` | `V < 45.0 V` or `I > 115 A` | **`V < 42.0 V` / `I > 155 A`** | Slot `eFuse` open in `3.40 µs` |
| `DP_BLADE` | Differential MEMS (`J_HYD1` vs weir) | `50 Hz` | `33.7 ± 2.5 kPa` | `< 27` or `> 41 kPa` | **`< 18` or `> 48 kPa`** | Detect foam fouling / gas lock $\rightarrow$ shed to `0.92 kW` |
| `KILL_LOOP_STATE` | Dual input: Gantry latch + `-3.5 mm` pin | **`100 MHz` RTL** | `CLOSED (1,1)` | Latch pre-touch `(0,1)` | **`Pin break (_,0)`** | Hardwire GaN drivers `OFF` in `2.4 µs` (`0.00 J` arc) |

### Tier 2 — Per-Slot Isolator Card (`LEM-SLOT-EFUSE-150A` · `25` cards)
* **`T_BARKLIP_JAW` (`NTC/PT1000` on `+48 V` & `GND` jaws, `10 Hz`):** Nominal `<= 78 °C`; `WARN` if `ΔT_jaw > +12 K` over island mean (contact fretting/oxidation); `TRIP` slot `eFuse` at `105 °C`.
* **`PRECHARGE_OK` (`1 kHz` FSM):** Verifies `dV/dt` across `225.6 µF` `X8R` bank reaches `>= 47.2 V` within `5.0 ms` (`3.30 Ω` path) before closing main MOSFET; aborts and latches `SLOT_SHORT_LOCKOUT` after **1** failed pre-charge (zero blind retries into a short).

### Tier 3 — Per-Island Power & Isolation Shelf (`ISL-A .. ISL-E` · `5` shelves)
* **`R_ISO_ISLAND` (`1.2 Hz` active `±12 V` `< 0.5 mA` injector):** `GREEN >= 500 kΩ`; `AMBER` `100–500 kΩ`; **`TRIP < 100 kΩ`** (isolates affected 5-blade island via `380 Vdc` upstream contactor while other 4 islands keep running).
* **`PSU_BRICK_HEALTH[1..6]` (`PMBus` `50 Hz`):** Tracks `5+1` (`N+1`) `5.5 kW` SiC LLC load sharing (`75.8%` nominal). If `>= 2` bricks fail (`N-1` = `22.0 kW` cap), broadcasts optical `ISLAND_CAP_4400W` ceiling to its 5 blades inside `1.5 ms`.

### Tier 4 — Pod Bulkhead, Ester Chemistry & Exergy Off-Take (`POD-125` Master)
* **Zone D Dry-Trough $\text{N}_2$ Gauge Pressure (`P_ZONED`, `20 Hz`):** Nominal `+8.50 kPa` (`+3.12 kPa` above `5.38 kPa` ester head). `WARN` at `< +6.8 kPa` ($\text{N}_2$ leak); **`TRIP` pod at `< +5.6 kPa`** before pressure inversion allows capillary ester ingress.
* **Zone I Interstitial Weep Sensors (`LIC-01 / LIC-02` optical + capacitive, `20 Hz`):** Detects `>= 0.5 mL` fluid in the `12 mm` air drain gap between wet sump and dry trough (`AMBER` on single channel; island/pod `TRIP` if paired with `R_ISO < 250 kΩ`).
* **Polyol Ester Hygiene Triad (`0.1 Hz` inline):**
  1. **Dissolved Moisture (`a_w` / ppm $\text{H}_2\text{O}$ capacitive probe):** Nominal `< 120 ppm` (saturation at `90 °C` is `~2,600 ppm`); `WARN > 250 ppm` (engage molecular-sieve/Biochar bypass dryer); **`TRIP > 500 ppm`** (prevents ester hydrolysis & `TAN` runaway).
  2. **Dielectric Permittivity / `TAN` Proxy + Inline Laser Particle Counter (`ISO 4406`):** Target `<= 14/12/9`, `TAN < 0.05 mg KOH/g`; `WARN` at `TAN >= 0.10` or `> 16/14/11` (copper sinter dust / wear).
  3. **Primary `HEX-101` Secondary-Loop Differential Pressure:** Ensures `P_ester < P_water_secondary` is **never** allowed when water is cooling, or uses double-wall vented `HEX` so water cannot leak into `90 °C` ester.

---

## 4. Twelve Non-Obvious Edge Cases & Design Pitfalls (`EC-01` .. `EC-12`)

| ID | Edge Case / Hidden Pitfall in Current Design | Unmitigated Failure Physics | Engineered Hardware / Control Mitigation (`FP-10`) |
| :---: | :--- | :--- | :--- |
| **`EC-01`** | **Cold-Start Ester Viscosity Surge (`12–15 °C` Mine Restart)** | At `15 °C`, polyol ester viscosity jumps `~11.6×` (`44.2 cSt` vs `3.8 cSt` @ `85 °C`), driving laminar Darcy drop across `58%` Cu foam to **`287.1 kPa`** at `7.27 L/min` (exceeding `SPT08` / `PEEK` hood seal rating!). | ** ΔP-Capped Warm-Up Ramp:** VFD caps `ΔP <= 38 kPa` (`~1.05 L/min` initial flow) while blades soft-warm at `22%` power (`1.10 kW`), reaching `68 °C` low-viscosity regime in **`6.8 min`** without over-pressurizing hoods. |
| **`EC-02`** | **33-Domain Series Stack Open-Die Cascade** | If 1 of 4 parallel dies in Domain `D_k` opens, the remaining 3 carry `173.9 A` each (`+33%`), raising local $V_{\text{dom}}$ toward `> 365 mV` CMOS gate-oxide breakdown. | **Active `±24 A` Clamp + Sub-Microsecond Current Trim:** Clamp absorbs initial `24 A` step while FPGA trims `VHASH` / `I_stack` by `-18%` (`428 A`) in `< 5 µs`, holding the 3 surviving dies at `142.6 A` and `288 mV` until scheduled swap. |
| **`EC-03`** | **Thermal-Gradient CMOS Leakage Imbalance (`68 °C` R01 vs `92.6 °C` R11)** | Subthreshold leakage doubles every `~22.5 K`; hot top-row `D33` leaks `+7.4 A` more than cool bottom `D01`. Without balancing, cool `D01` spikes to **`341.8 mV`** while hot `D33` starves at **`238.4 mV`**. | **Continuous Bidirectional Domain Equalization:** `32×` synchronous buck-boost balancers redistribute `3.7–7.4 A` (`< 2.1 W` loss), pinning all 33 domains within **`285.0 ± 4.8 mV`**. |
| **`EC-04`** | **MLCC `X8R` DC-Bias + `95 °C` Capacitance Derating on FCAS Shed** | Nominal `6,163 µF` bank loses `-34%` effective capacitance under DC bias + `95 °C` (`C_eff = 4,085 µF`), amplifying `-427 A` / `150 ns` FCAS load-dump overshoot from `+77.7 mV` to **`+117.2 mV`** (`+3.55 mV/dom`). | **Derated Capacitance Budget + Active Synchronous Crowbar Braking:** Sized so even at `4,085 µF` (`+3.55 mV/dom`, `V_dom = 288.6 mV`), margin to `330 mV` breakdown exceeds `41 mV`. |
| **`EC-05`** | **Dry-Blade Immersion Micro-Bubble Trapping in `58%` Cu Foam** | Lowering a dry `BLADE-X` too fast (`> 80 mm/s`) traps air pockets inside porous OFHC copper (`k_air = 0.03 W/m·K`), spiking local `θ_ja` `3.4×` and driving `T_j` to **`114.2 °C`**. | **Two-Speed Gantry Wetting + Ultrasonic/Pulse-Pump De-Gas:** Gantry slows to `15 mm/s` through bath + `3×` VFD flow pulses (`10 -> 105%` over `12 s`) verified by `DP_BLADE` & `dT/dt` signature before enabling `> 1.0 kW`. |
| **`EC-06`** | **15-Minute AEMO Fast-FCAS Curtailment vs. `90 °C` Exergy Drop** | Shedding `1.0 MW` (`8` pods) to `147 kW` (`18.4%` floor) for `15 min` removes `853 kW_th`; without thermal buffering, `MOF-303` loop cools to **`66.4 °C`**, halting water desorption (`< 72 °C` threshold). | **Insulated `40 m³` Hot-Water / Ester Stratification Buffer + Bypass Valve:** Recirculates pod internal loop at constant `90 °C` (low VFD flow `1.34 L/min/blade`) while `40 m³` buffer supplies `850 kW_th` with only **`-4.6 K`** droop (`90.0 -> 85.4 °C`). |
| **`EC-07`** | **Loss of Surface Heat Sink (`HEX-101` Pump Trip / Summer Saturation)** | At `125 kW` inside `400 L` ester (`C_th = 774.9 kJ/K`), adiabatic bath temperature rises at **`+9.68 K/min`**, breaching `105 °C` in **`93 seconds`**. | **Feed-Forward `T_in` Derivative Limiter + Fail-Open Titanium Mine-Water Loop:** If `T_in > 71.5 °C` (`+3.5 K`), FPGA linearly throttles hash power to `0 W` by `75.0 °C` while spring-return fail-open valve dumps heat to `-35 m` `15 °C` mine lake. |
| **`EC-08`** | **Polyol Ester Hydrolysis Autocatalysis (`H2O` + `90 °C` + Bare Cu)** | Above `500 ppm` dissolved water at `90 °C` in contact with `162 m²` of porous copper catalyst, ester hydrolyzes into carboxylic acids (`TAN > 0.5`), corroding `SN100C` joints and degrading `R_iso`. | **Headspace Dry-$\text{N}_2$ Blanket (`< 5% RH`) + Continuous `2%` Kidney-Loop Slipstream** through `3Å` zeolite + activated *Terra Preta* Biochar cartridge (`H2O < 100 ppm`, `TAN < 0.05` over `5 yrs`). |
| **`EC-09`** | **Pure Indium (`100 µm`) Thermal-Ratcheting / Pump-Out Under Cycling** | Pure In (`T_h = T/T_m = 0.845` at `90 °C`!) is in deep power-law creep; frequent `20 <-> 90 °C` thermal swings ratchet soft Indium laterally out of the `8×8 mm` die gap. | **Isothermal `85–90 °C` Bath Servo + Etched `30 µm` Micro-Moat Retention Rim** on the Ni/Au-flashed OFHC heatsink pedestal + constant `380 kPa` Belleville spring follow-up (`ΔBLT < 4 µm` over `10 yrs`). |
| **`EC-10`** | **Tin Pest (`β-Sn -> α-Sn` Allotropic Crumbling Below `13.2 °C`)** | High-purity `SN100C` (`99.25% Sn`, `0% Pb/Bi/Sb`) stored in unheated winter shipping containers (`< 0 °C`) can nucleate brittle grey `α-Sn` powder (`+26%` volume expansion). | **`60 ppm Ge + 500 ppm Ni` Stabilization + Cold-Chain Storage Rule (`>= +15 °C`)** monitored by passive phase-change indicator sticker on every dry shipping crate. |
| **`EC-11`** | **Differential Thermal Expansion Binding in `480 mm` PEEK Guide Slots** | Between `20 °C` assembly and `90 °C` bath (`ΔT = 70 K`), `PEEK 450G` (`47 ppm/K`), `316L` (`16.5 ppm/K`), and `Isola P95` (`14 ppm/K`) expand unequally by **`1.04 mm`** vertically and **`0.47 mm`** laterally, binding rigid guides. | **Kinematic Master-Pin (`X = -92 mm` round `Ø10 mm`) + Slotted Diamond-Pin (`X = +92 mm`, `±0.8 mm` X-float)** + `+0.65 mm` lateral rail play at `20 °C` (`Cpk = 6.82` preserved hot & cold). |
| **`EC-12`** | **Electromigration & Kirkendall Voiding in `SN100C` Micro-Bumps (`92.6 °C`)** | `132` bare dies draw `130.4 A` per die across power pillars (`~4.8 kA/cm²`); at `92.6 °C` (`T/T_m = 0.731`), electron wind sweeps Sn atoms away from cathode interface if pillar count is under-allocated. | **Minimum `96` Power/Ground Cu-Pillars (`Ø210 µm`) per Die** (`1.36 A/bump` $\implies$ **`3.92 kA/cm²`**, safely `< 5.0 kA/cm²` `SN100C` threshold; `MTTF_Black > 142,000 h` vs `85,000 h` target). |

---

## 5. Verification Command

```bash
python3 sim/telemetry_edge_cases_pitfalls_sim.py --out-dir ./out/lot14_telemetry_pitfalls
```