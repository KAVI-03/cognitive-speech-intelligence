"""Module 1: Speech Analysis - transcription + speed, pauses, pitch."""
import numpy as np
import librosa
import whisper

FILLERS = {"um", "uh", "er", "ah", "hmm", "like", "basically", "actually"}
PAUSE_THRESHOLD = 0.4  # seconds of silence between words counted as a pause


class SpeechAnalyzer:
    def __init__(self, model_size="base"):
        self.model = whisper.load_model(model_size)

    def analyze(self, audio_path):
        # 1. Speech-to-text with word timestamps
        result = self.model.transcribe(audio_path, word_timestamps=True)
        text = result["text"].strip()
        words = [w for seg in result["segments"] for w in seg.get("words", [])]

        # 2. Load audio for acoustic analysis
        y, sr = librosa.load(audio_path, sr=16000)
        duration = len(y) / sr

        # 3. Speaking speed (words per minute over the spoken span)
        if words:
            span = max(words[-1]["end"] - words[0]["start"], 1e-6)
            wpm = len(words) / span * 60
        else:
            wpm = 0.0

        # 4. Pauses between words
        pauses = []
        for prev, cur in zip(words, words[1:]):
            gap = cur["start"] - prev["end"]
            if gap >= PAUSE_THRESHOLD:
                pauses.append(gap)
        pause_count = len(pauses)
        avg_pause = float(np.mean(pauses)) if pauses else 0.0
        longest_pause = float(max(pauses)) if pauses else 0.0

        # 5. Pitch (fundamental frequency) with pYIN
        f0, _, _ = librosa.pyin(
            y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C6"), sr=sr
        )
        f0 = f0[~np.isnan(f0)]
        if len(f0):
            pitch_mean, pitch_std = float(np.mean(f0)), float(np.std(f0))
        else:
            pitch_mean = pitch_std = 0.0

        # 6. Filler words
        tokens = [w["word"].strip().lower().strip(".,!?") for w in words]
        filler_count = sum(t in FILLERS for t in tokens)

        return {
            "transcript": text,
            "duration_sec": round(duration, 2),
            "word_count": len(words),
            "speaking_speed_wpm": round(wpm, 1),
            "pause_count": pause_count,
            "avg_pause_sec": round(avg_pause, 2),
            "longest_pause_sec": round(longest_pause, 2),
            "pitch_mean_hz": round(pitch_mean, 1),
            "pitch_variation_hz": round(pitch_std, 1),
            "filler_count": filler_count,
        }
