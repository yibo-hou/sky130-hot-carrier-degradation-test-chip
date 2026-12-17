# CMOS Test Chip for Hot-Carrier Degradation Characterization in SKY130

**ECE 482 · Digital IC Design · University of Illinois Urbana-Champaign · Fall 2026 · Team 17**

[Team report](docs/project-report.pdf) · [Input and control](docs/control.md) · [Oscillators](docs/design.md) · [Readout](docs/readout.md) · [Physical design](docs/layout.md) · [Verification](docs/verification.md)

We designed a 130 nm CMOS test chip to explore how switching rate, capacitive load and input slew affect the electrical conditions associated with hot-carrier degradation. Three ring oscillators share a programmable control circuit and a single output pad. The chip can keep all three rings running while the external readout is idle.

Our team captured the schematics and laid out the chip in Cadence Virtuoso, extracted parasitics with Quantus and simulated the integrated circuit in PrimeSim HSPICE. At the typical corner, the reference ring reached **742.04 MHz**, the slow and fast taps in RO C differed by **28.75× in rise time**, and the readout delivered **23.19 MHz into 25 pF** with RO A selected. These are post-layout simulation results. Measuring degradation itself would require a controlled stress interval and before-and-after measurements.

![Architecture from seven 3.3 V inputs through two register banks, three oscillators and a shared divided output](docs/figures/architecture.svg)

## How the chip works

### 1 · Receive and store seven external signals

Each pad drives two 3.3 V thick-oxide inverters. The second inverter doubles the drive width. A separate receiver runs from 1.8 V and uses a thick-oxide input stage followed by a core inverter. This keeps the full pad voltage away from the thin-oxide gates.

Five positive-edge D flip-flops hold the settings. Each cell uses complementary transmission gates to alternate between sampling and feedback. **Strobe 1** captures the shared enable and the two RO B load bits. **Strobe 2** independently captures the two output-select bits. The separation lets the chip stop and restart oscillation without reprogramming the readout.

[Input schematics, transistor sizes, DFF operation and write timing →](docs/control.md)

### 2 · Create three switching conditions

Each loop contains a NAND2 enable gate and 24 inverters on a dedicated 1.8 V stress supply. The common stage count makes load placement the key difference between the rings.

| Ring | Circuit choice | What it lets us compare |
| --- | --- | --- |
| **A · Reference** | Short local connections in one 50.87 µm row | Baseline speed with no intentional shunt capacitor |
| **B · Programmable** | Two transmission gates per stage select a series string, a parallel pair or both | Three operating frequencies with the same gate sizes |
| **C · Alternating** | Twelve banks of twelve capacitors load alternate inverter outputs | Two edges with the same repetition rate and different transition times |

![RO C fast and loaded taps at the typical process corner](docs/figures/ro-c-tt.png)

At TT the fast tap rises in 139 ps and the loaded tap takes 4.01 ns. The falling edges take 84.6 ps and 2.42 ns. Both nodes complete a cycle in about 44.4 ns. [See the capacitor connections, edge measurements and RO B target errors →](docs/design.md)

### 3 · Select one oscillator and divide its frequency

A dedicated inverter on each ring drives a static CMOS 4:1 multiplexer. Three NAND-based 2:1 cells select ground, A, B or C. Grounding the divider input stops downstream clock activity while the rings continue to run.

The readout limit is 50 MHz. With RO A at 1,000.4 MHz in the fast corner, dividing by 16 would leave 62.53 MHz. **Five toggle flip-flops** divide by 32 and bring the simulated maximum to **31.27 MHz**. The first four stages use their complemented outputs for both feedback and the next clock.

### 4 · Drive the external load

The last divider Q drives four inverters sized **1×, 4×, 16× and 64×**. The first presents a small gate load to the divider. The last uses 16 parallel devices per polarity, giving 26.88 µm of NMOS width and 67.20 µm of PMOS width. Four inversions preserve polarity at the 1.8 V output.

![Progressive sizing of the four output inverters](docs/figures/output-taper.png)

At TT, selecting idle while the rings remained enabled reduced total simulated power from **5.0912 to 2.9299 mW**. Charging the 25 pF load at 23.19 MHz accounts for an estimated 1.88 mW of the 2.16 mW difference. [Follow the MUX logic, divider connections and output power calculation →](docs/readout.md)

## Programming example

To observe RO B under its heaviest programmed load, set `en_out2 en_out1 = 10` and pulse `strobe2`. Set `en_osc = 1` and `a1 a0 = 11`, then pulse `strobe1`. Once the circuit settles, the TT run gives **187.3330 MHz at RO B** and **5.8551 MHz at OUT**. The two 2-bit words have independent meanings.

| Output select | RO B load | Source | SS (MHz) | TT (MHz) | FF (MHz) | TT OUT (MHz) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `00` | Any valid | Ground | — | — | — | Idle |
| `01` | Any valid | RO A | 516.03 | 742.04 | 1,000.40 | 23.1925 |
| `10` | `01` | RO B | 211.11 | 299.22 | 399.80 | 9.3487 |
| `10` | `10` | RO B | 168.01 | 234.57 | 309.71 | 7.3345 |
| `10` | `11` | RO B | 134.50 | 187.33 | 246.94 | 5.8551 |
| `11` | Any valid | RO C | 16.44 | 22.50 | 28.15 | 0.7033 |

SS, TT and FF denote slow, typical and fast transistor corners. The three center columns give internal frequencies. The last column comes from the simulated pad waveform. [All 15 frequency comparisons](results/frequencies.csv) · [Six transition comparisons](results/transitions.csv)

## Physical implementation

![Annotated floorplan with input paths, row logic, rings, capacitor array and output driver](docs/figures/floorplan.png)

The active design spans **780 × 334.75 µm** excluding pads. The team report records a top-level DRC pass and LVS match. The [layout walkthrough](docs/layout.md) connects the floorplan to 841 extracted MOS instances and 269 intentional capacitor cells.

## Check the results

Run the standard-library Python script from the repository root with Python 3.9 or later.

```bash
python3 scripts/check_results.py
```

It checks the summary tables against [279 archived scalar measurements](results/measurements.csv). The [verification guide](docs/verification.md) covers the test stimuli, measurement windows, startup behavior, power and voltage probes. The [team report](docs/project-report.pdf) contains the original figures and design discussion.

This public portfolio includes the team report, circuit figures and simulation data. It omits the native Cadence database, test decks and process models.
