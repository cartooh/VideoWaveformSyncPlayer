print("Starting Video and Audio Waveform Player...")
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QSlider, QLabel, QFileDialog
from PyQt5.QtCore import QUrl, QTimer, Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import numpy as np
from moviepy import VideoFileClip
import scipy.io.wavfile as wav
import tempfile
import os
import cv2
print("Imports completed.")

class VideoWaveformPlayer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video and Audio Waveform Player")
        self.setGeometry(100, 100, 1200, 800)

        # Waveform canvas
        self.figure = plt.Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Audio Waveform")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Amplitude")

        # Controls
        self.playButton = QPushButton("Play")
        self.playButton.clicked.connect(self.play_pause)
        self.seekSlider = QSlider(Qt.Horizontal)
        self.seekSlider.sliderMoved.connect(self.set_position)
        self.timeLabel = QLabel("00:00:00.000")

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        layout.addWidget(self.playButton)
        layout.addWidget(self.seekSlider)
        layout.addWidget(self.timeLabel)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Timer for updating position
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_position)
        self.timer.start(10)  # Update every 10ms for millisecond precision

        # Audio data
        self.audio_data = None
        self.sample_rate = None
        self.duration = 0

        # Video data
        self.video_path = None
        self.cap = None

        # Load video
        if len(sys.argv) > 1:
            self.load_video_from_path(sys.argv[1])
        else:
            self.load_video()

    def load_video(self):
        fileName, _ = QFileDialog.getOpenFileName(self, "Open Video File", "", "Video Files (*.mp4 *.avi *.mov)")
        if fileName:
            self.load_video_from_path(fileName)

    def load_video_from_path(self, fileName):
        self.video_path = fileName
        self.cap = cv2.VideoCapture(fileName)
        self.extract_audio(fileName)
        self.duration = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT) / self.cap.get(cv2.CAP_PROP_FPS) * 1000)
        self.seekSlider.setRange(0, self.duration)
        self.update_waveform()

    def play_pause(self):
        if self.cap is not None:
            while self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret:
                    break
                cv2.imshow("Video", frame)
                if cv2.waitKey(25) & 0xFF == ord('q'):
                    break
            self.cap.release()
            cv2.destroyAllWindows()

    def extract_audio(self, video_path):
        clip = VideoFileClip(video_path)
        audio = clip.audio
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        audio.write_audiofile(temp_audio.name, logger=None)
        temp_audio.close()
        self.sample_rate, self.audio_data = wav.read(temp_audio.name)
        os.unlink(temp_audio.name)
        clip.close()

    def update_waveform(self):
        if self.audio_data is not None:
            time = np.linspace(0, len(self.audio_data) / self.sample_rate, num=len(self.audio_data))
            self.ax.clear()
            self.ax.plot(time, self.audio_data)
            self.ax.set_title("Audio Waveform")
            self.ax.set_xlabel("Time (s)")
            self.ax.set_ylabel("Amplitude")
            self.canvas.draw()

    def set_position(self, position):
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_POS_MSEC, position)
        self.update_time_label(position)

    def update_position(self):
        if self.cap is not None:
            position = int(self.cap.get(cv2.CAP_PROP_POS_MSEC))
            self.seekSlider.setValue(position)
            self.update_time_label(position)

    def update_time_label(self, ms):
        hours = ms // 3600000
        minutes = (ms % 3600000) // 60000
        seconds = (ms % 60000) // 1000
        milliseconds = ms % 1000
        self.timeLabel.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = VideoWaveformPlayer()
    player.show()
    sys.exit(app.exec_())