print("Starting Video and Audio Waveform Player...")
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QSlider, QLabel, QFileDialog, QSizePolicy, QScrollBar
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget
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
import time
print("Imports completed.")

class VideoWaveformPlayer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video and Audio Waveform Player")
        self.setGeometry(100, 100, 1200, 1000)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Video widget
        self.video_widget = QVideoWidget()
        self.video_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.video_widget)

        # Media player
        self.media_player = QMediaPlayer(self)
        self.media_player.setVideoOutput(self.video_widget)

        # Waveform canvas
        self.figure = plt.Figure()  # Default size
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ax = self.figure.add_subplot(111)
        layout.addWidget(self.canvas)

        # Scrollbar for waveform
        self.scrollbar = QScrollBar(Qt.Horizontal)
        self.scrollbar.valueChanged.connect(self.on_scrollbar_changed)
        layout.addWidget(self.scrollbar)

        # Connect waveform events
        self.canvas.mpl_connect('button_press_event', self.on_waveform_click)
        self.canvas.mpl_connect('scroll_event', self.on_scroll)

        # Controls
        controls_layout = QVBoxLayout()
        self.play_pause_button = QPushButton("Play")
        self.play_pause_button.clicked.connect(self.play_pause)
        controls_layout.addWidget(self.play_pause_button)

        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.sliderMoved.connect(self.set_position)
        controls_layout.addWidget(self.position_slider)

        self.fps_label = QLabel("Video FPS: N/A | Actual FPS: N/A | Time: 0.000 s | Pos: 0 ms")
        controls_layout.addWidget(self.fps_label)

        layout.addLayout(controls_layout)

        # Timer for updating waveform and FPS
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_waveform_and_fps)
        self.update_timer.start(100)  # Update every 100ms

        # Variables
        self.video_path = None
        self.audio_data = None
        self.sample_rate = None
        self.video_fps = None
        self.last_time = time.time()
        self.frame_count = 0
        self.total_time = 0
        self.view_center = 0
        self.view_width = 0

        # Connect media player signals
        self.media_player.positionChanged.connect(self.update_position)
        self.media_player.durationChanged.connect(self.update_duration)
        self.media_player.error.connect(self.handle_error)
        self.media_player.mediaStatusChanged.connect(self.on_media_status)
        self.media_player.metaDataChanged.connect(self.on_meta_data_changed)

        # Load video
        if len(sys.argv) > 1:
            self.load_video_from_path(sys.argv[1])
        else:
            self.load_video()

    def keyPressEvent(self, event):
        if self.media_player.state() == QMediaPlayer.PausedState and self.video_fps:
            frame_time_ms = int(1000 / self.video_fps)
            if event.key() == Qt.Key_D:
                # Next frame
                current_pos = self.media_player.position()
                new_pos = min(current_pos + frame_time_ms, self.media_player.duration())
                self.media_player.setPosition(new_pos)
            elif event.key() == Qt.Key_A:
                # Previous frame
                current_pos = self.media_player.position()
                new_pos = max(0, current_pos - frame_time_ms)
                self.media_player.setPosition(new_pos)
        else:
            super().keyPressEvent(event)

    def handle_error(self, error):
        print("MediaPlayer error:", error)

    def on_media_status(self, status):
        print("Media status:", status)
        if status == QMediaPlayer.BufferedMedia:
            self.on_meta_data_changed()

    def load_video(self):
        fileName, _ = QFileDialog.getOpenFileName(self, "Open Video File", "", "Video Files (*.mp4 *.avi *.mov)")
        if fileName:
            self.load_video_from_path(fileName)

    def load_video_from_path(self, fileName):
        print("Loading video:", fileName)
        self.video_path = fileName
        url = QUrl.fromLocalFile(fileName)
        print("QUrl:", url)
        self.media_player.setMedia(QMediaContent(url))
        self.extract_audio(fileName)
        self.total_time = len(self.audio_data) / self.sample_rate if self.audio_data is not None else 0
        self.view_center = self.total_time / 2
        self.view_width = self.total_time
        self.scrollbar.setRange(0, int(self.total_time * 1000))
        self.scrollbar.setValue(int(self.view_center * 1000))
        self.update_waveform(0)

    def play_pause(self):
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.media_player.pause()
            self.play_pause_button.setText("Play")
        else:
            self.media_player.play()
            self.play_pause_button.setText("Pause")

    def extract_audio(self, video_path):
        clip = VideoFileClip(video_path)
        audio = clip.audio
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        audio.write_audiofile(temp_audio.name, logger=None)
        temp_audio.close()
        self.sample_rate, self.audio_data = wav.read(temp_audio.name)
        os.unlink(temp_audio.name)  # Delete temp file after reading
        clip.close()

    def update_waveform(self, current_time=0):
        if self.audio_data is not None:
            if not hasattr(self, 'waveform_plotted'):
                time_axis = np.linspace(0, len(self.audio_data) / self.sample_rate, num=len(self.audio_data))
                self.ax.clear()
                self.ax.plot(time_axis, self.audio_data)
                self.waveform_plotted = True
            self.ax.set_xlim(max(0, self.view_center - self.view_width/2), min(self.total_time, self.view_center + self.view_width/2))
            if hasattr(self, 'vline'):
                self.vline.remove()
            self.vline = self.ax.axvline(current_time, color='red', linestyle='--', linewidth=1)
            self.canvas.draw()

    def on_waveform_click(self, event):
        if event.xdata is not None:
            time_sec = event.xdata
            position_ms = int(time_sec * 1000)
            self.media_player.setPosition(position_ms)
            self.update_waveform(time_sec)

    def on_scroll(self, event):
        if self.total_time > 0:
            if 'ctrl' in event.modifiers:
                # Ctrl + wheel: zoom
                if event.button == 'up':
                    self.view_width *= 0.9
                elif event.button == 'down':
                    self.view_width *= 1.1
                self.view_width = max(0.1, min(self.total_time, self.view_width))
            else:
                # wheel: pan
                pan_amount = self.view_width * 0.1
                if event.button == 'up':
                    self.view_center -= pan_amount
                elif event.button == 'down':
                    self.view_center += pan_amount
                self.view_center = max(self.view_width/2, min(self.total_time - self.view_width/2, self.view_center))
            self.update_xlim()

    def on_scrollbar_changed(self, value):
        self.view_center = value / 1000.0
        self.update_xlim()

    def update_xlim(self):
        self.ax.set_xlim(max(0, self.view_center - self.view_width/2), min(self.total_time, self.view_center + self.view_width/2))
        self.canvas.draw()
        self.scrollbar.blockSignals(True)
        self.scrollbar.setValue(int(self.view_center * 1000))
        self.scrollbar.blockSignals(False)

    def set_position(self, position):
        self.media_player.setPosition(position)
        self.update_waveform(position / 1000.0)

    def update_position(self, position):
        self.position_slider.setValue(position)
        self.update_waveform(position / 1000.0)
        # Update time in label
        time_sec = position / 1000.0
        current_fps = getattr(self, 'video_fps', None)
        actual_fps = getattr(self, 'actual_fps', 'N/A')
        self.fps_label.setText(f"Video FPS: {current_fps or 'N/A'} | Actual FPS: {actual_fps} | Time: {time_sec:.3f} s | Pos: {position} ms")

    def update_duration(self, duration):
        self.position_slider.setRange(0, duration)

    def on_meta_data_changed(self):
        available_keys = self.media_player.availableMetaData()
        print("Available meta data keys:", available_keys)
        if "VideoFrameRate" in available_keys:
            self.video_fps = self.media_player.metaData("VideoFrameRate")
            print("Video FPS:", self.video_fps)
            # Update label
            position = self.media_player.position()
            time_sec = position / 1000.0
            self.fps_label.setText(f"Video FPS: {self.video_fps} | Actual FPS: N/A | Time: {time_sec:.3f} s | Pos: {position} ms")

    def update_waveform_and_fps(self):
        # This is called periodically, but waveform is updated via positionChanged
        # Calculate actual FPS if playing
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.frame_count += 1
            current_time = time.time()
            elapsed = current_time - self.last_time
            if elapsed >= 1.0:
                actual_fps = self.frame_count / elapsed
                self.actual_fps = f"{actual_fps:.2f}"
                self.frame_count = 0
                self.last_time = current_time
        # Update label with current time
        position = self.media_player.position()
        time_sec = position / 1000.0
        current_fps = getattr(self, 'video_fps', None)
        actual_fps = getattr(self, 'actual_fps', 'N/A')
        self.fps_label.setText(f"Video FPS: {current_fps or 'N/A'} | Actual FPS: {actual_fps} | Time: {time_sec:.3f} s | Pos: {position} ms")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = VideoWaveformPlayer()
    player.show()
    sys.exit(app.exec_())