# scripts/diarize.py
import numpy as np
from sklearn.cluster import AgglomerativeClustering
import librosa
from scripts.embedder import mfcc_embedding
from scripts.utils_audio import load_audio, extract_segment

def sliding_windows(y, sr, win_s=1.5, hop_s=0.75):
    frames = []
    t = 0.0
    while t + win_s <= len(y)/sr:
        frames.append((t, t+win_s))
        t += hop_s
    return frames

def diarize(mixture_path, min_speakers=1, max_speakers=4):
    y, sr = load_audio(mixture_path, sr=16000)
    windows = sliding_windows(y, sr)

    embeddings = []
    for s,e in windows:
        seg = extract_segment(y, sr, s, e)
        if len(seg) < sr*0.3:
            embeddings.append(np.zeros(20))
            continue
        emb = mfcc_embedding(seg, sr)
        embeddings.append(emb)

    X = np.vstack(embeddings)

    best_labels = None
    for k in range(min_speakers, max_speakers+1):
        clustering = AgglomerativeClustering(n_clusters=k).fit(X)
        best_labels = clustering.labels_

    diarized = []
    cur_label = best_labels[0]
    cur_start = windows[0][0]

    for i in range(1, len(windows)):
        if best_labels[i] != cur_label:
            diarized.append({
                "start": float(cur_start),
                "end": float(windows[i-1][1]),
                "speaker": f"spk_{int(cur_label)}"
            })
            cur_label = best_labels[i]
            cur_start = windows[i][0]

    diarized.append({
        "start": float(cur_start),
        "end": float(windows[-1][1]),
        "speaker": f"spk_{int(cur_label)}"
    })

    return diarized
