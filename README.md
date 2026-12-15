# VSDBabySoC – Gate-Level Simulation (GLS) and Multi-Corner Static Timing Analysis (STA)

## 1. Project Overview

This project focuses on performing Gate-Level Simulation (GLS) and Multi-Corner Static Timing Analysis (STA) on the VSDBabySoC design using the Sky130 standard-cell library.

The main objective is to verify the functional behaviour of the synthesized design and analyse its timing performance across multiple Process, Voltage and Temperature (PVT) corners.

The project includes:

- Yosys-based RTL synthesis.
- Pre-synthesis and post-synthesis simulation.
- RTL and GLS waveform comparison.
- Static Timing Analysis using OpenSTA.
- Reference and custom timing constraint analysis.
- Multi-corner analysis across 13 PVT corners.
- Setup and hold timing path investigation.
- Critical-cell delay and fanout analysis.
- Graphical comparison of timing results.

## 2. Design and Tools Used

### 2.1 Design Under Test

VSDBabySoC is a small mixed-signal System-on-Chip containing:

- RVMYTH: RISC-V-based processor.
- AVSDPLL: Phase-Locked Loop.
- AVSDDAC: 10-bit Digital-to-Analog Converter.

The synthesized design is analysed using the Sky130 HD standard-cell library.

### 2.2 Tools and Technologies

| Tool | Purpose |
|---|---|
| Ubuntu WSL | Linux development environment |
| Yosys | RTL synthesis |
| Icarus Verilog | Verilog simulation |
| GTKWave | Waveform analysis |
| OpenSTA | Static Timing Analysis |
| Sky130 HD Library | Standard-cell timing information |
| Python | STA result plotting |
| GitHub | Project documentation and version control |

## 3. Project Flow

The overall project follows two major flows.

### 3.1 Gate-Level Simulation Flow

1. Read the VSDBabySoC RTL design.
2. Synthesize the design using Yosys.
3. Generate the gate-level netlist.
4. Compile the post-synthesis design using Icarus Verilog.
5. Run the gate-level simulation.
6. Open the generated VCD waveform in GTKWave.
7. Compare RTL and GLS waveforms at the selected checkpoint.

### 3.2 Static Timing Analysis Flow

1. Use the synthesized gate-level netlist.
2. Load the Sky130 Liberty files.
3. Apply the SDC timing constraints.
4. Run OpenSTA for all 13 PVT corners.
5. Extract setup and hold timing paths.
6. Analyse WNS and TNS.
7. Generate timing comparison graphs.
8. Investigate the critical timing path at the selected slow corner.

The overall hand-drawn flow diagram is available in:

`05_Handwritten_Analysis/GLS_STA_Block_Diagram.jpg`

---

# 4. Step 1 – Gate-Level Simulation (GLS)

## 4.1 Objective

The objective of GLS is to verify that the synthesized gate-level design produces the expected functional behaviour compared with the RTL simulation.

The design is synthesized using the typical Sky130 library:

`tt_025C_1v80`

The generated gate-level netlist is simulated using Icarus Verilog.

## 4.2 Signals Observed

The following signals are monitored in GTKWave:

| Signal | Description |
|---|---|
| REF | Reference clock |
| CLK | PLL-generated clock |
| reset | Processor reset signal |
| RV_TO_DAC[9:0] | 10-bit processor output to DAC |
| OUT | DAC output |

## 4.3 GLS Checkpoint Comparison

The comparison is performed at:

**Checkpoint time: 38.02 µs**

| Signal | RTL Simulation | Gate-Level Simulation |
|---|---|---|
| RV_TO_DAC[9:0] | 0x35D | 0x35D |
| OUT | 1 | 1 |

### Observations

- Both simulations produce the same `RV_TO_DAC` value at the selected checkpoint.
- The DAC output `OUT` also matches in both simulations.
- Initial unknown (`X`) values may appear because of initial conditions and reset behaviour.
- The waveforms are compared after the design reaches the relevant operating state.

### Conclusion

The RTL and gate-level simulation results match at the selected checkpoint, confirming functional consistency for the observed signals.

**Waveform screenshots:**

- `01_GLS_Waveforms/Pre_Synthesis_Waveform.png`
- `01_GLS_Waveforms/Post_Synthesis_Waveform.png`

---

# 5. Step 2 – Reference Static Timing Analysis

## 5.1 Objective

The reference STA is performed using a 10 ns clock period without clock uncertainty or I/O delay constraints.

This provides a baseline for comparing the custom timing constraints.

## 5.2 Reference SDC

```tcl
create_clock -period 10 [get_pins pll/CLK]
```

### Reference Constraints

| Parameter | Value |
|---|---:|
| Clock pin | pll/CLK |
| Clock period | 10 ns |
| Setup uncertainty | Not specified |
| Hold uncertainty | Not specified |
| I/O delays | Not specified |

## 5.3 Multi-Corner Reference STA Results

The analysis is performed across all 13 Sky130 PVT corners.

| PVT Corner | Worst Setup Slack (ns) | Worst Hold Slack (ns) | WNS (ns) | TNS (ns) |
|---|---:|---:|---:|---:|
| tt_025C_1v80 | +0.81 | +0.32 | 0.00 | 0.00 |
| ff_100C_1v65 | +2.84 | +0.25 | 0.00 | 0.00 |
| ff_100C_1v95 | +4.37 | +0.20 | 0.00 | 0.00 |
| ff_n40C_1v56 | +0.29 | +0.30 | 0.00 | 0.00 |
| ff_n40C_1v65 | +1.75 | +0.26 | 0.00 | 0.00 |
| ff_n40C_1v76 | +2.89 | +0.23 | 0.00 | 0.00 |
| ss_100C_1v40 | -13.76 | +0.91 | -13.76 | -11503.42 |
| ss_100C_1v60 | -6.61 | +0.65 | -6.61 | -5192.77 |
| ss_n40C_1v28 | -61.38 | +1.84 | -61.38 | -53881.41 |
| ss_n40C_1v35 | -38.83 | +1.36 | -38.83 | -33892.71 |
| ss_n40C_1v40 | -30.21 | +1.13 | -30.21 | -25819.31 |
| ss_n40C_1v44 | -25.61 | +1.00 | -25.61 | -21568.35 |
| ss_n40C_1v76 | -7.15 | +0.51 | -7.15 | -5143.29 |

### Reference STA Observations

- Fast and typical corners show positive setup slack.
- Slow corners show negative setup slack.
- Hold slack is positive across all 13 corners.
- The worst setup slack is observed at `ss_n40C_1v28`.
- The selected focus corner for detailed analysis is `ss_n40C_1v40`.

---

# 6. Step 3 – Custom Timing Constraint Prediction

## 6.1 Objective

Before running custom STA, the expected setup and hold slack values are calculated for the focus corner.

### Custom Timing Parameters

| Parameter | Value |
|---|---:|
| Clock period | 9.25 ns |
| Setup uncertainty | 0.40 ns |
| Hold uncertainty | 0.02 ns |
| Focus corner | ss_n40C_1v40 |

### Reference Values at Focus Corner

- Reference setup slack = -30.21 ns
- Reference hold slack = +1.13 ns

## 6.2 Predicted Setup Slack

Formula:

```text
Custom Setup Slack =
Reference Setup Slack
+ (Custom Period - Reference Period)
- Setup Uncertainty
```

Substituting:

```text
= -30.21 + (9.25 - 10.00) - 0.40

= -30.21 - 0.75 - 0.40

= -31.36 ns
```

**Predicted setup slack = -31.36 ns**

## 6.3 Predicted Hold Slack

```text
Custom Hold Slack =
Reference Hold Slack - Hold Uncertainty
```

Substituting:

```text
= 1.13 - 0.02

= +1.11 ns
```

**Predicted hold slack = +1.11 ns**

These calculations provide the expected values before the custom STA run.

The handwritten calculations are available in:

`05_Handwritten_Analysis/Step3_Predictions.jpg`

---

# 7. Step 4 – Custom Multi-Corner STA

## 7.1 Objective

Custom STA is performed using a reduced clock period and additional setup and hold uncertainty.

The results are compared against the reference STA to understand the impact of tighter timing constraints.

## 7.2 Custom SDC

```tcl
create_clock -name core_clock -period 9.25 [get_pins pll/CLK]

set_clock_uncertainty -setup 0.40 [get_clocks core_clock]
set_clock_uncertainty -hold 0.02 [get_clocks core_clock]
```

### Custom Constraints

| Parameter | Value |
|---|---:|
| Clock period | 9.25 ns |
| Setup uncertainty | 0.40 ns |
| Hold uncertainty | 0.02 ns |
| I/O delays | Not specified |
| Number of PVT corners | 13 |

## 7.3 Custom STA Results

| PVT Corner | Worst Setup Slack (ns) | Worst Hold Slack (ns) | WNS (ns) | TNS (ns) |
|---|---:|---:|---:|---:|
| tt_025C_1v80 | -0.34 | +0.30 | -0.34 | -172.52 |
| ff_100C_1v65 | +1.69 | +0.23 | 0.00 | 0.00 |
| ff_100C_1v95 | +3.22 | +0.18 | 0.00 | 0.00 |
| ff_n40C_1v56 | -0.86 | +0.28 | -0.86 | -438.76 |
| ff_n40C_1v65 | +0.60 | +0.24 | 0.00 | 0.00 |
| ff_n40C_1v76 | +1.74 | +0.21 | 0.00 | 0.00 |
| ss_100C_1v40 | -14.91 | +0.89 | -14.91 | -12648.72 |
| ss_100C_1v60 | -7.76 | +0.63 | -7.76 | -6302.45 |
| ss_n40C_1v28 | -62.53 | +1.82 | -62.53 | -55042.96 |
| ss_n40C_1v35 | -39.98 | +1.34 | -39.98 | -35049.20 |
| ss_n40C_1v40 | -31.36 | +1.11 | -31.36 | -26974.12 |
| ss_n40C_1v44 | -26.76 | +0.98 | -26.76 | -22722.35 |
| ss_n40C_1v76 | -8.30 | +0.49 | -8.30 | -6253.07 |

## 7.4 Observations

- The custom clock period is reduced from 10 ns to 9.25 ns.
- Setup uncertainty increases the timing requirement by 0.40 ns.
- Hold uncertainty is set to 0.02 ns.
- Setup timing violations appear in the typical and selected fast corner.
- Slow corners show significant negative setup slack.
- Hold timing remains satisfied across all 13 corners.

## 7.5 Graphical Analysis

The following graphs compare timing results across the 13 PVT corners:

1. Worst Setup Slack
2. Worst Hold Slack
3. Worst Negative Slack (WNS)
4. Total Negative Slack (TNS)

Graph files:

- `03_Graphs/Worst_Setup_Slack.png`
- `03_Graphs/Worst_Hold_Slack.png`
- `03_Graphs/WNS.png`
- `03_Graphs/TNS.png`

---

# 8. Step 5 – Detailed Timing Path Analysis

## 8.1 Objective

The objective is to identify and analyse the critical setup and hold paths at the focus corner:

`ss_n40C_1v40`

The detailed timing reports are generated using the custom 9.25 ns constraints.

## 8.2 Setup Timing Path – Maximum Delay

### Timing Path

```text
Startpoint: _9175_
       |
       |  Clock-to-Q = 28.82 ns
       |
       v
   _6573_
   a21oi_1
       |
       |  Cell delay = 8.08 ns
       |
       v
Endpoint: _8540_
```

### Setup Timing Details

| Parameter | Value |
|---|---:|
| Startpoint | _9175_ |
| Startpoint cell | sky130_fd_sc_hd__dfxtp_1 |
| Intermediate cell | sky130_fd_sc_hd__a21oi_1 |
| Endpoint | _8540_ |
| Endpoint cell | sky130_fd_sc_hd__dfxtp_1 |
| Clock-to-Q delay | 28.82 ns |
| Output capacitance | 1.17 pF |
| Output slew | 37.06 ns |
| A21OI cell delay | 8.08 ns |
| A21OI output slew | 4.05 ns |
| Data arrival time | 36.90 ns |
| Data required time | 5.54 ns |
| Setup slack | -31.36 ns |

**Setup timing status: VIOLATED**

### Observations

- The data path starts at flip-flop `_9175_`.
- The signal passes through an A21OI logic cell.
- The path ends at flip-flop `_8540_`.
- The clock-to-Q delay of the starting flip-flop is the largest delay contribution in the reported path.
- The setup slack is significantly negative.

## 8.3 Hold Timing Path – Minimum Delay

### Timing Path

```text
Startpoint: _9167_
       |
       |  Clock-to-Q = 0.91 ns
       |
       v
Endpoint: _8135_
```

### Hold Timing Details

| Parameter | Value |
|---|---:|
| Startpoint | _9167_ |
| Startpoint cell | sky130_fd_sc_hd__dfxtp_1 |
| Endpoint | _8135_ |
| Endpoint cell | sky130_fd_sc_hd__dfxtp_1 |
| Clock-to-Q delay | 0.91 ns |
| Output slew | 0.06 ns |
| Data arrival time | 0.92 ns |
| Data required time | -0.20 ns |
| Hold slack | +1.11 ns |

**Hold timing status: MET**

### Observations

- The hold path starts at flip-flop `_9167_`.
- It ends at flip-flop `_8135_`.
- The data arrival time is greater than the required hold time.
- The path satisfies the hold timing requirement.

### Detailed Timing Path Conclusion

The setup path violates timing because the data arrival time is much greater than the required time.

The hold path satisfies timing because the data arrives sufficiently late relative to the hold requirement.

Hand-drawn timing path diagrams:

- `05_Handwritten_Analysis/Setup_Path.jpg`
- `05_Handwritten_Analysis/Hold_Path.jpg`

---

# 9. Step 6 – Critical Flip-Flop Delay Investigation

## 9.1 Question

The worst setup timing path at the `ss_n40C_1v40` corner shows a flip-flop `sky130_fd_sc_hd__dfxtp_1` with a clock-to-Q delay of 28.82 ns.

**Why does this flip-flop have such a large delay? Is it due to the cell type, output load (capacitance), or input slew? Support the answer using fanout, output capacitance and output slew from the timing report.**

## 9.2 Identifying the Critical Flip-Flop

The critical cell is:

```text
Instance: _9175_
Cell: sky130_fd_sc_hd__dfxtp_1
Output net: CPU_reset_a4
Clock-to-Q delay: 28.82 ns
```

The synthesized netlist shows that the Q output drives the `CPU_reset_a4` net.

## 9.3 Fanout Investigation

The synthesized netlist was inspected to identify the number of direct connections driven by this output net.

The netlist inspection found:

```text
512 direct A21OI B1 input connections
```

These connections indicate a very high fanout on the reset-related output net.

This count is obtained by inspecting the synthesized netlist, rather than being presented as an OpenSTA-reported fanout value.

## 9.4 Output Capacitance and Slew

The detailed timing report shows:

| Parameter | Value |
|---|---:|
| Critical cell | sky130_fd_sc_hd__dfxtp_1 |
| Instance | _9175_ |
| Clock-to-Q delay | 28.82 ns |
| Output capacitance | 1.17 pF |
| Output slew | 37.06 ns |
| Library maximum capacitance | 0.311289 pF |
| Library maximum transition | Approximately 9.955 ns |
| Clock input slew | 0.00 ns |

### Analysis

- The output capacitance of 1.17 pF is significantly higher than the library maximum capacitance of 0.311289 pF.
- The reported output slew of 37.06 ns is also much higher than the library maximum transition of approximately 9.955 ns.
- The clock input slew is 0.00 ns in this report because the clock is treated as ideal.
- Therefore, the reported clock input slew is not the observed reason for the large clock-to-Q delay.
- The high fanout and heavy output loading are likely major contributors to the large delay.
- The cell type alone cannot be established as the cause from this report.

The reported capacitance and slew exceed the library-characterised limits. Therefore, the 28.82 ns delay should be interpreted cautiously because the timing calculation may involve extrapolation beyond the characterised operating range.

### Conclusion

The large clock-to-Q delay is most likely associated with the high fanout and heavy capacitive loading on the flip-flop output.

The output net drives 512 direct A21OI B1 input connections, and the reported capacitance and output slew exceed the library limits.

The report does not prove that the load is the only cause, but it strongly indicates that the output loading is a major contributor. The ideal clock input slew of 0.00 ns is not the observed cause.

---

# 10. Think Further – Minimum Clock Period at Typical Corner

## Question

At the typical corner (`tt_025C_1v80`), the setup slack changes from +0.81 ns in the reference STA to -0.34 ns in the custom STA.

This means that the design fails timing with a 9.25 ns clock period.

**What is the smallest clock period that passes setup timing at the typical corner?**

## 10.1 Theoretical Calculation

Reference STA:

- Clock period = 10.00 ns
- Setup slack = +0.81 ns

Custom STA:

- Clock period = 9.25 ns
- Setup uncertainty = 0.40 ns

Formula:

```text
Custom Setup Slack =
Reference Setup Slack
+ (Custom Period - Reference Period)
- Setup Uncertainty
```

Substituting:

```text
Slack = 0.81 + (P - 10.00) - 0.40
```

For zero slack:

```text
0 = 0.81 + P - 10.00 - 0.40

P = 9.59 ns
```

Therefore, **9.59 ns is the theoretical zero-slack boundary**.

A clock period slightly greater than 9.59 ns is required to obtain positive setup slack.

## 10.2 Experimental Verification Using OpenSTA

To verify the calculated result, the custom SDC file was modified and the design was tested with a clock period of **9.60 ns**.

The setup and hold uncertainties were kept unchanged.

### Modified Custom SDC

```tcl
create_clock -name core_clock -period 9.60 [get_pins pll/CLK]

set_clock_uncertainty -setup 0.40 [get_clocks core_clock]
set_clock_uncertainty -hold 0.02 [get_clocks core_clock]
```

OpenSTA was rerun for all 13 PVT corners.

### Typical Corner Result – tt_025C_1v80

The new timing report shows:

```text
Startpoint: _9175_
Endpoint: _8540_

Setup slack: +0.01 ns (MET)

Startpoint: _9167_
Endpoint: _8135_

Hold slack: +0.30 ns (MET)
```

## 10.3 Comparison

| Parameter | 9.25 ns Clock | 9.60 ns Clock |
|---|---:|---:|
| Worst Setup Slack | -0.34 ns | +0.01 ns |
| Worst Hold Slack | +0.23 ns | +0.30 ns |
| Setup Timing | VIOLATED | MET |
| Hold Timing | MET | MET |

### Conclusion

The theoretical calculation gives a zero-slack boundary of approximately 9.59 ns.

The experimental OpenSTA run at 9.60 ns produces a positive setup slack of +0.01 ns and a hold slack of +0.30 ns.

Therefore, **9.60 ns is the smallest passing clock period tested in this experiment at the typical corner (`tt_025C_1v80`)**.

This experiment verifies that a slightly relaxed clock period allows the design to meet setup timing at the typical corner.

---

# 11. Prediction vs Actual STA Results

The predicted setup and hold slack values at the focus corner are compared with the actual custom STA results.

| Parameter | Predicted Value | Actual STA Value |
|---|---:|---:|
| Setup Slack | -31.36 ns | -31.36 ns |
| Hold Slack | +1.11 ns | +1.11 ns |

### Observations

- The predicted setup slack matches the actual STA result.
- The predicted hold slack also matches the actual STA result.
- Setup timing is violated at the selected slow corner.
- Hold timing is satisfied.
- The results confirm the effect of the custom clock period and uncertainty constraints.

---

# 12. Overall Project Conclusion

This project demonstrates the functional verification and timing analysis of VSDBabySoC using Yosys, Icarus Verilog, GTKWave and OpenSTA.

The RTL and gate-level simulation waveforms match at the selected checkpoint of 38.02 µs, with `RV_TO_DAC = 0x35D` and `OUT = 1`.

Reference and custom STA are performed across 13 PVT corners. The custom constraints introduce additional setup timing pressure, resulting in negative setup slack in several corners, while hold timing remains satisfied across all corners.

At the focus corner `ss_n40C_1v40`, the predicted and actual setup slack is -31.36 ns, and the predicted and actual hold slack is +1.11 ns.

The detailed timing investigation identifies flip-flop `_9175_` (`sky130_fd_sc_hd__dfxtp_1`) as the starting point of the critical setup path. Its output net has 512 direct A21OI B1 input connections, with an output capacitance of 1.17 pF and an output slew of 37.06 ns. These observations indicate that high fanout and heavy output loading are likely major contributors to the large clock-to-Q delay.

Finally, the additional typical-corner experiment confirms that a 9.60 ns clock period produces positive setup slack of +0.01 ns and hold slack of +0.30 ns.

Overall, this project provides practical experience in RTL synthesis, gate-level simulation, multi-corner STA, timing constraint analysis, critical path investigation and timing report interpretation.

---
