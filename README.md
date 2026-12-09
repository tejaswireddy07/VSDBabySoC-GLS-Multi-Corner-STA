# VSDBabySoC – Gate-Level Simulation and Multi-Corner STA Using OpenSTA

## 1. Project Overview

This project performs Gate-Level Simulation (GLS) and Static Timing Analysis (STA) on the VSDBabySoC design using Yosys, Icarus Verilog, GTKWave and OpenSTA.

The main objectives are:
- Compare RTL simulation and Gate-Level Simulation.
- Verify output signals at a specific checkpoint.
- Perform multi-corner STA across 13 PVT corners.
- Analyze setup and hold timing.
- Compare reference and custom timing constraints.
- Identify critical timing paths and the largest-delay cell.

## 2. Tools Used

| Tool | Purpose |
|---|---|
| Yosys | Logic synthesis |
| Icarus Verilog | Gate-Level Simulation |
| GTKWave | Waveform analysis |
| OpenSTA | Static Timing Analysis |
| Sky130 HD | Standard cell library |
| Python | Graph generation |

## 3. Project Parameters

| Parameter | Value |
|---|---|
| Clock period | 9.25 ns |
| Setup uncertainty | 0.40 ns |
| Hold uncertainty | 0.02 ns |
| Focus corner | ss_n40C_1v40 |
| GLS checkpoint | 38.02 µs |
| Synthesis corner | tt_025C_1v80 |
| PVT corners | 13 |

## 4. GLS – RTL vs Gate-Level Simulation

VSDBabySoC RTL is synthesized using Yosys to generate a gate-level netlist.

The post-synthesis netlist is simulated using Icarus Verilog. GTKWave is used to compare RTL and GLS waveforms.

### Checkpoint Comparison – 38.02 µs

| Signal | RTL Simulation | Gate-Level Simulation |
|---|---|---|
| RV_TO_DAC | 0x35D | 0x35D |
| OUT | 1 | 1 |

The observed RV_TO_DAC and OUT values match in both simulations at the checkpoint.

## 5. Reference Multi-Corner STA

Reference timing analysis is performed using a 10 ns clock period without clock uncertainty.

### Reference Results

| PVT Corner | Setup Slack (ns) | Hold Slack (ns) |
|---|---:|---:|
| tt_025C_1v80 | +0.81 | +0.32 |
| ff_100C_1v65 | +2.84 | +0.25 |
| ff_100C_1v95 | +4.37 | +0.20 |
| ff_n40C_1v56 | +0.29 | +0.30 |
| ff_n40C_1v65 | +1.75 | +0.26 |
| ff_n40C_1v76 | +2.89 | +0.23 |
| ss_100C_1v40 | -13.76 | +0.91 |
| ss_100C_1v60 | -6.61 | +0.65 |
| ss_n40C_1v28 | -61.38 | +1.84 |
| ss_n40C_1v35 | -38.83 | +1.36 |
| ss_n40C_1v40 | -30.21 | +1.13 |
| ss_n40C_1v44 | -25.61 | +1.00 |
| ss_n40C_1v76 | -7.15 | +0.51 |

## 6. Custom Multi-Corner STA

Custom constraints:

- Clock period: 9.25 ns
- Setup uncertainty: 0.40 ns
- Hold uncertainty: 0.02 ns

### Custom Results

| PVT Corner | Setup Slack (ns) | Hold Slack (ns) |
|---|---:|---:|
| tt_025C_1v80 | -0.34 | +0.30 |
| ff_100C_1v65 | +1.69 | +0.23 |
| ff_100C_1v95 | +3.22 | +0.18 |
| ff_n40C_1v56 | -0.86 | +0.28 |
| ff_n40C_1v65 | +0.60 | +0.24 |
| ff_n40C_1v76 | +1.74 | +0.21 |
| ss_100C_1v40 | -14.91 | +0.89 |
| ss_100C_1v60 | -7.76 | +0.63 |
| ss_n40C_1v28 | -62.53 | +1.82 |
| ss_n40C_1v35 | -39.98 | +1.34 |
| ss_n40C_1v40 | -31.36 | +1.11 |
| ss_n40C_1v44 | -26.76 | +0.98 |
| ss_n40C_1v76 | -8.30 | +0.49 |

## 7. STA Graphs

Four graphs are generated to compare reference and custom constraints:

1. Worst Setup Slack vs PVT Corner
2. Worst Hold Slack vs PVT Corner
3. WNS vs PVT Corner
4. TNS vs PVT Corner

## 8. Detailed Timing Analysis

Focus corner: **ss_n40C_1v40**

### Setup Path

- Startpoint: `_9175_`
- Endpoint: `_8540_`
- Cell: `sky130_fd_sc_hd__a21oi_1`
- Cell delay: 8.08 ns
- Data arrival time: 36.90 ns
- Data required time: 5.54 ns
- Setup slack: -31.36 ns (VIOLATED)

### Hold Path

- Startpoint: `_9167_`
- Endpoint: `_8135_`
- Launch clock-to-Q delay: 0.91 ns
- Data arrival time: 0.92 ns
- Data required time: -0.20 ns
- Hold slack: +1.11 ns (MET)

## 9. Step 6 – Critical Cell Analysis

The cell with the largest delay on the worst setup path is:

- Cell: `_9175_`
- Cell type: `sky130_fd_sc_hd__dfxtp_1`
- Clock-to-Q delay: 28.82 ns
- Output capacitance: 1.17
- Output slew: 37.06

The large clock-to-Q delay is the largest reported delay contribution. The output capacitance and slew are also relevant to the cell's timing behaviour.

## 10. Observations

- RTL and GLS output values match at the selected checkpoint.
- Setup timing violations occur in several PVT corners.
- Hold timing passes in all 13 reference and custom corners.
- The ss_n40C_1v28 corner has the worst setup slack.
- The focus corner ss_n40C_1v40 has a custom setup slack of -31.36 ns.
- Custom constraints reduce setup slack compared with the reference constraints.

## 11. Conclusion

This project demonstrates GLS verification and multi-corner STA using OpenSTA. RTL and gate-level simulation results match at the selected checkpoint. Multi-corner analysis identifies setup timing violations, while hold timing passes across all 13 corners. Detailed timing analysis identifies the critical setup path and the cell with the largest delay contribution.

