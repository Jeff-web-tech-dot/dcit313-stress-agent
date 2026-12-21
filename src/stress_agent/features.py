"""Turn wrist signals into windows and features (issue #15)."""
import numpy as np  # arrays and maths
from scipy.signal import butter, find_peaks, sosfiltfilt  # filtering and peak detection

from .data_loading import LABEL_HZ, WRIST_HZ, to_binary_label  # shared constants and label mapping

WINDOW_LENGTHS = (30, 60, 120)  # candidate window lengths in seconds
OVERLAP = 0.5  # each window shares half of itself with the next one
MIN_LABEL_SHARE = 0.9  # one label must cover at least 90% of a window
ACC_COUNTS_PER_G = 64.0  # Empatica E4 stores acceleration in units of 1/64 g

# Invalid-window rule. Fixed BEFORE any test result is seen; do not tune on results.
MAX_ACC_STD_G = 0.20  # more spread than this in movement magnitude means too much movement
MIN_BEATS_PER_MIN = 40  # fewer usable beat intervals per minute than this means poor pulse signal
MIN_IBI_S, MAX_IBI_S = 0.33, 1.5  # plausible gap between beats (about 180 down to 40 bpm)


def window_label(labels):
    """Return the WESAD label (1-4) covering at least 90% of the samples, else None."""
    values, counts = np.unique(labels, return_counts=True)  # each label present and how often
    best = int(np.argmax(counts))  # position of the most common label
    if counts[best] / len(labels) < MIN_LABEL_SHARE:  # no label is dominant enough
        return None  # discard: mixed window
    label = int(values[best])  # the dominant WESAD label
    return label if to_binary_label(label) is not None else None  # discard 0, 5, 6, 7


def beat_intervals(bvp):
    """Return the gaps between pulse peaks (seconds) and a mask of the plausible ones."""
    hz = WRIST_HZ["BVP"]  # 64 samples per second
    sos = butter(3, [0.5, 4.0], btype="bandpass", fs=hz, output="sos")  # keep 30-240 bpm
    clean = sosfiltfilt(sos, bvp)  # filter this window only, without shifting the peaks
    peaks, _ = find_peaks(clean, distance=int(MIN_IBI_S * hz), prominence=0.3 * np.std(clean))  # find beats
    ibi = np.diff(peaks) / hz  # time between neighbouring beats in seconds
    good = (ibi >= MIN_IBI_S) & (ibi <= MAX_IBI_S)  # True where the gap is plausible
    return ibi, good  # give back both


def slope(x, hz):
    """Straight-line trend of a signal, in units per second."""
    t = np.arange(len(x)) / hz  # time of each sample in seconds
    return float(np.polyfit(t, x, 1)[0])  # first coefficient of the fitted line is the slope


def window_features(bvp, eda, temp, acc):
    """Return (features, None) for a usable window or (None, reason) for an invalid one."""
    if not all(np.isfinite(s).all() for s in (bvp, eda, temp, acc)):  # any NaN or infinity
        return None, "missing values"  # invalid
    if np.ptp(bvp) == 0 or np.ptp(eda) == 0:  # signal never changes
        return None, "flat line"  # invalid
    magnitude = np.linalg.norm(acc / ACC_COUNTS_PER_G, axis=1)  # combine x, y, z into one value in g
    if np.std(magnitude) > MAX_ACC_STD_G:  # wrist moved too much
        return None, "too much movement"  # invalid
    ibi, good = beat_intervals(bvp)  # detect the heart beats
    seconds = len(bvp) / WRIST_HZ["BVP"]  # length of this window
    if good.sum() < MIN_BEATS_PER_MIN * seconds / 60:  # not enough usable intervals
        return None, "too few pulse peaks"  # invalid
    nn = ibi[good]  # plausible intervals only
    both_good = good[1:] & good[:-1]  # True where two neighbouring intervals are both plausible
    successive = np.diff(ibi)[both_good]  # change from one interval to the next
    if len(successive) == 0:  # RMSSD cannot be computed
        return None, "too few pulse peaks"  # invalid
    eda_peaks, _ = find_peaks(eda, prominence=0.01, distance=WRIST_HZ["EDA"])  # conductance bumps
    return {  # the fixed feature set from section 3.3
        "bvp_mean_hr": float(60.0 / nn.mean()),  # average heart rate in beats per minute
        "bvp_sdnn": float(np.std(nn, ddof=1)),  # spread of beat intervals
        "bvp_rmssd": float(np.sqrt(np.mean(successive ** 2))),  # short-term beat variability
        "eda_mean": float(np.mean(eda)),  # average skin conductance
        "eda_std": float(np.std(eda)),  # spread of skin conductance
        "eda_slope": slope(eda, WRIST_HZ["EDA"]),  # rising or falling
        "eda_peaks": int(len(eda_peaks)),  # number of conductance peaks
        "temp_mean": float(np.mean(temp)),  # average skin temperature
        "temp_slope": slope(temp, WRIST_HZ["TEMP"]),  # warming or cooling
        "acc_mean": float(np.mean(magnitude)),  # average movement magnitude
        "acc_std": float(np.std(magnitude)),  # spread of movement magnitude
    }, None  # None means "no problem"


def make_windows(data, subject_id, length_s):
    """Cut one person's recording into windows. Return (valid_rows, invalid_rows)."""
    wrist = data["signal"]["wrist"]  # the Empatica E4 signals
    signals = {  # convert each signal to a float array
        "BVP": np.asarray(wrist["BVP"], dtype=float).ravel(),  # one column to flat list
        "EDA": np.asarray(wrist["EDA"], dtype=float).ravel(),  # one column to flat list
        "TEMP": np.asarray(wrist["TEMP"], dtype=float).ravel(),  # one column to flat list
        "ACC": np.asarray(wrist["ACC"], dtype=float),  # stays as three columns
    }
    labels = np.asarray(data["label"]).ravel()  # 700 Hz label stream
    total_s = min(  # shortest stream decides where the recording ends
        [len(labels) / LABEL_HZ] + [len(s) / WRIST_HZ[k] for k, s in signals.items()]
    )
    step_s = int(length_s * (1 - OVERLAP))  # how far the window moves each time
    valid, invalid = [], []  # results are collected here
    for start in range(0, int(total_s) - length_s + 1, step_s):  # only full windows
        label = window_label(labels[start * LABEL_HZ:(start + length_s) * LABEL_HZ])  # label by elapsed time
        if label is None:  # transient, ignored or mixed
            continue  # skip it; this is not a signal-quality failure
        cut = {k: s[start * WRIST_HZ[k]:(start + length_s) * WRIST_HZ[k]] for k, s in signals.items()}  # same time span
        features, reason = window_features(cut["BVP"], cut["EDA"], cut["TEMP"], cut["ACC"])  # compute or reject
        row = {"subject": subject_id, "start_s": start, "length_s": length_s,  # identifies the window
               "wesad_label": label, "label": to_binary_label(label)}  # original and binary labels
        if features is None:  # rejected
            invalid.append({**row, "reason": reason})  # remember why
        else:  # accepted
            valid.append({**row, **features})  # one row of the features table
    return valid, invalid  # both lists
