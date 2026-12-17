# From an internal ring to the output pad

[Overview](../README.md) · [Control register map](control.md) · [Oscillators](design.md) · [Power tests](verification.md)

The readout has two constraints. A fast ring can exceed 1 GHz, and the pad presents a 25 pF load. A shared path lets one divider and one large driver serve all three rings. This also makes the downstream measurement path common across experiments.

## Isolating the rings

Each ring drives one local inverter on the 1.8 V core supply. The inverter presents a fixed gate load to the loop and drives the wires to the MUX. Its inversion changes phase while preserving frequency. The table uses names from the extracted top level, with a slash marking a hierarchy boundary.

| Ring | Inverter | Input | Buffered MUX data |
| --- | --- | --- | --- |
| A | I12/I4 | RO_A | I12/net11 |
| B | I12/I5 | RO_B | I12/net4 |
| C | I12/I6 | I12/net8 | I12/net3 |

The C branch takes its signal from the loop return. The simulation probes `RO_C1` and `RO_C2` expose fast and slow internal transitions. They share the loop frequency. Selecting C at the pad gives a divided frequency measurement, while the internal probes are needed to measure the slew difference.

## Static CMOS multiplexer

Each 2:1 cell computes `Y = NAND(NAND(D0, ¬S), NAND(D1, S))`. One inverter supplies the complemented select. With S low, the D1 NAND output stays high and the second NAND restores D0. With S high, D1 propagates instead. Three copies use three inverters and nine NAND2 gates in total.

<img src="figures/mux.png" alt="Two levels of 2-to-1 selection, with a three-NAND implementation below" width="460">

Let A, B and C represent the buffered signals, S2 the stored EN_OUT2 bit and S1 the stored EN_OUT1 bit. The first level computes `L = S2 ? B : 0` and `H = S2 ? C : A`. The second computes `CLK = S1 ? H : L`. This arrangement places S2 on the first level even though it is written first in the two-bit word.

| S2 S1 | L | H | Divider clock | Consequence |
| --- | --- | --- | --- | --- |
| `00` | 0 | A | 0 | Divider stops. OUT can retain either logic level. |
| `01` | 0 | A | A | Read the reference. |
| `10` | B | C | B | Read the independently programmed load. |
| `11` | B | C | C | Read the alternating-load ring. |

The three cells share continuous supply rails in a 6 µm row. The two first-level cells sit next to the final selector. This reuses the same gate layouts as the rings. Static gates restore logic levels, but independent oscillator phases can produce a shortened clock pulse during a live selection change. For a clean frequency comparison, select the source before enabling and exclude startup from the measurement.

![Three NAND-based selector cells in a common row](figures/mux-layout.png)

## Five-stage ripple divider

Each positive-edge flip-flop samples its own complemented output. If Q is low, D is high, so the next rising clock sets Q. The following edge clears it. Two clock periods therefore produce one full Q cycle. In the first four cells, **Q̅ also clocks the following stage**. A falling Q creates the next rising Q̅. The last cell's Q drives the buffer.

![Five DFFs with complemented feedback and interstage clocks](figures/divider.png)

| Stage | Cell under I12/I8 | Clock source | D and Q̅ under I12/I8 | Ideal rate at TT with A selected |
| ---: | --- | --- | --- | ---: |
| 1 | I0 | I12/net1 | net17 | 371.019 MHz |
| 2 | I1 | Stage 1 Q̅ | net18 | 185.509 MHz |
| 3 | I5 | Stage 2 Q̅ | net19 | 92.755 MHz |
| 4 | I6 | Stage 3 Q̅ | net20 | 46.377 MHz |
| 5 | I3 | Stage 4 Q̅ | net1 | 23.189 MHz |

The rows are calculated from 742.0376 MHz. Stage 5 drives top-level `net6`. The divider is asynchronous, so changes ripple through the cells with propagation delay. Adjacent placement keeps feedback and clock connections local.

![Five identical DFFs arranged in a single shared-rail row](figures/divider-layout.png)

### Why the fifth stage matters

Four stages look sufficient at TT. At FF, the measured ring rate of 1,000.4 MHz gives 62.525 MHz after four stages and 31.2625 MHz after five. Only the latter satisfies the 50 MHz pad limit across the tested corners. TB2 independently measured 31.2658 MHz on the FF output. Its small difference from the calculation reflects the separately measured time windows and printed precision.

## Tapered 25 pF driver

The divider sees a minimum-size first inverter. Each successive stage multiplies both transistor widths by four and keeps Wp/Wn at 2.5. This spreads the load increase across the chain. An even number of stages preserves the final Q polarity. The last two stages use parallel fingers so the wide devices fit beside the smaller stages.

![Transistor-level sizing of all four output inverters](figures/output-sizes.png)

| Stage | Relative size | NMOS total W (µm) | PMOS total W (µm) | Parallel devices per polarity | Output |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 1× | 0.42 | 1.05 | 1 | I37/net4 |
| 2 | 4× | 1.68 | 4.20 | 1 | I37/net5 |
| 3 | 16× | 6.72 | 16.80 | 4 | I37/net3 |
| 4 | 64× | 26.88 | 67.20 | 16 | OUT |

All channels are 0.15 µm long. The final pull-up width comes from 16 × 4.20 µm. The pull-down uses 16 × 1.68 µm. In TB2 at TT the pad extrema over 400–800 ns were −0.91 mV and 1.8016 V with the external capacitor attached.

<img src="figures/output-layout.png" alt="Tapered output buffer with the largest finger array at the right" width="650">

### A power check from the load alone

Charging 25 pF through one full 1.8 V swing draws approximately **81 pJ per cycle** from the supply. Multiplying by the TT pad rate of 23.1925 MHz gives **1.879 mW**. A hypothetical full-swing pad toggling directly at 742.0376 MHz would require about **60.1 mW** just to charge that load. The latter is an estimate assuming the driver could settle at that rate.

The two TT power runs differ by 5.0912 − 2.9299 = **2.1613 mW**. The ideal external load term explains about 87% of this difference. The remaining 0.28 mW includes internal switching and model effects. The two total-power readings alone cannot apportion it among individual stages.
