# Three rings for hot-carrier stress experiments

[Overview](../README.md) · [Programming](control.md) · [Shared readout](readout.md) · [Voltage probes](verification.md)

The experiment separates three questions. How fast can the reference cells switch? How much does a distributed load change that rate? Can two transistors encounter very different input transition times while seeing the same number of cycles? The rings use the same basic cells and 25 inverting stages so that these comparisons have a common starting point.

## Shared gate design

With enable low, the NAND2 output stays high and the loop settles. With enable high, the NAND2 inverts the returning signal. The remaining 24 inversions give an odd total. A transition must propagate twice around the loop to return with its original polarity.

<img src="figures/ring-gates.png" alt="CMOS inverter and NAND2 gates on the stress supply" width="540">

| Gate | NMOS width per transistor | PMOS width per transistor | Channel length |
| --- | ---: | ---: | ---: |
| Inverter | 1.68 µm | 3.36 µm | 0.15 µm |
| Enable NAND2 | 3.36 µm | 3.36 µm | 0.15 µm |

The NAND pull-down path has two series devices. Doubling each NMOS width compensates for their series resistance to first order. The parallel PMOS network can pull up through one device, so each branch keeps the inverter's PMOS width.

## RO A · Reference delay

![RO A with an enable gate and a row of 24 inverters](figures/ro-a.png)

RO A occupies 50.87 × 6.00 µm. The short local routes minimize added wiring capacitance. The loop still sees the gate inputs, diffusion, wiring and readout tap. At TT, ten periods span 13.4764 ns. The effective stage delay is 1.34764 ns / (2 × 25) = **26.95 ps**, averaged over rising and falling propagation through the entire loop. The 742.0376 MHz result is 1.06% below the 750 MHz target.

![Reference ring and the corresponding divided TT output](figures/ro-a-tt.png)

## RO B · Switched loading at every stage

![RO B schematic with two local address inverters and a repeated load cell under each gate](figures/ro-b.png)

Each of the 25 outputs drives two independently switched capacitor branches. Two local inverters generate the address complements. A high address bit turns on the NMOS directly and the PMOS through its complement. The NMOS passes the low end of the signal well, and the PMOS maintains conduction near the high rail. Each transmission gate uses one 1.68 µm NMOS finger and two 1.68 µm PMOS fingers, all at L = 0.15 µm.

The small VPP unit is `cap_vpp_02p4x04p6_m1m2_noshield`. The larger unit is `cap_vpp_04p4x04p6_m1m2_noshield`. Call their ideal capacitances Cs and Cl. The formulas below omit switch resistance and parasitics.

| Stored a1 a0 | Connection at each stage | Ideal added C | TT target relative to A | TT result | Error vs target |
| --- | --- | --- | ---: | ---: | ---: |
| `01` | C0, three small units in series to VSS | Cs / 3 | 50% | 299.2190 MHz | −19.4% |
| `10` | C1, small and large units in parallel to VSS | Cs + Cl | 33% | 234.5706 MHz | −4.2% |
| `11` | C0 and C1 together | 4Cs / 3 + Cl | 25% | 187.3330 MHz | +1.0% |

The report specifies ±25% relative error at TT. All three settings fall within that range. For example, the lightest target is 0.50 × 742.0376 = 371.0188 MHz. The measured ratio is 40.32% of A, which gives a relative target error of −19.35%.

The smallest branch has the least margin. Even with both switches off, their drain diffusion and local wiring remain on all 25 stages. The report describes an exploratory rate near 420 MHz with both disconnected. Load code `00` is outside the three specified RO B settings. The independent **output-select** code `00` is a valid idle mode.

![RO B layout with a repeated load cell at every stage](figures/ro-b-layout.png)

<details>
<summary>Inspect one switched load in the layout</summary>

<img src="figures/ro-b-load.png" alt="A close-up of the transmission gates and the VPP cells beside the gate row" width="285">

The switch sits near the stage output to shorten the wire that remains attached when the branch is off. In extracted cell I12/I2/I51, the a0 switch leads to three small units through local nets 1, 2 and 5. The a1 switch leads to net9, shared by one small and one large unit to VSS. Each cell contributes five VPP instances.

</details>

## RO C · Alternating slew at one frequency

The enable NAND output `RO_C1` is the fast tap. Its first inverter drives `RO_C2`, which has a bank of twelve parallel `cap_vpp_11p5x11p7_l1m1m2_noshield` cells to VSS. The next inverter drives a light node and regenerates a sharper edge. The pattern repeats across 24 inverter outputs for a total of 144 cells.

![RO C schematic with the gate chain and twelve capacitor banks](figures/ro-c-schematic.png)

| TT transition | Fast tap | Loaded tap | Loaded / fast |
| --- | ---: | ---: | ---: |
| Rise, 0.18 to 1.62 V | 139.31 ps | 4,005.2 ps | 28.75× |
| Fall, 1.62 to 0.18 V | 84.59 ps | 2,421.7 ps | 28.63× |

A rising input at one inverter causes a falling output. The table compares like-direction transitions on two nodes over repeated cycles. It measures the time spent traversing the voltage window on each node, distinct from the propagation delay between nodes.

![Fast and loaded RO C edges with timing cursors](figures/ro-c-tt.png)

| Capacitor array and gate row | Gate row detail |
| --- | --- |
| ![Twelve banks above the RO C gates](figures/ro-c.png) | ![Local connections along the gate row](figures/ro-c-gates.png) |

Reaching the recognized M2 terminals mattered during layout. A visually continuous perimeter could still leave capacitor ports on separate extracted nets. For each bank, the connectivity check is twelve first terminals on one intended output and twelve return terminals on VSS. Adjacent banks must remain distinct. The final [inventory](layout.md) records the resulting counts.

## What these comparisons establish

Changing RO B's load also changes its period, so it varies more than one electrical condition. RO C keeps the cycle count common while creating different input slews. Neither comparison alone determines the amount of damage. A follow-up experiment would measure each ring's frequency before stress and again at the same readout voltage and temperature after a defined stress interval, then compare the fractional shifts.
