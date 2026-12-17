# Input interface and control registers

[Overview](../README.md) · [Oscillators](design.md) · [Readout](readout.md) · [Timing tests](verification.md)

A write travels through four inverters before it reaches the core. The first pair drives the interconnect at 3.3 V. The second pair translates the voltage and restores the edge at 1.8 V. Seven copies of this path carry five data bits and two strobe signals.

<img src="figures/control-bank.png" alt="Seven input paths feeding the two strobe domains" width="600">

## Input buffer

The first inverter presents a smaller input capacitance to the pad. Doubling both widths in the second stage gives it more drive for the route to the receiver. Both stages use SKY130 thick-oxide devices. The FO4 and FO8 labels below identify the team's size choices.

| Stage | Supply | Device family | NMOS W (µm) | PMOS W (µm) | L (µm) |
| --- | ---: | --- | ---: | ---: | ---: |
| Input buffer 1 · FO4 | 3.3 V | `g5v0d10v5` | 1.68 | 3.36 | 0.50 |
| Input buffer 2 · FO8 | 3.3 V | `g5v0d10v5` | 3.36 | 6.72 | 0.50 |
| Receiver 1 | 1.8 V | `g5v0d10v5` | 0.50 | 1.25 | 0.50 |
| Receiver 2 | 1.8 V | `01v8` | 0.42 | 1.05 | 0.15 |

Widths are totals across parallel fingers. For example, four 1.68 µm PMOS devices drive the second buffer output. The two inversions preserve the external logic polarity.

| Buffer schematic | Buffer layout |
| --- | --- |
| ![Two cascaded inverters with increasing width](figures/input-driver.png) | ![Two inverter cells sharing the VDDIO and VSS rails](figures/input-layout.png) |

## High-to-low level shifter

Both inverters in the receiver draw power from the core rail. On a rising pad transition, the first stage sees 3.3 V at its gates and drives its drain node low. The second stage then produces a 1.8 V high. On a falling transition, the intermediate node charges only to the core rail. This bounds the voltage presented to the core inverter.

The team considered a cross-coupled DCVSL receiver. For this downward translation, the two-inverter solution avoids the need to overcome a cross-coupled pull-up during switching. A PMOS-to-NMOS width ratio of 2.5 in each receiver stage helps balance the two edges. Separate diffusion regions accommodate the different device families.

| Receiver schematic | Receiver layout |
| --- | --- |
| ![Thick-oxide input and core restoring stages powered from VDD low](figures/level-shifter.png) | ![Separate device regions between common core rails](figures/shifter-layout.png) |

## Positive-edge storage cell

Each DFF uses seven CMOS inverters, including a local clock inverter, and four transmission gates. That gives 22 MOS devices. Inverters and switches use the same 0.42 µm NMOS and 1.05 µm PMOS widths at L = 0.15 µm.

| Clock phase | Master | Slave and Q |
| --- | --- | --- |
| Low | Input path conducts and tracks D. | Feedback holds the previous output. |
| Rising | Input path closes and feedback retains the sampled bit. | The slave accepts the master's stored value. |
| High | Master holds its sample. | Changes on D cannot reach Q through the closed master. |
| Falling | Master resumes tracking. | The slave closes its feedback loop. |

Opening the local feedback path during a write removes the need for the input to overpower the stored state. The cost is clock loading from the switches and local inverter. The layout keeps PMOS and NMOS devices in two continuous diffusion strips. The same cell also serves as a toggle stage in the [divider](readout.md).

| Master–slave schematic | Reusable DFF layout |
| --- | --- |
| ![Two transmission-gate latches and clock inverter](figures/dff.png) | ![DFF diffusion rows, local interconnect and power rails](figures/dff-layout.png) |

## Register map

| Rising edge | External data | Stored nets | Function |
| --- | --- | --- | --- |
| `strobe1` | `en_osc` | `en_osc_` | Enables all three NAND feedback loops |
| `strobe1` | `a1 a0` | `a1_ a0_` | Selects the load attached to each RO B stage |
| `strobe2` | `en_out2 en_out1` | `en_out2_ en_out1_` | Chooses the clock source for the divider |

A trailing underscore on these extracted nets marks the internal signal. The value has the same polarity as the sampled pad input. For example, the enable path runs from `en_osc` through buffer I14, receiver I21 and DFF I27 to `en_osc_`. The strobe passes through I13 and I20 to reach I27's clock.

The storage cell has no explicit reset input. A test that needs a known idle state should write disable and the desired selection before interpreting the waveform. Data must settle around the rising strobe. The archived tests exercise functional capture with separated events and do not characterize minimum setup or hold times.

## Reading the enable waveform

![TB1, with enable changes between strobe edges and oscillation only during the captured enable interval](figures/tb1.png)

In TB1, the pad enable goes high during 320–330 ns. The registers capture it on the 380–390 ns strobe ramp. The pin goes low during 440–450 ns, yet the rings keep running until the next rising strobe at 560–570 ns. This explains the gap between an external enable transition and oscillator activity. [See the complementary retention test in TB5](verification.md).
