# Post-layout verification

[Overview](../README.md) · [Design notes](design.md) · [Measurement data](../results/measurements.csv)

The archived PrimeSim HSPICE runs used a Quantus-extracted SKY130 top level. Nominal supplies were 1.8 V for the core and stress rails and 3.3 V for the input buffers. The functional and power benches used a 25 pF load on OUT. The HSPICE listings report 25 °C.

| Test | Measurement | Observation |
| --- | --- | --- |
| TB1 | Enable and strobe timing | The control register sampled enable on the first strobe’s rising edges. This waveform test has no scalar measurements. |
| TB2 | RO A and divided output | At TT, the output reached 23.1925 MHz. At FF it reached 31.2658 MHz. |
| TB3 | RO B address sweep | Increasing the selected load lowered frequency at every corner. |
| TB4 | RO C fast and slow taps | The slow-to-fast ratios ranged from 27.22× to 29.81× across edges and corners. |
| TB5 | Shutdown, restart, and retained output selection | At TT the RO C frequency was 22.5044 MHz before shutdown and 22.5043 MHz after restart. |
| Power 1 and 2 | Mean supply power from 400 ns to 1 µs | The rings ran in both tests. Only the second test routed RO A to the divider. |
| Stress runs | Peak gate-to-source and drain-to-source voltages | The highest observed peaks occurred in RO A. |

## Timing and stimulus

TB1 through TB5 are transient HSPICE decks containing the extracted top level, sources and analysis commands. The schematic and layout views supplied the circuit for extraction. The timing below comes from the HSPICE sources. Input times denote the ramp at the external pad, with additional internal propagation delay.

### TB1 · Distinguishing enable from its strobe

The first strobe samples a low enable during 160–170 ns. The second samples high during 380–390 ns. The third samples low during 560–570 ns. The [input waveform](figures/tb1.png) shows the rings responding to these writes while the pad itself changes earlier.

### TB2 · Verifying division from two waveforms

TB2 holds enable high from the beginning. Its first rising strobe 1 ramp starts at 170 ns. The DFF has no reset pin, so an oscillating waveform before that write is consistent with a startup state that already enables the ring. To establish the cause in a particular run, inspect the stored enable alongside the external strobe. To force a known starting condition, write a low enable first as in TB1.

The scalar measurements start after 400 ns. At 0.9 V, rising crossings 1 and 11 on RO A span ten periods. Crossings 1 and 6 at OUT span five. The TT division ratio follows directly from (215.5872 ns / 5) / (13.4764 ns / 10) ≈ **31.995**. This comparison tests the actual output waveform independently of the expected divisor.

### TB3 · Programming the load

Strobe 2 selects B once. Rising strobe 1 ramps begin at 180, 900 and 1,620 ns, capturing load codes 01, 10 and 11. The deck measures successive 0.9 V rising crossings at each node after 350, 1,070 and 1,790 ns respectively. These offsets leave settling time after each change. The output tracks the ordering of the three internal frequencies at SS, TT and FF.

### TB4 · Comparing both edge directions

The two internal taps use 10–90% thresholds at a nominal 1.8 V. The extracted TT results give rise and fall ratios of 28.75 and 28.63. The divided pad is much slower than the internal ring. At SS the output period approaches 1.95 µs, which explains the 5 µs acquisition window.

### TB5 · Separating shutdown from retained selection

![RO C during disable, an external select change without a write, and restart](figures/tb5.png)

| Time in the TT deck | Action | Evidence |
| --- | --- | --- |
| 20–30 ns | Strobe 2 captures 11. | The output path selects C. |
| 180–190 ns | Strobe 1 captures enable high. | The pre-shutdown RO C frequency is 22.5044 MHz. |
| 760–770 ns | Strobe 1 captures enable low. | RO_C1 stays near 1.8 V. Its peak-to-peak swing is 95.6 nV from 900 to 1,040 ns. |
| 950–960 ns | External EN_OUT2 falls without a new strobe 2. | The new pad word would select A if captured. |
| 1,120–1,130 ns | Strobe 1 restarts the rings. | RO C returns to 22.5043 MHz. |
| 1,500 ns | Compare pad and stored values. | EN_OUT2 is 0 V and both internal selection bits remain at 1.8 V. |

The last comparison verifies that the selection survived a change to its external input. The supplies stayed on throughout this test. The result addresses oscillator disable and restart only.

## Reading the data

- [Frequencies](../results/frequencies.csv) lists one row per corner and setting. Each output frequency comes from the simulated OUT waveform. The SS result for RO A comes from the additional SS run in the archive. The written report evaluates RO A at TT and FF.
- [Transition times](../results/transitions.csv) lists both taps in picoseconds. TB4 uses 0.18 V and 1.62 V crossings. Its 5 µs run captures multiple cycles of the divided output.
- [All measurements](../results/measurements.csv) retains the original deck and measurement names. The values include HSPICE scale factors, so `1.0004k` in a frequency already expressed in MHz becomes 1000.4 MHz. The unit `1` means dimensionless. Source power is negative when a supply delivers energy. Total power is reported as positive consumption.
- The simulator rounds each printed result independently. Recomputing ratios from printed values can change the last digits. The TT plotting deck repeats the TB3 measurements.

The offline checker also tests frequency ordering, the TT load targets, the 50 MHz pad ceiling and retained selection. To catch accidental changes to the archived data it flags division errors above 0.05, shutdown ripple of 1 µV or more and restart frequency differences above 0.01%. These numerical consistency thresholds are specific to the archive.

## Power at the typical corner

| Mode | Core | Oscillator supply | Total, including I/O |
| --- | ---: | ---: | ---: |
| Rings active, output idle | 0.2427 mW | 2.6872 mW | 2.9299 mW |
| Rings active, RO A selected | 2.4031 mW | 2.6881 mW | 5.0912 mW |

The stress supply changed by less than 1 µW between the two runs. The difference in total power therefore tracks activity in the readout path.

## Interpreting the stress probes

| TT condition | Peak VGS (V) | Peak VDS (V) |
| --- | ---: | ---: |
| RO A | 1.9447 | 1.8693 |
| RO B · 01 | 1.8457 | 1.8253 |
| RO B · 10 | 1.8323 | 1.8206 |
| RO B · 11 | 1.8256 | 1.8175 |
| RO C · fast input | 1.8215 | 1.8015 |
| RO C · slow input | 1.8015 | 1.8020 |

| Reference NMOS | RO C with fast input | RO C with slow input |
| --- | --- | --- |
| ![RO A gate and drain](figures/stress-a.png) | ![RO C first inverter](figures/stress-c-fast.png) | ![RO C next inverter](figures/stress-c-slow.png) |

For the first RO C NMOS, the gate is RO_C1 and the drain is RO_C2. For the next NMOS, the gate is RO_C2 and the drain is I12/I3/net2. Both sources return to VSS. The deck takes separate gate and drain maxima over 400–1,000 ns.

The two maxima can occur at different times. They describe the simulated voltage envelope and cannot establish an aging rate. The dedicated RO C stress deck omits the 25 pF OUT load. The loaded RO C frequency and edge measurements come from TB4.

The archived listings report nodes without a DC path and nodes with one connection. Some runs used successful GSHUNT ramping after an initial operating-point attempt failed. SS runs also reported a model parameter warning. All 19 jobs concluded. The archived numbers describe these specific runs and model versions.
