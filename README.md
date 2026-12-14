# VSDBabySoC Gate-Level Simulation and Multi-Corner Static Timing Analysis

## 1. Project Overview

This project focuses on Gate-Level Simulation (GLS) and Multi-Corner Static Timing Analysis (STA) of the VSDBabySoC design.

The main objectives are:

- Compare RTL simulation and post-synthesis gate-level simulation.
- Perform static timing analysis across 13 PVT corners using OpenSTA.
- Compare reference and custom timing constraints.
- Evaluate setup and hold timing across different operating conditions.
- Identify critical timing paths and investigate major delay contributors.
- Estimate the minimum clock period required for positive setup timing at the typical corner.

## 2. Design and Tool Information

| Parameter | Value |
|---|---|
| Design | VSDBabySoC |
| Synthesis Tool | Yosys |
| Simulation Tool | Icarus Verilog |
| Waveform Viewer | GTKWave |
| STA Tool | OpenSTA |
| Synthesis Library | tt_025C_1v80 |
| Clock Pin | pll/CLK |
| Reference Clock Period | 10 ns |
| Custom Clock Period | 9.25 ns |
| Setup Uncertainty | 0.40 ns |
| Hold Uncertainty | 0.02 ns |
| Focus Corner | ss_n40C_1v40 |
| GLS Checkpoint | 38.02 µs |
| Number of PVT Corners | 13 |

## 3. Gate-Level Simulation

The VSDBabySoC design is synthesised using Yosys with the `tt_025C_1v80` standard-cell library.

The generated post-synthesis netlist is simulated using Icarus Verilog. The RTL and gate-level simulation waveforms are compared using GTKWave.

### Signals Observed

- REF
- CLK
- reset
- RV_TO_DAC[9:0]
- OUT

### GLS Comparison at 38.02 µs

| Signal | RTL Simulation | Gate-Level Simulation |
|---|---:|---:|
| RV_TO_DAC | 0x35D | 0x35D |
| OUT | 1 | 1 |

The RTL and gate-level simulation values match at the selected checkpoint. Initial X values can occur due to initial conditions and reset behaviour.

**Waveform evidence:** Refer to `01_GLS_Waveforms/`.

## 4. Static Timing Analysis

OpenSTA is used to evaluate the timing performance of VSDBabySoC across 13 PVT corners.

Two sets of timing constraints are applied to study the effect of clock period and clock uncertainty on setup and hold timing.

### Reference SDC

```tcl
create_clock -period 10 [get_pins pll/CLK]
```

The reference constraint uses a 10 ns clock period without additional clock uncertainty or I/O delays.

### Custom SDC

```tcl
create_clock -name core_clock -period 9.25 [get_pins pll/CLK]

set_clock_uncertainty -setup 0.40 [get_clocks core_clock]
set_clock_uncertainty -hold 0.02 [get_clocks core_clock]
```

The custom constraint uses a 9.25 ns clock period with 0.40 ns setup uncertainty and 0.02 ns hold uncertainty.

## 5. Multi-Corner STA Results

The following table compares reference and custom timing results across all 13 PVT corners.

All timing values are in nanoseconds.

| PVT Corner | Setup Ref / Custom | Hold Ref / Custom | WNS Ref / Custom | TNS Ref / Custom |
|---|---:|---:|---:|---:|
| tt_025C_1v80 | +0.81 / -0.34 | +0.32 / +0.30 | 0 / -0.34 | 0 / -172.52 |
| ff_100C_1v65 | +2.84 / +1.69 | +0.25 / +0.23 | 0 / 0 | 0 / 0 |
| ff_100C_1v95 | +4.37 / +3.22 | +0.20 / +0.18 | 0 / 0 | 0 / 0 |
| ff_n40C_1v56 | +0.29 / -0.86 | +0.30 / +0.28 | 0 / -0.86 | 0 / -438.76 |
| ff_n40C_1v65 | +1.75 / +0.60 | +0.26 / +0.24 | 0 / 0 | 0 / 0 |
| ff_n40C_1v76 | +2.89 / +1.74 | +0.23 / +0.21 | 0 / 0 | 0 / 0 |
| ss_100C_1v40 | -13.76 / -14.91 | +0.91 / +0.89 | -13.76 / -14.91 | -11503.42 / -12648.72 |
| ss_100C_1v60 | -6.61 / -7.76 | +0.65 / +0.63 | -6.61 / -7.76 | -5192.77 / -6302.45 |
| ss_n40C_1v28 | -61.38 / -62.53 | +1.84 / +1.82 | -61.38 / -62.53 | -53881.41 / -55042.96 |
| ss_n40C_1v35 | -38.83 / -39.98 | +1.36 / +1.34 | -38.83 / -39.98 | -33892.71 / -35049.20 |
| ss_n40C_1v40 | -30.21 / -31.36 | +1.13 / +1.11 | -30.21 / -31.36 | -25819.31 / -26974.12 |
| ss_n40C_1v44 | -25.61 / -26.76 | +1.00 / +0.98 | -25.61 / -26.76 | -21568.35 / -22722.35 |
| ss_n40C_1v76 | -7.15 / -8.30 | +0.51 / +0.49 | -7.15 / -8.30 | -5143.29 / -6253.07 |

### Key Observations

1. Custom constraints reduce setup slack by 1.15 ns across all corners.
2. Hold slack remains positive across all 13 PVT corners.
3. Slow corners exhibit significant setup timing violations.
4. The custom constraints introduce setup violations at `tt_025C_1v80` and `ff_n40C_1v56`.
5. The worst setup result occurs at `ss_n40C_1v28`, with a custom slack of -62.53 ns.

**STA graphs:** Refer to `03_Graphs/`.

## 6. Timing Path Analysis – Focus Corner

**Focus corner:** `ss_n40C_1v40`

Detailed setup and hold timing reports are generated to examine the critical paths.

### Setup Path

| Parameter | Value |
|---|---:|
| Startpoint | `_9175_` |
| Endpoint | `_8540_` |
| Launch Flip-Flop | sky130_fd_sc_hd__dfxtp_1 |
| Clock-to-Q Delay | 28.82 ns |
| A21OI Cell Delay | 8.08 ns |
| Output Capacitance | 1.17 |
| Output Slew | 37.06 ns |
| Data Arrival Time | 36.90 ns |
| Data Required Time | 5.54 ns |
| Setup Slack | -31.36 ns |

The setup path starts at flip-flop `_9175_` and ends at flip-flop `_8540_`. The path violates the setup timing requirement with a slack of -31.36 ns.

### Hold Path

| Parameter | Value |
|---|---:|
| Startpoint | `_9167_` |
| Endpoint | `_8135_` |
| Launch Flip-Flop | sky130_fd_sc_hd__dfxtp_1 |
| Clock-to-Q Delay | 0.91 ns |
| Output Slew | 0.06 ns |
| Data Arrival Time | 0.92 ns |
| Data Required Time | -0.20 ns |
| Hold Slack | +1.11 ns |

The hold path meets the timing requirement with a positive slack of +1.11 ns.

Detailed setup and hold timing reports are available in `02_STA_Reports/Detailed_Timing_Reports/`.

## 7. Critical Cell Investigation

The critical setup path contains the flip-flop:

`sky130_fd_sc_hd__dfxtp_1`

Netlist inspection identifies its output net as `CPU_reset_a4`, which drives 512 A21OI gate B1 inputs.

| Parameter | Value |
|---|---:|
| Cell Instance | `_9175_` |
| Cell Type | `sky130_fd_sc_hd__dfxtp_1` |
| Output Net | `CPU_reset_a4` |
| Direct Fanout Connections | 512 |
| Reported Output Capacitance | 1.17 |
| Library Maximum Capacitance | 0.311289 |
| Reported Output Slew | 37.06 ns |
| Library Maximum Transition | Approximately 9.955394 ns |
| Clock-to-Q Delay | 28.82 ns |

The output capacitance and transition time exceed the corresponding library-characterised limits. The high fanout and associated output loading are likely contributors to the large delay.

The reported clock input slew is 0.00 ns because the clock network is ideal in this analysis.

The Liberty library also produces a default operating-condition warning in OpenSTA. An explicit operating-condition test was performed, but the warning and reported timing values remained unchanged. Therefore, the reported delay should be interpreted cautiously, particularly because the output load and slew exceed the library limits.

**Detailed handwritten investigation:** Refer to `05_Handwritten_Analysis/Step6_Analysis.jpg`.

## 8. Minimum Clock Period at Typical Corner

The typical corner `tt_025C_1v80` is used to estimate the clock period required for zero setup slack under the custom setup uncertainty.

Given:

- Reference clock period = 10 ns
- Reference setup slack = +0.81 ns
- Custom setup uncertainty = 0.40 ns

The estimated setup slack is:

```text
Slack = 0.81 + (P - 10.00) - 0.40
```

For zero setup slack:

```text
0 = 0.81 + (P - 10.00) - 0.40

P = 9.59 ns
```

The calculated zero-slack clock-period boundary is **9.59 ns**. A period slightly greater than 9.59 ns is required to obtain positive setup margin, assuming the same timing path and constraints.

## 9. Conclusion

The GLS comparison confirms that the RTL and post-synthesis gate-level simulation values match at the 38.02 µs checkpoint. Multi-corner STA was successfully performed across 13 PVT corners using reference and custom timing constraints.

### Prediction vs Actual Results – Focus Corner (`ss_n40C_1v40`)

| Timing Parameter | Predicted Result | Actual Result | Status |
|---|---:|---:|---|
| Setup Slack | -31.36 ns | -31.36 ns | Matched |
| Hold Slack | +1.11 ns | +1.11 ns | Matched |

The predicted and actual timing results match exactly at the focus corner. The setup slack of -31.36 ns indicates a setup timing violation, while the hold slack of +1.11 ns confirms that the hold requirement is met.

The critical path investigation identifies flip-flop `_9175_` (`sky130_fd_sc_hd__dfxtp_1`) driving a high-fanout reset net with 512 direct connections, making output loading a likely contributor to the observed delay.

At the typical corner (`tt_025C_1v80`), the calculated zero-slack clock-period boundary is 9.59 ns under the custom setup uncertainty.

Overall, this project demonstrates GLS validation, multi-corner timing analysis, setup and hold evaluation, critical-path investigation, and the impact of clock constraints and PVT variations on SoC timing performance.
### Final Results Summary

| Analysis | Result | Observation |
|---|---:|---|
| GLS checkpoint | 38.02 µs | RTL and GLS values match |
| GLS RV_TO_DAC | 0x35D | Matching values |
| GLS OUT | 1 | Matching values |
| PVT corners analysed | 13 | Reference and custom constraints |
| Worst custom setup slack | -62.53 ns | At `ss_n40C_1v28` |
| Focus-corner setup slack | -31.36 ns | Setup violation |
| Focus-corner hold slack | +1.11 ns | Hold requirement met |
| Critical cell | `_9175_` | `sky130_fd_sc_hd__dfxtp_1` |
| Critical net fanout | 512 | High output loading |
| Estimated typical-corner zero-slack period | 9.59 ns | Under custom setup uncertainty |

---

## Repository Contents

| Folder | Description |
|---|---|
| `01_GLS_Waveforms/` | Pre-synthesis and post-synthesis waveform screenshots |
| `02_STA_Reports/` | Reference, custom and detailed timing reports |
| `03_Graphs/` | Setup slack, hold slack, WNS and TNS graphs |
| `04_Code_and_Scripts/` | Yosys scripts, SDC files, STA TCL scripts, plotting script and libraries |
| `05_Handwritten_Analysis/` | Handwritten timing analysis and supporting diagrams |
