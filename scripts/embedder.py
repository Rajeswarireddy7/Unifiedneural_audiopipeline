# scripts/embedder.py
import numpy as np
import librosa
from scripts.utils_audio import extract_segment

def mfcc_embedding(audio, sr):
    mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=20)
    return np.mean(mfcc, axis=1)

def get_embedding_for_file(path):
    audio, sr = librosa.load(path, sr=16000, mono=True)
    return mfcc_embedding(audio, sr)

def get_embedding_for_segment(y, sr, start, end):
    seg = extract_segment(y, sr, start, end)
    return mfcc_embedding(seg, sr)

def cosine_sim(a, b):
    a = a / (np.linalg.norm(a) + 1e-8)
    b = b / (np.linalg.norm(b) + 1e-8)
    return float(np.dot(a, b))
