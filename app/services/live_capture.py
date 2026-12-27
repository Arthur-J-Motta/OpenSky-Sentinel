import numpy as np
import cv2

from PySide6.QtCore import QObject, QThread, QTimer, Signal
from PySide6.QtMultimedia import QAudioSource, QMediaDevices


class CameraCaptureThread(QThread):
    frame_received = Signal(object)
    capture_error = Signal(str)

    def __init__(self, camera_index=0):
        super().__init__()
        self.camera_index = camera_index

    def run(self):
        camera = cv2.VideoCapture(self.camera_index)

        try:
            if not camera.isOpened():
                self.capture_error.emit(
                    "Unable to open the selected camera."
                )
                return

            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            while not self.isInterruptionRequested():
                success, frame = camera.read()

                if not success:
                    self.capture_error.emit(
                        "Failed to receive a camera frame."
                    )
                    break

                frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB,
                )

                self.frame_received.emit(frame)
                self.msleep(100)

        except Exception as error:
            self.capture_error.emit(
                f"Camera error: {error}"
            )

        finally:
            camera.release()


class LiveCaptureController(QObject):
    camera_frame_received = Signal(object)
    audio_metrics_received = Signal(float, float, int)
    status_changed = Signal(str)
    capture_error = Signal(str)

    def __init__(self, parent=None, camera_index=0):
        super().__init__(parent)

        self.camera_index = camera_index

        self.camera_thread = None
        self.audio_source = None
        self.audio_stream = None
        self.audio_timer = None
        self.audio_format = None

        self.active = False
        self.camera_active = False
        self.audio_active = False

    def start(self):
        if self.active:
            return

        self.active = True

        self._start_camera()
        self._start_audio()

        self.status_changed.emit("CAPTURE ACTIVE")

    def _start_camera(self):
        try:
            self.camera_thread = CameraCaptureThread(
                self.camera_index
            )

            self.camera_thread.frame_received.connect(
                self.camera_frame_received
            )

            self.camera_thread.capture_error.connect(
                self._handle_camera_error
            )

            self.camera_thread.finished.connect(
                self._handle_camera_finished
            )

            self.camera_thread.start()

        except Exception as error:
            self.camera_active = False
            self.capture_error.emit(
                f"Camera initialization failed: {error}"
            )

    def _handle_camera_error(self, message):
        self.camera_active = False
        self.capture_error.emit(message)

    def _handle_camera_finished(self):
        self.camera_active = False

    def _start_audio(self):
        try:
            device = QMediaDevices.defaultAudioInput()

            if device.isNull():
                raise RuntimeError(
                    "No default audio input device is available."
                )

            self.audio_format = device.preferredFormat()

            self.audio_source = QAudioSource(
                device,
                self.audio_format,
                self,
            )

            self.audio_stream = self.audio_source.start()

            if self.audio_stream is None:
                error = self.audio_source.error()
                raise RuntimeError(
                    f"Unable to start microphone capture: {error}"
                )

            self.audio_timer = QTimer(self)
            self.audio_timer.setInterval(100)
            self.audio_timer.timeout.connect(
                self._read_audio
            )
            self.audio_timer.start()

            self.audio_active = True

        except Exception as error:
            self.audio_active = False

            if self.audio_source is not None:
                self.audio_source.stop()
                self.audio_source.deleteLater()
                self.audio_source = None

            self.audio_stream = None
            self.audio_format = None

            self.capture_error.emit(
                f"Microphone initialization failed: {error}"
            )

    def _read_audio(self):
        if self.audio_stream is None:
            return

        try:
            if not self.audio_stream.bytesAvailable():
                return

            raw_data = bytes(
                self.audio_stream.readAll()
            )

            if not raw_data:
                return

            sample_format = (
                self.audio_format.sampleFormat()
            )

            if sample_format == self.audio_format.SampleFormat.Int16:
                samples = np.frombuffer(
                    raw_data,
                    dtype=np.int16,
                )
                normalized = (
                    samples.astype(np.float32) / 32768.0
                )

            elif sample_format == self.audio_format.SampleFormat.Int32:
                samples = np.frombuffer(
                    raw_data,
                    dtype=np.int32,
                )
                normalized = (
                    samples.astype(np.float32)
                    / 2147483648.0
                )

            elif sample_format == self.audio_format.SampleFormat.Float:
                normalized = np.frombuffer(
                    raw_data,
                    dtype=np.float32,
                )

            elif sample_format == self.audio_format.SampleFormat.UInt8:
                samples = np.frombuffer(
                    raw_data,
                    dtype=np.uint8,
                )
                normalized = (
                    samples.astype(np.float32) - 128.0
                ) / 128.0

            else:
                return

            if normalized.size == 0:
                return

            rms = float(
                np.sqrt(np.mean(normalized ** 2))
            )

            peak = float(
                np.max(np.abs(normalized))
            )

            self.audio_metrics_received.emit(
                rms,
                peak,
                len(raw_data),
            )

        except Exception as error:
            self.capture_error.emit(
                f"Microphone processing error: {error}"
            )

            if self.audio_timer is not None:
                self.audio_timer.stop()

            if self.audio_source is not None:
                self.audio_source.stop()

            self.audio_active = False
            self.audio_stream = None

    def stop(self):
        if not self.active:
            return

        self.active = False

        if self.audio_timer is not None:
            self.audio_timer.stop()
            self.audio_timer.deleteLater()
            self.audio_timer = None

        if self.audio_source is not None:
            self.audio_source.stop()
            self.audio_source.deleteLater()
            self.audio_source = None

        self.audio_stream = None
        self.audio_format = None
        self.audio_active = False

        if self.camera_thread is not None:
            if self.camera_thread.isRunning():
                self.camera_thread.requestInterruption()
                self.camera_thread.wait()

            self.camera_thread.deleteLater()
            self.camera_thread = None

        self.camera_active = False
        self.status_changed.emit("CAPTURE STOPPED")
