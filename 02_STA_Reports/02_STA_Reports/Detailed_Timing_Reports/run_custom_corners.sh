#!/bin/bash

LIB_DIR="/home/tejaswi/open_pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib"
OUT_DIR="output/sta/custom/single_corner"

corners=(
tt_025C_1v80
ff_100C_1v65
ff_100C_1v95
ff_n40C_1v56
ff_n40C_1v65
ff_n40C_1v76
ss_100C_1v40
ss_100C_1v60
ss_n40C_1v28
ss_n40C_1v35
ss_n40C_1v40
ss_n40C_1v44
ss_n40C_1v76
)

for corner in "${corners[@]}"; do

    echo "======================================"
    echo "Running CUSTOM STA for: $corner"
    echo "======================================"

    cat > "$OUT_DIR/${corner}.tcl" <<TCL
read_liberty $LIB_DIR/sky130_fd_sc_hd__${corner}.lib
read_liberty src/lib/avsdpll.lib
read_liberty src/lib/avsddac.lib

read_verilog output/sta/netlist/vsdbabysoc_sta.v
link_design vsdbabysoc

read_sdc output/sta/reference/custom.sdc

report_checks -path_delay max
report_checks -path_delay min
report_wns
report_tns

exit
TCL

    sta -exit "$OUT_DIR/${corner}.tcl" \
        > "$OUT_DIR/${corner}_full.rpt" 2>&1

    if grep -q "Startpoint:" "$OUT_DIR/${corner}_full.rpt"; then
        echo "SUCCESS: Timing paths found for $corner"
    else
        echo "WARNING: No timing paths found for $corner"
    fi

done

echo "======================================"
echo "All 13 custom corner runs completed."
echo "Reports saved in: $OUT_DIR"
echo "======================================"
