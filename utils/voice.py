import io
import wave
from dataclasses import dataclass
from typing import Optional

import numpy as np
from openai import OpenAI
from streamlit_webrtc import AudioProcessorBase


@dataclass
class VoiceTranscriptResult:
    text: str


class AudioBufferProcessor(AudioProcessorBase):
    """
    Buffers incoming audio frames so the UI can transcribe on demand.
    """

    def __init__(self):
        self.frames = []

    def recv(self, frame):
        self.frames.append(frame)
        return frame

    def to_wav_bytes(self, max_seconds: int = 15) -> bytes:
        """
        Convert buffered audio frames to 16-bit PCM WAV bytes.
        We cap duration to keep API payloads small.
        """
        if not self.frames:
            return b""

        frames = self.frames
        # Use first frame parameters
        sample_rate = int(frames[0].sample_rate)
        # AudioFrame.to_ndarray() returns shape (channels, samples)
        audio_arrays = []
        total_samples = 0
        max_samples = sample_rate * max_seconds

        for fr in frames:
            arr = fr.to_ndarray()
            audio_arrays.append(arr)
            total_samples += arr.shape[-1]
            if total_samples >= max_samples:
                break

        audio = np.concatenate(audio_arrays, axis=-1)
        # Mix down to mono if needed
        if audio.ndim == 2 and audio.shape[0] > 1:
            audio = np.mean(audio, axis=0, keepdims=True)
        audio_mono = audio[0]

        # Normalize float to int16
        if audio_mono.dtype.kind in {"f", "c"}:
            peak = float(np.max(np.abs(audio_mono))) if np.size(audio_mono) else 0.0
            if peak > 0:
                audio_mono = audio_mono / peak
            audio_int16 = (audio_mono * 32767.0).astype(np.int16)
        else:
            audio_int16 = audio_mono.astype(np.int16)

        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # int16
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())
        return buf.getvalue()

    def reset(self) -> None:
        self.frames = []


def transcribe_wav_bytes(wav_bytes: bytes, openai_api_key: str, model: str = "whisper-1") -> VoiceTranscriptResult:
    if not wav_bytes:
        return VoiceTranscriptResult(text="")
    client = OpenAI(api_key=openai_api_key)
    file_obj = io.BytesIO(wav_bytes)
    file_obj.name = "audio.wav"
    resp = client.audio.transcriptions.create(
        model=model,
        file=(file_obj.name, file_obj, "audio/wav"),
    )
    return VoiceTranscriptResult(text=resp.text or "")

