# Floorplan and extracted circuit inventory

[Overview](../README.md) · [Input and control](control.md) · [Rings](design.md) · [Readout](readout.md)

![Annotated floorplan with the input cells by the pads and the readout to the left](figures/floorplan.png)

## Placement decisions

- **Pad interfaces.** Each input buffer sits near its input pad. The level shifter marks the transition to the core voltage domain. The register banks sit on the path to the oscillator and MUX controls.
- **Oscillator rows.** A and B sit in the upper central area. A keeps neighboring gate connections short. B repeats a switch and capacitor cell beside each stage. C sits below the two rows so the 12 separate bank routes can reach the alternating stage outputs.
- **Shared readout.** Three local inverters drive the routes toward the selector on the left. The NAND MUX and five DFFs share a 6 µm row height. The last driver uses folded output devices close to the pad.
- **Power routing.** VDDIO supplies the 3.3 V input buffers. VDD supplies the 1.8 V receivers, registers and readout. VDDstress supplies the rings at a nominal 1.8 V. The separate supplies share VSS and let the power tests distinguish oscillator activity from readout activity.

The area excluding I/O pads is 780 × 334.75 µm = 0.2611 mm². The 161.79 × 178.13 µm RO C bounding box alone occupies about 11% of this rectangle. Its capacitor bank routing and array dominate its footprint.

![Full chip layout including the pad ring and routing layers](figures/top-layout.png)

## What the extractor produced

The table counts MOS instance lines and intentional VPP cells in the final Quantus-derived HSPICE deck. It counts separately extracted parallel fingers individually. The count excludes extracted parasitic capacitors, testbench sources and the 25 pF external load. A slash denotes a hierarchy boundary.

| Circuit | Instance group | MOS instances | VPP cells | How to check the count |
| --- | --- | ---: | ---: | --- |
| Pad buffers | I13–I19 | 63 | 0 | Seven copies of 3 + 6 fingers |
| Receivers | I20–I26 | 28 | 0 | Seven pairs of CMOS inverters |
| Control | I27–I31 | 110 | 0 | Five 22-device DFFs |
| RO A | I12/I0 | 80 | 0 | 24 × 3 inverter fingers and 8 NAND fingers |
| RO B | I12/I2 | 236 | 125 | Base ring, 25 × 6 switch fingers and two address inverters |
| RO C | I12/I3 | 80 | 144 | Base ring and 12 × 12 capacitor bank |
| Isolation | I12/I4–I6 | 9 | 0 | Three inverters |
| Selector | I12/I7 | 81 | 0 | Three copies of 3 + 3 × 8 fingers |
| Divider | I12/I8 | 110 | 0 | Five 22-device DFFs |
| Output driver | I37 | 44 | 0 | Two polarities × (1 + 1 + 4 + 16) |
| **Total** | | **841** | **269** | |

## Physical checks

The [team report](project-report.pdf) records a top-level DRC pass and LVS match. The extracted deck gives a separate way to check intent. Twelve distinct RO C nodes each carry twelve VPP devices to VSS. Each of the 25 RO B load cells has four small VPP units and one larger unit. Counts alone would miss a bank connected to the wrong node, so the review also follows the capacitor terminals and the divider feedback nets.

The design figures throughout these notes come from the team's report. The architecture diagram summarizes the extracted signal path. Device names and dimensions refer to the final integrated implementation.
