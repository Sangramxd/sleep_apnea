"""Research baseline for the Kaggle Apnea-ECG mirror."""
import csv
import hashlib
import statistics
import struct
import urllib.request
import zipfile
from pathlib import Path

URL = "https://www.kaggle.com/api/v1/datasets/download/bettycxh06/apnea-ecg-database"
SHA = "37ff9a45d3f534aa906285f8b8ff01d2e8f15bd12ac89254d37acfecb4160b9d"
RECORDS = "a01 a02 a03 a04 b01 c01 c02 c03".split()


def classify(seconds):
    """Return median, minimum and flag, or abstain for poor coverage."""
    valid = [x for x in seconds if 50 <= x <= 100]
    if len(seconds) != 60 or len(valid) < 54:
        return None
    ordered = sorted(valid)
    spread = ordered[-6] - ordered[5]
    return statistics.median(valid), min(valid), int(spread >= 3)


def labels(raw):
    # This release uses a WFDB SKIP of 6000 samples between annotations.
    for token in raw.removesuffix(b'\x00\x00').split(bytes.fromhex('00ec00007017')):
        yield {b'\x00\x04': 0, b'\x00\x20': 1}[token]


def evaluate(z, record, writer):
    base = next(n[:-4] for n in z.namelist() if n.endswith('/' + record + '.apn'))
    data = z.read(base + 'r.dat')
    counts = [0] * 5
    for minute, truth in enumerate(labels(z.read(base + '.apn'))):
        # Fourth int16 channel, sampled once per second from 100 Hz frames.
        start = minute * 48000
        seconds = [struct.unpack_from('<h', data, i)[0]
                   for i in range(start + 6, min(start + 48000, len(data)), 800)]
        result = classify(seconds)
        counts[2 * truth + result[2] if result else 4] += 1
        writer.writerow([record, minute, truth, *(result or ['', '', ''])])
    return counts


def main():
    path = Path('apnea.zip')
    if not path.exists():
        urllib.request.urlretrieve(URL, path)
    with path.open('rb') as source:
        if hashlib.file_digest(source, 'sha256').hexdigest() != SHA:
            raise ValueError('Unexpected archive. Check the Kaggle version and download.')
    with zipfile.ZipFile(path) as z, open('minutes.csv', 'w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['record', 'minute_zero_based', 'label', 'median_spo2', 'min_spo2', 'flag'])
        print('record TN FP FN TP skipped')
        rows = []
        for record in RECORDS:
            rows.append(evaluate(z, record, writer))
            print(record, *rows[-1])
        tn, fp, fn, tp, skipped = map(sum, zip(*rows))
        print('total', tn, fp, fn, tp, skipped)
        print(f'Sensitivity {tp/(tp+fn):.1%} | Specificity {tn/(tn+fp):.1%}')


if __name__ == '__main__':
    main()
