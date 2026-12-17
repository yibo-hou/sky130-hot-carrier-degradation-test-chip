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

## Reading the data

- [Frequencies](../results/frequencies.csv) lists one row per corner and setting. Each output frequency comes from the simulated OUT waveform. The SS result for RO A comes from the additional SS run in the archive. The written report evaluates RO A at TT and FF.
- [Transition times](../results/transitions.csv) lists both taps in picoseconds. TB4 uses 0.18 V and 1.62 V crossings. Its 5 µs run captures multiple cycles of the divided output.
- [All measurements](../results/measurements.csv) retains the original deck and measurement names. The values include HSPICE scale factors, so `1.0004k` in a frequency already expressed in MHz becomes 1000.4 MHz. The unit `1` means dimensionless. Source power is negative when a supply delivers energy. Total power is reported as positive consumption.
- The simulator rounds each printed result independently. Recomputing ratios from printed values can change the last digits. The TT plotting deck repeats the TB3 measurements.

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

The two maxima can occur at different times. They describe the simulated voltage envelope and cannot establish an aging rate. The dedicated RO C stress deck omits the 25 pF OUT load. The loaded RO C frequency and edge measurements come from TB4.

The archived listings report nodes without a DC path and nodes with one connection. Some runs used successful GSHUNT ramping after an initial operating-point attempt failed. SS runs also reported a model parameter warning. All 19 jobs concluded. The archived numbers describe these specific runs and model versions.
