read_liberty /home/tejaswi/open_pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_n40C_1v28.lib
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
