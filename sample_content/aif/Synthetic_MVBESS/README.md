# Synthetic medium-voltage battery energy storage system

SYN-MV-20 is a fictional 20 MWh BESS. Four battery enclosures share a power converter and a step-up transformer. The cable entry plate on the MV switchgear carries the single bidirectional 13.8 kV connection point.

[Standalone battery enclosure](asset/layers/BatteryEnclosure.usda) · [Transparent enclosure preview](preview.png)

The enclosure USD contains one white battery cabinet with paired locking end doors and a louver band along each side. The system references four copies. All electrical ratings below apply to the integrated system.

## Electrical data

| Quantity | Synthetic value and basis |
| --- | --- |
| Operating point | 5.04 MW exported and 100 kvar absorbed at the MV terminal. Positive P and Q indicate injection into the grid. |
| Frequency | 59.8 Hz at the operating point, on a nominal 60 Hz site. |
| Converter rating | 5.10 MVA, 4,000 A at 736.1 V line-to-line on the converter side of the transformer. |
| Short-time capability | 1.50 times the converter's rated line current, or 6,000 A, for 10 s. |
| MV interface | 13.8 kV three-phase, 215 A maximum draw, 250 A upstream breaker. |
| Storage envelope | 20 MWh rated, 10–90% state of charge, 5.04 MW continuous charge and discharge limits. |
| Efficiency | 96% charging and 96% discharging at the rated point. |

The MV operating point uses about 5.041 MVA. The allowable state-of-charge window spans 16 MWh of stored energy. These values describe a static example for ETAP and StratumSim studies. The sample’s ratings, reference conditions and enclosure geometry are synthetic.

## Reproduce

From the repository root with OpenUSD, Pillow and the Core and AIF validation packages installed:

```sh
python sample_content/aif/Synthetic_MVBESS/generate.py --render
usdchecker sample_content/aif/Synthetic_MVBESS/asset/Synthetic_MVBESS.usda
python sample_content/aif/Synthetic_MVBESS/validate.py
```

The generator reads the [14-field class CSV](../../../standards/equipment-classes/aif-v0.3/mv-bess.csv) and the [sample values](source.json). The [USD asset](asset/Synthetic_MVBESS.usda) composes geometry, equipment properties and connection points. Dimensions come from the mesh bounds. The mass sums modeled volumes using the synthetic material and assembly densities.

Validation reports record executed requirements for [AIF-Entity](validation.json) and [MV-BESS](validation-mv-bess.json), both at 0.3.0.

The asset is CC-BY 4.0, attributed to NVIDIA. The generator is Apache-2.0.
