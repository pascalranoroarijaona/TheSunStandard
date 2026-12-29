// =============================================================================
// LEMURIA TECHNOLOGIES — ASIC-X BLADE REV 1.0 (Lattice CertusPro-NX LFCPNX-50)
// Fichier : formal_rtl/asic_x_exergy_controller_top.v
// Lot 8   : Contrôleur FPGA Industriel — 16-Phase Interleaved GaN PWM (22.5°),
//           Soft-Start Anti-Inrush, Servo Exergétique PI 90.0 °C, Surveillance
//           Kelvin des 33 Domaines Série, AEMO FCAS (< 20 ns) & Zéro-Arc Robot
// =============================================================================
`timescale 1ns / 1ps

module asic_x_exergy_controller_top #(
    parameter [15:0] T_TARGET_DECIC     = 16'd900,   // 90.0 °C consigne exergie MOF-303 / Ouroboros
    parameter [15:0] T_DIE_MAX_DECIC    = 16'd1050,  // 105.0 °C coupure thermique matérielle
    parameter [15:0] VDOM_MIN_MV        = 16'd245,   // 245 mV sous-tension domaine série
    parameter [15:0] VDOM_MAX_MV        = 16'd328,   // 328 mV surtension domaine (< 330 mV max 3nm)
    parameter [15:0] F_PLL_MIN_MHZ      = 16'd220,   // Plancher survie horloge / FCAS
    parameter [15:0] F_PLL_NOM_MHZ      = 16'd580,   // Nominal 5.0 kW @ 0.285 V
    parameter [15:0] F_PLL_MAX_MHZ      = 16'd640,   // Plafond overdrive VRE
    parameter [8:0]  PWM_PERIOD_TICKS   = 9'd288,    // 100.8 MHz / 288 = 350.0 kHz par phase !
    parameter [8:0]  DEADTIME_TICKS     = 9'd1       // ~9.9 ns garde anti-conduction croisée
)(
    input  wire        clk_100m8,          // Horloge maître 100.8 MHz (288 ticks = 350 kHz exact, 18 ticks = 22.5°)
    input  wire        rst_n,

    // Signaux de sécurité matériels asynchrones/synchronisés (Double redondance Zéro-Arc)
    input  wire        stratum_kill_n,     // Broche courte First-Break (-3.50 mm sur Barklip, active bas)
    input  wire        gantry_unlatch_sw,  // Capteur optique/mécanique loquet portique (z = +0.40 mm, actif haut)
    input  wire        fcas_curtail_req,   // Ordre effacement rapide réseau AEMO FCAS (actif haut)
    input  wire        ester_flow_ok,      // Débitmètre / ΔP dans fenêtre [28..39 kPa]

    // Télémétrie thermique & Kelvin 33 domaines (échantillonnée par ADC SPI/PMBus)
    input  wire [15:0] t_ester_out_decic,  // Sonde PT1000 sortie haute (0.1 °C/LSB)
    input  wire [15:0] t_die_peak_decic,   // Pic température estimé/capteur silicium (0.1 °C/LSB)
    input  wire [15:0] vdom_min_obs_mv,    // Minimum observé sur les 33 prises Kelvin (mV)
    input  wire [15:0] vdom_max_obs_mv,    // Maximum observé sur les 33 prises Kelvin (mV)
    input  wire [5:0]  faulty_domain_idx,  // Indice (1..33) du domaine en dérive éventuelle

    // Sorties de puissance vers les 16 Gate Drivers GaN LMG1210Q1 (déphasage 22.5° = 18 ticks)
    output wire        gan_global_en,      // Validation matérielle globale drivers GaN
    output reg  [15:0] pwm_hs_out,         // 16 commandes High-Side déphasées de 22.5°
    output reg  [15:0] pwm_ls_out,         // 16 commandes Low-Side synchrones avec temps mort

    // Consigne PLL envoyée aux 33 isolateurs SPI SiO2 (ISO7741F-Q1) + Bypass Shunt
    output reg  [15:0] asic_pll_freq_mhz,
    output reg  [32:0] domain_bypass_mask, // Bit k=1 active le shunt de contournement du domaine k+1

    // État opérationnel & Boîte Noire (Fault Black-Box Register)
    output reg  [2:0]  blade_state,        // 0:SOFTSTART, 1:RUN_EXERGY, 2:FCAS_SHED, 3:ROBOT_ZEROARC, 4:FAULT_LATCH
    output reg  [7:0]  fault_code_latched
);

    localparam [2:0] ST_SOFTSTART     = 3'd0,
                     ST_RUN_EXERGY    = 3'd1,
                     ST_FCAS_SHED     = 3'd2,
                     ST_ROBOT_ZEROARC = 3'd3,
                     ST_FAULT_LATCH   = 3'd4;

    // -------------------------------------------------------------------------
    // 1. COUPURE MATÉRIELLE COMBINATOIRE IMMÉDIATE (< 10 ns) EN CAS D'EXTRACTION
    // -------------------------------------------------------------------------
    wire robot_extract_now = (~stratum_kill_n) | gantry_unlatch_sw;
    wire thermal_or_flow_fault = (~ester_flow_ok) | (t_die_peak_decic >= T_DIE_MAX_DECIC);
    wire domain_overvolt_fault = (vdom_max_obs_mv >= VDOM_MAX_MV);

    assign gan_global_en = rst_n & (~robot_extract_now) & (~thermal_or_flow_fault)
                         & (blade_state != ST_ROBOT_ZEROARC) & (blade_state != ST_FAULT_LATCH);

    // -------------------------------------------------------------------------
    // 2. BASE DE TEMPS 10 ms (1 008 000 cycles @ 100.8 MHz) & RAMPE SOFT-START
    // -------------------------------------------------------------------------
    reg [19:0] tick_10ms;
    wire step_10ms = (tick_10ms == 20'd1_007_999);
    reg [8:0]  duty_ticks; // Rapport cyclique nominal D = 9.405V / 48V = 0.1959 -> 56 / 288 ticks
    localparam [8:0] DUTY_NOM_TICKS = 9'd56;

    // -------------------------------------------------------------------------
    // 3. MACHINE À ÉTATS PRINCIPALE & SERVO THERMIQUE EXERGÉTIQUE 90.0 °C
    // -------------------------------------------------------------------------
    always @(posedge clk_100m8 or negedge rst_n) begin
        if (!rst_n) begin
            tick_10ms          <= 20'd0;
            blade_state        <= ST_ROBOT_ZEROARC;
            duty_ticks         <= 9'd0;
            asic_pll_freq_mhz  <= 16'd0;
            domain_bypass_mask <= 33'd0;
            fault_code_latched <= 8'h00;
        end else begin
            tick_10ms <= step_10ms ? 20'd0 : (tick_10ms + 20'd1);

            // Priorité absolue #1 : Sécurité matérielle & Thermique
            if (thermal_or_flow_fault) begin
                blade_state        <= ST_FAULT_LATCH;
                duty_ticks         <= 9'd0;
                asic_pll_freq_mhz  <= 16'd0;
                fault_code_latched <= (~ester_flow_ok) ? 8'hE1 : 8'hE2;
            end
            // Priorité #2 : Extraction Portique Robotisé -> Zéro-Arc instantané
            else if (robot_extract_now) begin
                blade_state        <= ST_ROBOT_ZEROARC;
                duty_ticks         <= 9'd0;
                asic_pll_freq_mhz  <= 16'd0;
                fault_code_latched <= 8'hA0;
            end
            else begin
                // Protection active de domaine série (Single-Die Open Survival Lot 4)
                if (domain_overvolt_fault && (faulty_domain_idx >= 6'd1) && (faulty_domain_idx <= 6'd33)) begin
                    domain_bypass_mask[faulty_domain_idx - 6'd1] <= 1'b1;
                    fault_code_latched <= {2'b01, faulty_domain_idx};
                end

                case (blade_state)
                    ST_ROBOT_ZEROARC: begin
                        // Réarmement propre uniquement si la lame est verrouillée et le débit fluide établi
                        if (stratum_kill_n && !gantry_unlatch_sw && ester_flow_ok) begin
                            blade_state       <= ST_SOFTSTART;
                            duty_ticks        <= 9'd4;
                            asic_pll_freq_mhz <= F_PLL_MIN_MHZ;
                        end
                    end

                    ST_SOFTSTART: begin
                        // Rampe douce du bus 0 -> 9.41 V en 520 ms (1 tick/10ms), puis montée PLL
                        if (fcas_curtail_req) begin
                            blade_state <= ST_FCAS_SHED;
                        end else if (step_10ms) begin
                            if (duty_ticks < DUTY_NOM_TICKS) begin
                                duty_ticks <= duty_ticks + 9'd1;
                            end else if (asic_pll_freq_mhz + 16'd3 < F_PLL_NOM_MHZ) begin
                                asic_pll_freq_mhz <= asic_pll_freq_mhz + 16'd3; // Rampe 12 s
                            end else begin
                                asic_pll_freq_mhz <= F_PLL_NOM_MHZ;
                                blade_state       <= ST_RUN_EXERGY;
                            end
                        end
                    end

                    ST_RUN_EXERGY: begin
                        if (fcas_curtail_req) begin
                            blade_state       <= ST_FCAS_SHED;
                            asic_pll_freq_mhz <= F_PLL_MIN_MHZ;
                        end else if (step_10ms) begin
                            // Régulation PI discrète de la température de sortie ester à 90.0 ± 0.3 °C
                            if ((t_ester_out_decic + 16'd3 < T_TARGET_DECIC) &&
                                (t_die_peak_decic + 16'd25 < T_DIE_MAX_DECIC) &&
                                (asic_pll_freq_mhz + 16'd2 <= F_PLL_MAX_MHZ)) begin
                                asic_pll_freq_mhz <= asic_pll_freq_mhz + 16'd2;
                            end else if ((t_ester_out_decic > T_TARGET_DECIC + 16'd3) &&
                                         (asic_pll_freq_mhz >= F_PLL_MIN_MHZ + 16'd2)) begin
                                asic_pll_freq_mhz <= asic_pll_freq_mhz - 16'd2;
                            end
                        end
                    end

                    ST_FCAS_SHED: begin
                        // Maintien bus 9.41 V actif à consommation plancher (PLL = 220 MHz) pour reprise instantanée
                        asic_pll_freq_mhz <= F_PLL_MIN_MHZ;
                        if (!fcas_curtail_req) begin
                            blade_state <= ST_SOFTSTART; // Remontée douce contrôlée post-événement réseau
                        end
                    end

                    ST_FAULT_LATCH: begin
                        duty_ticks        <= 9'd0;
                        asic_pll_freq_mhz <= 16'd0;
                    end

                    default: blade_state <= ST_FAULT_LATCH;
                endcase
            end
        end
    end

    // -------------------------------------------------------------------------
    // 4. GÉNÉRATEUR PWM ENTRELACÉ 16 PHASES (DÉPHASAGE EXACT 22.5° = 18 TICKS)
    // -------------------------------------------------------------------------
    reg [8:0] master_pwm_cnt;
    integer ph;
    reg [8:0] ph_cnt;

    always @(posedge clk_100m8 or negedge rst_n) begin
        if (!rst_n) begin
            master_pwm_cnt <= 9'd0;
            pwm_hs_out     <= 16'h0000;
            pwm_ls_out     <= 16'h0000;
        end else begin
            master_pwm_cnt <= (master_pwm_cnt == PWM_PERIOD_TICKS - 9'd1) ? 9'd0 : (master_pwm_cnt + 9'd1);

            if (!gan_global_en || (duty_ticks <= DEADTIME_TICKS)) begin
                pwm_hs_out <= 16'h0000;
                pwm_ls_out <= 16'h0000;
            end else begin
                for (ph = 0; ph < 16; ph = ph + 1) begin
                    // Décalage de phase : ph * 18 ticks (16 * 18 = 288 ticks = 360.0° exact !)
                    if (master_pwm_cnt >= (ph * 18))
                        ph_cnt = master_pwm_cnt - (ph * 18);
                    else
                        ph_cnt = master_pwm_cnt + PWM_PERIOD_TICKS - (ph * 18);

                    // High-Side actif sur [DEADTIME .. duty_ticks - 1]
                    pwm_hs_out[ph] <= (ph_cnt >= DEADTIME_TICKS) && (ph_cnt < duty_ticks);
                    // Low-Side synchrone actif sur [duty_ticks + DEADTIME .. PWM_PERIOD_TICKS - DEADTIME - 1]
                    pwm_ls_out[ph] <= (ph_cnt >= (duty_ticks + DEADTIME_TICKS)) &&
                                      (ph_cnt < (PWM_PERIOD_TICKS - DEADTIME_TICKS));
                end
            end
        end
    end

endmodule
