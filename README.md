# Video and Audio Waveform Player

This is a Python tool that allows you to play videos with synchronized audio waveform display. It supports millisecond-level seeking and enables time measurement by comparing video content and audio waveform.

## Features

- Video playback with PyQt5
- Synchronized audio waveform display using matplotlib
- Millisecond precision seeking
- Time display in HH:MM:SS.mmm format

## Requirements

Install the required packages using:

```
pip install -r requirements.txt
```

**Note:** On Windows, PyQt5's QMediaPlayer requires codec packs to play video files like MP4. If videos fail to load, install a codec pack such as [K-Lite Codec Pack](https://www.codecguide.com/download_kl.htm) (Full version recommended).

For example, using winget:
```
winget install -e --id CodecGuide.K-LiteCodecPack.Full
```

## Usage

Run the main script:

```
python main.py
```

Or specify a video file as a command-line argument:

```
python main.py path/to/video.mp4
```

Select a video file to load (if not specified). The video will play, and the audio waveform will be displayed below. Use the slider to seek to any position in millisecond precision. The time label shows the current position.

## Dependencies

- PyQt5
- opencv-python
- numpy
- matplotlib
- scipy
- moviepy
- pydub