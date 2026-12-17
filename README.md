# SKY130 ring oscillator test chip

[Team report](docs/project-report.pdf) · [Design notes](docs/design.md) · [Measurement data](results/measurements.csv)

How much can a capacitor change a transistor’s switching conditions? We designed a **130 nm CMOS test chip** with three 25-stage ring oscillators to study switching frequency, capacitive loading, and input slew as factors in hot-carrier degradation.

In post-layout simulation, the reference oscillator ran at **742.04 MHz** at the typical process corner. A second ring provided three programmable frequencies. In the third ring, alternating capacitor banks produced a **28.75× difference in rise time** between two nodes oscillating at the same frequency.

![Annotated chip floorplan showing the three oscillators, capacitor array, control logic and output path](docs/figures/floorplan.png)

*Team project · ECE 482 Digital IC Design · University of Illinois Urbana-Champaign · Fall 2026*

## Three experiments on one chip

Each ring uses an enable NAND gate and 24 inverters. A dedicated 1.8 V stress rail supplies the rings. The control path translates 3.3 V inputs to the 1.8 V core domain and captures settings in strobe-controlled registers.

| Ring | What changes | What we observed at TT |
| --- | --- | --- |
| **A · Reference** | Each stage drives the next gate and local wiring. | 742.04 MHz, 1.06% below the 750 MHz target |
| **B · Programmable load** | Transmission gates select one or both capacitor branches at every stage. | 299.22, 234.57, and 187.33 MHz as load increases |
| **C · Alternating load** | Twelve banks of twelve parallel VPP capacitors load alternate inverter outputs. | Both taps run at 22.50 MHz, with very different edge times |

A 4:1 multiplexer selects a ring or a grounded idle input. Five toggle stages divide the selected frequency by 32. A four-stage tapered buffer then drives the 25 pF output load.

## Why five divider stages?

At the fast corner, RO A reached **1,000.4 MHz**. Four stages would have produced about 62.5 MHz, above the 50 MHz output limit. Five stages brought the simulated output to **31.27 MHz**.

| Selected signal | SS (MHz) | TT (MHz) | FF (MHz) | TT output after division (MHz) |
| --- | ---: | ---: | ---: | ---: |
| RO A | 516.03 | 742.04 | 1,000.40 | 23.193 |
| RO B · `01` | 211.11 | 299.22 | 399.80 | 9.349 |
| RO B · `10` | 168.01 | 234.57 | 309.71 | 7.335 |
| RO B · `11` | 134.50 | 187.33 | 246.94 | 5.855 |
| RO C · fast tap | 16.44 | 22.50 | 28.15 | 0.703 |

SS, TT, and FF denote slow, typical, and fast transistor corners. The RO B codes are ordered `a1 a0`. [View all 15 frequency comparisons](results/frequencies.csv).

## Same frequency, different edges

RO C makes it possible to compare two input transitions without changing the number of switching cycles. At TT, the fast tap rose in **139 ps** and the loaded tap rose in **4.01 ns**. The corresponding fall times were **84.6 ps** and **2.42 ns**. The slow-to-fast ratios were **28.75×** on rising edges and **28.63×** on falling edges, measured between 10% and 90% of the supply.

![HSPICE waveforms of the fast and capacitor-loaded RO C nodes with annotated rise and fall times](docs/figures/ro-c-tt.png)

## Layout and power

The team completed schematic design and layout in Cadence Virtuoso, extracted parasitics with Quantus, and simulated the extracted circuit in HSPICE. The final report records a top-level DRC and LVS pass. The layout measures **780 × 334.75 µm**, about **0.261 mm²** excluding I/O pads.

With the rings still running, selecting the idle input reduced average simulated chip power from **5.09 mW to 2.93 mW** at TT. This **42.45% reduction** comes primarily from stopping the divider and output driver. A separate shutdown test verified that the selected output survived oscillator shutdown and restart at all three corners.

The simulations characterize switching conditions and terminal voltages. Measuring long-term degradation would require comparing frequency before and after a controlled stress interval.

## Explore the design

- [Circuit design, layout details, and waveforms](docs/design.md)
- [Test methods and interpretation](docs/verification.md)
- [Transition times by corner](results/transitions.csv) and [all 279 scalar measurements](results/measurements.csv)

Run the following command with Python 3.9 or later to check the archived data and print the key results. It uses only the standard library.

```bash
python3 scripts/check_results.py
```


This portfolio includes the team report, selected figures, and simulation data. The design database, simulator decks, and process models are outside this edition.
