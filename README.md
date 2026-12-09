# VSDBabySoC – Gate-Level Simulation and Multi-Corner Static Timing Analysis

## Project Overview

This project focuses on the functional verification and timing analysis of the VSDBabySoC design through Gate-Level Simulation (GLS) and multi-corner Static Timing Analysis (STA).

The design is synthesized using Yosys, verified through pre-synthesis and post-synthesis simulation, and analysed across 13 PVT corners using OpenSTA. The project also includes detailed setup and hold timing analysis, timing comparisons, graphical representations, and identification of the largest delay contribution.

## Assigned Parameters

| Parameter | Assigned Value |
|---|---|
| Synthesis Corner | `tt_025C_1v80` |
| Clock Pin | `pll/CLK` |
| Clock Period | 9.25 ns |
| Setup Uncertainty | 0.40 ns |
| Hold Uncertainty | 0.02 ns |
| Focus Corner | `ss_n40C_1v40` |
| GLS Checkpoint | 38.02 µs |
| PVT Corners | 13 |

---

## Step 1 – Gate-Level Simulation (GLS)

### 1.1 Synthesis

The VSDBabySoC design is synthesized using Yosys with the `tt_025C_1v80` Sky130 standard-cell library. The synthesis process generates the gate-level netlist used for post-synthesis simulation and timing analysis.

### 1.2 Pre-Synthesis and Post-Synthesis Simulation

Pre-synthesis RTL simulation and post-synthesis gate-level simulation are performed using Icarus Verilog. GTKWave is used to inspect and compare the generated waveforms.

The following signals are monitored:

- `REF`
- `CLK`
- `reset`
- `RV_TO_DAC[9:0]`
- `OUT`

### 1.3 Comparison at 38.02 µs

| Signal | Pre-Synthesis | Post-Synthesis GLS |
|---|---|---|
| `RV_TO_DAC` | `0x35D` | `0x35D` |
| `OUT` | `1` | `1` |

**Result:** Both simulations produce matching observed values at the specified checkpoint. Initial unknown values may occur before reset and signal initialization.

Waveform evidence is provided in `01_GLS_Waveforms/`.

---

## Step 2 – Reference Multi-Corner STA

Reference STA is performed using a 10 ns clock period without additional clock uncertainty or I/O delay constraints.

### Reference SDC

```tcl
create_clock -period 10 [get_pins pll/CLK]
```

### Reference STA Results

| PVT Corner | Setup Slack (ns) | Hold Slack (ns) | WNS (ns) | TNS (ns) |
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

The reference analysis establishes the baseline timing performance across all 13 PVT corners.

---

## Step 3 – Timing Prediction

The expected timing changes are calculated for the focus corner `ss_n40C_1v40` before applying the custom constraints.

**Reference setup slack:** -30.21 ns  
**Reference hold slack:** +1.13 ns

### Setup Slack Prediction

```text
Custom Setup Slack
= -30.21 + (9.25 - 10.00) - 0.40
= -31.36 ns
```

### Hold Slack Prediction

```text
Custom Hold Slack
= 1.13 - 0.02
= +1.11 ns
```

| Parameter | Predicted Value |
|---|---:|
| Custom Setup Slack | -31.36 ns |
| Custom Hold Slack | +1.11 ns |

The calculations and predicted timing graph are included in `05_Handwritten_Analysis/`.

---

## Step 4 – Custom Multi-Corner STA

Custom timing constraints are applied using the assigned clock period and uncertainty values.

### Custom SDC

```tcl
create_clock -name core_clock -period 9.25 [get_pins pll/CLK]

set_clock_uncertainty -setup 0.40 [get_clocks core_clock]
set_clock_uncertainty -hold 0.02 [get_clocks core_clock]
```

### Custom STA Results

| PVT Corner | Setup Slack (ns) | Hold Slack (ns) | WNS (ns) | TNS (ns) |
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

### Timing Graphs

Four graphs are generated to analyse timing performance across the PVT corners:

1. Worst Setup Slack vs PVT Corner
2. Worst Hold Slack vs PVT Corner
3. WNS vs PVT Corner
4. TNS vs PVT Corner

The generated graphs are available in `03_Graphs/`.

---

## Step 5 – Detailed Setup and Hold Timing Analysis

Detailed timing analysis is performed for the focus corner:

**`ss_n40C_1v40`**

### 5.1 Setup Path – Maximum Delay

| Parameter | Value |
|---|---|
| Startpoint | `_9175_` |
| Startpoint Cell | `sky130_fd_sc_hd__dfxtp_1` |
| Intermediate Cell | `_6573_` (`a21oi_1`) |
| Endpoint | `_8540_` |
| Clock-to-Q Delay | 28.82 ns |
| Output Capacitance | 1.17 |
| Output Slew | 37.06 |
| A21OI Cell Delay | 8.08 ns |
| Data Arrival Time | 36.90 ns |
| Data Required Time | 5.54 ns |
| Setup Slack | **-31.36 ns (VIOLATED)** |

The data arrival time exceeds the required time, resulting in a negative setup slack.

### 5.2 Hold Path – Minimum Delay

| Parameter | Value |
|---|---|
| Startpoint | `_9167_` |
| Startpoint Cell | `sky130_fd_sc_hd__dfxtp_1` |
| Endpoint | `_8135_` |
| Clock-to-Q Delay | 0.91 ns |
| Output Slew | 0.06 |
| Data Arrival Time | 0.92 ns |
| Data Required Time | -0.20 ns |
| Hold Slack | **+1.11 ns (MET)** |

The positive hold slack indicates that the reported hold timing requirement is satisfied.

---

## Step 6 – Largest Delay Cell Identification

The detailed setup timing report is examined to identify the largest delay contribution in the analysed path.

| Parameter | Value |
|---|---|
| Cell Instance | `_9175_` |
| Cell Type | `sky130_fd_sc_hd__dfxtp_1` |
| Clock-to-Q Delay | 28.82 ns |
| Output Capacitance | 1.17 |
| Output Slew | 37.06 |

The identified flip-flop contributes a clock-to-Q delay of 28.82 ns. The intermediate A21OI cell `_6573_` contributes an additional delay of 8.08 ns.

---

## Conclusion

The VSDBabySoC design is successfully synthesized and functionally verified through pre-synthesis and post-synthesis simulation, with matching observed outputs at the specified checkpoint.

Multi-corner STA is completed across 13 PVT corners using reference and custom timing constraints. Detailed analysis at `ss_n40C_1v40` identifies a setup violation of -31.36 ns, while the hold requirement is satisfied with +1.11 ns slack.

The project also includes timing graphs, detailed timing reports, largest-delay cell identification, and handwritten analysis, providing a complete record of the GLS and STA verification process.
