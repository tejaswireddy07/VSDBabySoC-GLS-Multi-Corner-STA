create_clock -name core_clock -period 9.25 [get_pins pll/CLK]

set_clock_uncertainty -setup 0.40 [get_clocks core_clock]
set_clock_uncertainty -hold 0.02 [get_clocks core_clock]
