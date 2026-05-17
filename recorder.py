import threading
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from enum import Enum


class State(Enum):
    IDLE = "idle"
    VAD_RECORDING = "vad_recording"
    MANUAL_RECORDING = "manual_recording"
    TRANSCRIBING = "transcribing"


class Recorder:
    def __init__(self, config, on_text, on_state_change, on_volume=None):
        self.config = config
        self.on_text = on_text
        self.on_state_change = on_state_change
        self.on_volume = on_volume

        self.state = State.IDLE
        self._audio_buffer = []
        self._silence_chunks = 0
        self._lock = threading.RLock()

        sr = config.get("sample_rate", 16000)
        chunk_ms = config.get("chunk_duration_ms", 100)
        self._chunk_size = int(sr * chunk_ms / 1000)
        self._vad_enabled = config.get("vad_enabled", False)
        self._vad_threshold = config.get("vad_energy_threshold", 0.04)
        self._silence_limit = config.get("vad_silence_chunks", 10)
        # 最少要有這麼多 chunk 才視為真正的語音（過濾短暫雜音）
        self._min_speech_chunks = config.get("vad_min_speech_chunks", 6)

        print("Loading Whisper model...")
        self._model = WhisperModel(
            config.get("model", "small"),
            device="cpu",
            compute_type="int8",
        )
        print("Model loaded.")

        self._stream = sd.InputStream(
            samplerate=sr,
            channels=1,
            blocksize=self._chunk_size,
            dtype="float32",
            callback=self._audio_callback,
        )

    def start(self):
        self._stream.start()

    def stop(self):
        self._stream.stop()
        self._stream.close()

    # --- 狀態轉換 ---

    def _set_state(self, new_state):
        self.state = new_state
        threading.Thread(
            target=self.on_state_change, args=(new_state,), daemon=True
        ).start()

    # --- 熱鍵 / Escape ---

    def start_manual(self):
        with self._lock:
            if self.state != State.IDLE:
                return
            self._audio_buffer.clear()
            self._silence_chunks = 0
            self._set_state(State.MANUAL_RECORDING)

    def stop_manual(self):
        audio = None
        with self._lock:
            if self.state == State.MANUAL_RECORDING:
                audio = self._take_buffer()
                if audio is not None:
                    self._set_state(State.TRANSCRIBING)
                else:
                    self._set_state(State.IDLE)

        if audio is not None:
            threading.Thread(
                target=self._run_whisper, args=(audio,), daemon=True
            ).start()

    def cancel(self):
        with self._lock:
            if self.state in (State.MANUAL_RECORDING, State.VAD_RECORDING):
                self._audio_buffer.clear()
                self._silence_chunks = 0
                self._set_state(State.IDLE)

    # --- 音訊回呼 ---

    def _audio_callback(self, indata, frames, time_info, status):
        chunk = indata[:, 0].copy()
        audio = None

        with self._lock:
            if self.state == State.MANUAL_RECORDING:
                self._audio_buffer.append(chunk)
                if self.on_volume:
                    self.on_volume(self._rms(chunk))

            elif self.state == State.IDLE:
                # VAD 關閉時完全不自動觸發
                if not self._vad_enabled:
                    return
                if self._rms(chunk) > self._vad_threshold:
                    self._audio_buffer.clear()
                    self._silence_chunks = 0
                    self._audio_buffer.append(chunk)
                    self._set_state(State.VAD_RECORDING)

            elif self.state == State.VAD_RECORDING:
                self._audio_buffer.append(chunk)
                rms = self._rms(chunk)
                if self.on_volume:
                    self.on_volume(rms)
                is_speech = rms > self._vad_threshold
                if not is_speech:
                    self._silence_chunks += 1
                    if self._silence_chunks >= self._silence_limit:
                        # 錄音太短 → 視為雜音，直接丟棄
                        if len(self._audio_buffer) < self._min_speech_chunks:
                            self._audio_buffer.clear()
                            self._silence_chunks = 0
                            self._set_state(State.IDLE)
                        else:
                            audio = self._take_buffer()
                            self._set_state(State.TRANSCRIBING)
                else:
                    self._silence_chunks = 0

        if audio is not None:
            threading.Thread(
                target=self._run_whisper, args=(audio,), daemon=True
            ).start()

    # --- 內部工具 ---

    def _take_buffer(self):
        if not self._audio_buffer:
            return None
        audio = np.concatenate(self._audio_buffer)
        self._audio_buffer.clear()
        self._silence_chunks = 0
        return audio

    @staticmethod
    def _rms(chunk):
        return float(np.sqrt(np.mean(chunk ** 2)))

    def _run_whisper(self, audio):
        lang   = self.config.get("language", "zh")
        prompt = self.config.get("initial_prompt", "")
        no_speech_threshold = self.config.get("no_speech_threshold", 0.6)

        segments, info = self._model.transcribe(
            audio, language=lang, beam_size=5,
            initial_prompt=prompt,
            no_speech_threshold=no_speech_threshold,
        )
        # 若整段都是靜音/雜訊，直接丟棄
        if info.no_speech_prob > no_speech_threshold:
            with self._lock:
                self._set_state(State.IDLE)
            return

        text = "".join(s.text for s in segments).strip()
        self.on_text(text)
        with self._lock:
            self._set_state(State.IDLE)
