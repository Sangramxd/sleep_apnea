# Sleep log and apnea research

## Apple Watch only · manual entry

Run `python3 sleep_log.py 2026-01-01` with your wake date. Copy available values from Apple Health. For 7 hours 30 minutes, enter 7.5. Press Enter to skip missing readings. The external oximeter field stays blank for future use. No oxygen value is estimated.

The log saves one row per wake date to `~/.sleep-apnea/nights.csv` outside the repository. Keep this file private. The log works offline without Kaggle, an oximeter, or an Apple Health export. It does not calculate an apnea score.

## Separate oxygen research baseline

A research baseline compares minute-by-minute oxygen variability with expert apnea labels. It cannot diagnose sleep apnea, estimate individual risk, or derive oxygen levels from audio.

### Reproduce

Use Python 3.11+ with no extra packages. Run from the repository root.

```sh
python3 -m unittest
python3 apnea.py
```

The first run downloads the [Kaggle Apnea-ECG archive](https://www.kaggle.com/datasets/bettycxh06/apnea-ecg-database) (~315 MiB) and checks its SHA-256. If automatic download fails, save the original Kaggle ZIP as apnea.zip. See [PhysioNet Apnea-ECG v1.0.0](https://physionet.org/content/apnea-ecg/1.0.0/) for recording details, attribution and data terms. Cite Penzel et al., The Apnea-ECG Database, Computers in Cardiology (2000).

### How it works

Eight recordings have SpO₂. The script samples the fourth channel once per second, retaining values from 50 to 100%. It skips incomplete minutes and minutes with fewer than 54 valid readings. A difference of at least three percentage points between the sixth highest and sixth lowest readings flags a minute. This heuristic ignores direction and timing. It can flag recovery or sensor noise.

Local minutes.csv gives the recording, minute index, reference label (1 = apnea), median and minimum SpO₂, and flag. Blank estimates indicate skipped minutes. Keep recordings and derived rows out of Git.

### Results and limits

[Results by recording](results.txt) show true negatives, false positives, false negatives, true positives and skipped minutes. Across 3,814 scored minutes, 331 false alarms and 15 misses occurred. Another 141 minutes were excluded. Record b01 had only 7 of 19 positive minutes detected. The pooled figures are dominated by repeated minutes from a few recordings. There was no independent clinical validation. Evaluate on separate participants before drawing broader conclusions.
