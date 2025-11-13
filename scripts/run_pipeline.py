import os
import json
import numpy as np
from scripts.utils_audio import load_audio, save_audio, extract_segment
from scripts.asr import transcribe_audio_array
from scripts.vad import detect_speech_segments
from scripts.diarize import diarize
from scripts.separation import separate_target_speaker

# Helper: compute downsampled waveform envelope for plotting in browser
def compute_waveform_envelope(audio, sr, points=1000):
    if len(audio) == 0:
        return [0]*points
    # take absolute (envelope) and downsample by grouping
    abs_audio = np.abs(audio)
    # pad to exact multiple of points
    n = len(abs_audio)
    if n < points:
        # pad with zeros
        padded = np.pad(abs_audio, (0, points - n))
        abs_audio = padded
        n = len(abs_audio)
    block_size = int(np.ceil(n / points))
    trimmed_len = block_size * points
    abs_audio = np.pad(abs_audio, (0, max(0, trimmed_len - n)))
    abs_audio = abs_audio[:trimmed_len]
    arr = abs_audio.reshape(points, block_size)
    # use mean of each block
    vals = arr.mean(axis=1)
    # normalize 0..1
    if vals.max() > 0:
        vals = vals / float(vals.max())
    return [float(v) for v in vals]

def unified_pipeline(mix_path, target_path, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    # 1) Load mixture (mono, sr=16000)
    audio, sr = load_audio(mix_path, sr=16000)

    # 2) durations
    duration_seconds = float(len(audio) / sr)

    # 3) VAD (fast demo)
    vad_segments = detect_speech_segments(mix_path)
    # ensure vad_segments are list of dicts with start,end
    vad_out = []
    for seg in vad_segments:
        if isinstance(seg, tuple) or isinstance(seg, list):
            vad_out.append({"start": float(seg[0]), "end": float(seg[1])})
        elif isinstance(seg, dict):
            vad_out.append({"start": float(seg.get("start",0)), "end": float(seg.get("end", duration_seconds))})
    if len(vad_out) == 0:
        vad_out = [{"start": 0.0, "end": duration_seconds}]

    # 4) Diarization (fast demo)
    diar = diarize(mix_path)
    # ensure diar is list of dicts with start,end,speaker
    diar_out = []
    for d in diar:
        diar_out.append({
            "start": float(d.get("start", 0.0)),
            "end": float(d.get("end", 0.0)),
            "speaker": str(d.get("speaker", "spk_0"))
        })

    # 5) Separation (fast demo copy)
    out_sep = os.path.join(output_folder, "target_speaker.wav")
    separate_target_speaker(mix_path, target_path, out_sep)

    # 6) ASR (mock or disabled)
    transcription = transcribe_audio_array(audio, sr)

    # 7) Waveform downsampled envelope
    waveform = compute_waveform_envelope(audio, sr, points=900)

    # 8) simple metadata / stats
    stats = {
        "mixture_duration": duration_seconds,
        "target_duration_estimate": None,  # demo mode
        "num_diar_segments": len(diar_out),
        "num_vad_segments": len(vad_out)
    }

    result = {
        "diarization": diar_out,
        "separated_audio": out_sep.replace("\\","/"),
        "transcription": transcription,
        "vad_segments": vad_out,
        "waveform": waveform,           # list of 0..1 floats
        "stats": stats
    }

    # also save diarization json (for outputs folder)
    try:
        with open(os.path.join(output_folder, "diarization.json"), "w") as f:
            json.dump(diar_out, f, indent=2)
    except Exception:
        pass

    return result

if __name__ == "__main__":
    # quick local demo (requires data files)
    res = unified_pipeline("data/mixture_upload.wav", "data/target_upload.wav", "outputs")
    print("Result keys:", res.keys())
