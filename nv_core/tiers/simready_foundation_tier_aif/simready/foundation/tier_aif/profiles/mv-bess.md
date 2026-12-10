# Medium-voltage battery energy storage system

Use `MV-BESS@0.3.0` for an integrated AC-connected BESS. Set `aif:core:assetClass` to `MVBESS` on the Properties layer's default prim.

The profile checks visual and package structure, AIF metadata, CP2 connection points, and the [BESS operating envelope and AC terminal](../capabilities/CAP207_MVBESS.md).

```sh
simready-validate --profile MV-BESS --version 0.3.0 \
  sample_content/aif/Synthetic_MVBESS/asset/Synthetic_MVBESS.usda
```
