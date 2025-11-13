import librosa
import soundfile as sf
import numpy as np

def load_audio(path, sr=16000):
    audio, _ = librosa.load(path, sr=sr)
    return audio, sr

def save_audio(path, audio, sr):
    sf.write(path, audio, sr)

def extract_segment(audio, sr, start, end):
    start_idx = int(start * sr)
    end_idx = int(end * sr)
    return audio[start_idx:end_idx]
