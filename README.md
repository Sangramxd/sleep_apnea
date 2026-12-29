# Sleep-disordered breathing research

A personalized, longitudinal sleep-disordered breathing research platform for exploring how one person’s sleep and breathing change over time. Start with nightly Apple Health readings from an Apple Watch Ultra 2. No external oximeter, cloud account or dataset download is needed for the personal log.

**Research question** — Do changes in breathing disturbances persist across nights, and do they coincide with shifts in sleep duration, heart rate or respiratory rate?

## Start a personal study

Use Python 3.11 or newer from the repository root. No extra packages are required.

```sh
# Replace the example with the date you woke up
python3 sleep_log.py 2026-01-31
python3 trends.py --end 2026-01-31
```

Copy readings manually from Apple Health. Enter 7.5 for 7 hours 30 minutes. Press Enter for unavailable measurements. Repeat once per wake date. Run `python3 trends.py` for the 30 calendar days ending today.

## Read the report

Each row shows 30 nights from oldest to newest, valid-night count, median and change in the original units. Each chart scales independently. Compare heights within a row only. A dot marks a missing value. A recorded zero counts as data.

**Change** compares the median of the latest seven nights with the preceding 23. It appears only with at least four and twelve readings respectively. These coverage rules are exploratory display choices. They have no clinical significance.

Apple’s [Breathing Disturbances](https://support.apple.com/en-us/120031) and multi-night notifications are distinct from a clinical apnea–hypopnea index. An absent notification cannot establish an apnea-free night. This report does not identify events, diagnose apnea or estimate risk.

## Privacy and study boundaries

The personal log stays in `~/.sleep-apnea/nights.csv` outside this repository. Keep it and any screenshots private. The external oxygen field remains blank. The watch workflow never substitutes oxygen from another person or a public dataset.

## Research roadmap

1. Automate Apple Health import and verify nightly summaries against manual entries.
2. Test whether synchronized overnight audio improves on watch measurements alone. Obtain consent from everyone recorded.
3. Evaluate optional oxygen traces when available. Compare models against same-night clinical studies, keeping each participant in only one data split. Report missed cases, false alarms and missing coverage.

These are planned studies. The current tools provide descriptive trends and a separate oxygen experiment.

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
