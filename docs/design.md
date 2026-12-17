# Circuit design and layout

[Project overview](../README.md) · [Verification notes](verification.md)

## Reference ring

A two-input NAND gate closes a feedback loop through 24 inverters. A low enable holds the NAND output high. A high enable turns it into the twenty-fifth inverting stage. At 742.04 MHz the period is 1.348 ns. Dividing that by 50 gives an effective average stage delay of about 27 ps.

![RO A layout with a NAND gate and 24 inverters placed in a single row](figures/ro-a.png)

The reference cell occupies 50.87 × 6.00 µm. Adjacent cells share supply rails and use short local routes. Each inverter uses a 1.68 µm NMOS and a 3.36 µm PMOS, both with 0.15 µm channel length. The NAND pull-down stack uses two 3.36 µm NMOS devices in series.

![TT transient simulation showing RO A and the divided output](figures/ro-a-tt.png)

At TT, ten RO A periods span 13.4764 ns. Five output periods span 215.5872 ns. These measurements give a division ratio of 31.9948.

## Programmable load

RO B repeats a switched load at all 25 stage outputs. Complementary NMOS and PMOS switches connect each branch across the full signal swing.

| Address `a1 a0` | Connected branch | TT frequency relative to RO A |
| --- | --- | ---: |
| `01` | C0, three identical small VPP units in series | 40.3% |
| `10` | C1, one small and one larger unit in parallel | 31.6% |
| `11` | Both branches in parallel | 25.2% |

The corresponding design targets were 50%, 33%, and 25% of the reference frequency. The lightest setting had the largest relative error, about −19.4%. Even when a branch is disconnected, the switch diffusion and wiring still load the ring. Reducing the capacitor alone cannot eliminate this delay.

## Alternating load

RO C uses 144 vertical parallel-plate (VPP) capacitor units. Twelve banks connect to alternating inverter outputs, with the other plate tied to ground. Each loaded stage drives a large shunt capacitance. Its neighbor drives a much lighter node and restores a sharp edge.

| Capacitor array and gate row | Gate row detail |
| --- | --- |
| ![Twelve banks of twelve capacitors above the ring](figures/ro-c.png) | ![Local connections along the RO C inverter row](figures/ro-c-gates.png) |

The RO C layout occupies 161.79 × 178.13 µm. The capacitor array accounts for most of this area. In the project extraction flow, connections to the capacitor cells had to reach their recognized metal-2 terminals. Checking the extracted node names exposed opens that were difficult to spot visually.

## Readout and control

The first input stage in each level shifter uses thick-oxide devices to receive a 3.3 V signal. The second stage restores a 1.8 V logic signal. The rising edge of `strobe1` captures oscillator enable and load selection. The rising edge of `strobe2` captures the output selection.

| `en_out2 en_out1` | Divider input |
| --- | --- |
| `00` | Ground, stopping output switching |
| `01` | Buffered RO A |
| `10` | Buffered RO B |
| `11` | Buffered RO C |

Each divider stage feeds its complemented output back to D and clocks the next stage from Q. Five stages give a division factor of 32. Four inverters with a width ratio of four between stages drive the external load.

![Top-level layout with the pad ring and all metal layers visible](figures/top-layout.png)
