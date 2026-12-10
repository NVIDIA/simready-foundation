# Medium-voltage battery energy storage system

Use `MVBESS` for an integrated battery, inverter and step-up transformer with
a bidirectional AC grid connection. Author the 14 required fields on the
Properties sublayer’s default prim.

[Attribute sheet](mv-bess.csv) · [Synthetic USD example](../../../sample_content/aif/Synthetic_MVBESS/README.md)

## Storage and power

State of charge is a fraction of rated stored energy. Specify its lower and
upper limits in that order. Charge and discharge power limits are positive
magnitudes at the AC terminal. Charging efficiency converts AC input to stored
energy. Discharging efficiency converts withdrawn energy to AC output.

## Electrical reference point

Identify the sign convention for active and reactive power, the side of the
transformer used for line current, and the basis of apparent power. Specify
the current base for the short-time overload ratio and pair it with its
permitted duration. The terminal operating frequency is a separate value
from the site's nominal frequency on the electrical connection point.
