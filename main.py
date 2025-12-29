print("Starting Video and Audio Waveform Player...")
import sys
import pygame
pygame.mixer.init()
print("Imports completed.")
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QSlider, QLabel, QFileDialog, QSizePolicy
from PyQt5.QtCore import QUrl, QTimer
from PyQt5.Qt import Qt
from PyQt5.QtGui import QImage, QPixmap
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas, NavigationToolbar2QT as NavigationToolbar
import numpy as np
from moviepy import VideoFileClip
import scipy.io.wavfile as wav
import tempfile
import os
import cv2
import pygame
import time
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

        # Navigation toolbar for zooming and panning
        self.toolbar = NavigationToolbar(self.canvas, self)

        # Video display
        self.videoLabel = QLabel()
        self.videoLabel.setAlignment(Qt.AlignCenter)
        self.videoLabel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Controls
        self.playButton = QPushButton("Play")
        self.playButton.clicked.connect(self.play_pause)
        self.seekSlider = QSlider(Qt.Horizontal)
        self.seekSlider.sliderMoved.connect(self.set_position)
        self.timeLabel = QLabel("00:00:00.000")
        self.timeLabel.setFixedHeight(20)  # Fixed minimal height for time label
        self.fpsLabel = QLabel("FPS: 0.00")
        self.actualFpsLabel = QLabel("Actual FPS: 0.00")

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.videoLabel, 2)  # Give more space to video
        layout.addWidget(self.canvas, 1)     # Less space to waveform
        layout.addWidget(self.toolbar)       # Add navigation toolbar
        layout.addWidget(self.playButton)
        layout.addWidget(self.seekSlider)
        layout.addWidget(self.timeLabel)
        layout.addWidget(self.fpsLabel)
        layout.addWidget(self.actualFpsLabel)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Timer for updating position
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(10)  # Will be adjusted based on FPS

        # Audio data
        self.audio_data = None
        self.sample_rate = None
        self.duration = 0
        self.current_time = 0  # Current playback time in seconds

        # Video data
        self.video_path = None
        self.cap = None
        self.fps = 30
        self.frame_time = 33  # ms per frame
        self.is_playing = False
        self.audio_temp_file = None
        self.frame_count = 0
        self.start_time = 0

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
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_time = 1000 / self.fps if self.fps > 0 else 33
        self.duration = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT) / self.fps * 1000)
        self.seekSlider.setRange(0, self.duration)
        self.timer.setInterval(int(self.frame_time))
        pygame.mixer.music.load(self.audio_temp_file)
        self.fpsLabel.setText(f"FPS: {self.fps:.2f}")
        self.update_waveform(0)

    def play_pause(self):
        if self.cap is not None:
            self.is_playing = not self.is_playing
            if self.is_playing:
                self.timer.start()
                pygame.mixer.music.play(start=self.current_time)
                self.frame_count = 0
                self.start_time = time.time()
                self.playButton.setText("Pause")
            else:
                self.timer.stop()
                pygame.mixer.music.stop()
                self.playButton.setText("Play")

    def extract_audio(self, video_path):
        clip = VideoFileClip(video_path)
        audio = clip.audio
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        audio.write_audiofile(temp_audio.name, logger=None)
        temp_audio.close()
        self.sample_rate, self.audio_data = wav.read(temp_audio.name)
        self.audio_temp_file = temp_audio.name
        clip.close()

    def update_waveform(self, current_time=0):
        if self.audio_data is not None:
            if not hasattr(self, 'waveform_plotted'):
                time = np.linspace(0, len(self.audio_data) / self.sample_rate, num=len(self.audio_data))
                self.ax.clear()
                self.ax.plot(time, self.audio_data)
                self.ax.set_title("Audio Waveform")
                self.ax.set_xlabel("Time (s)")
                self.ax.set_ylabel("Amplitude")
                self.waveform_plotted = True
            if hasattr(self, 'vline'):
                self.vline.remove()
            self.vline = self.ax.axvline(current_time, color='red', linestyle='--', linewidth=1)
            self.canvas.draw()

    def set_position(self, position):
        if self.cap is not None:
            frame_num = int(position / self.frame_time)
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        self.current_time = position / 1000.0  # Convert to seconds
        self.update_time_label(position)
        self.update_waveform(self.current_time)
        if self.is_playing:
            pygame.mixer.music.stop()
            pygame.mixer.music.play(start=self.current_time)

    def update_frame(self):
        if self.is_playing and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                # Convert frame to QPixmap and display
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = frame.shape
                bytesPerLine = ch * w
                qImg = QImage(frame.data, w, h, bytesPerLine, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(qImg)
                self.videoLabel.setPixmap(pixmap.scaled(self.videoLabel.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
                # Update time
                self.current_time += self.frame_time / 1000.0
                position = int(self.current_time * 1000)
                self.seekSlider.setValue(position)
                self.update_time_label(position)
                self.update_waveform(self.current_time)
                # Calculate actual FPS
                self.frame_count += 1
                elapsed = time.time() - self.start_time
                if elapsed > 0.5:  # Update every 0.5 seconds
                    actual_fps = self.frame_count / elapsed
                    self.actualFpsLabel.setText(f"Actual FPS: {actual_fps:.2f}")
            else:
                # End of video
                self.is_playing = False
                self.timer.stop()
                pygame.mixer.music.stop()
                self.playButton.setText("Play")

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