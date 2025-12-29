# Video and Audio Waveform Player

This is a Python tool that allows you to play videos with synchronized audio waveform display. It supports millisecond-level seeking and enables time measurement by comparing video content and audio waveform.

## Features

- Video playback with PyQt5
- Synchronized audio waveform display using matplotlib
- Millisecond precision seeking
- Time display in HH:MM:SS.mmm format

## Main Features

- Video playback with PyQt5 QMediaPlayer and QVideoWidget (MP4, AVI, MOV, etc.)
- Synchronized audio waveform display (matplotlib)
- Millisecond-precision seeking and time display (to 3 decimal places)
- Seek by clicking on the waveform
- Zoom (Ctrl+ホイール) and pan (ホイール/スクロールバー) the waveform horizontally
- Pause and frame-by-frame seek (A: previous, D: next)
- Real-time display of video FPS, actual FPS, current time (s), and seek position (ms)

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

## How to Use

1. Launch with `python main.py` or specify a video file as an argument.
2. The main window shows the video at the top and the audio waveform below.
3. Controls:
   - Play/Pause button: Toggle playback
   - Slider: Seek to any position (ms precision)
   - Waveform: Click to seek, Ctrl+ホイールで拡大縮小、ホイール/スクロールバーで左右移動
   - Pause中: Aキーで1フレーム戻し、Dキーで1フレーム送り
4. 下部ラベルに「Video FPS」「Actual FPS」「Time（秒・小数第3位まで）」「Pos（ms）」が表示されます

## Notes
- WindowsでMP4等を再生する場合はK-Lite Codec Pack等のコーデックが必要です
- 動画の表示サイズはウィンドウサイズに応じて自動調整されます
- 波形の高さは大きめに設定されています

## Dependencies (2025/12現在)

- PyQt5 (>=5.15.11)
- opencv-python (>=4.11.0.86)
- numpy (>=2.4.0)
- matplotlib (>=3.10.8)
- scipy (>=1.16.3)
- moviepy (>=2.2.1)
- pydub (>=0.25.1)
- pygame (>=2.6.1)

requirements.txt または pyproject.toml の内容を参照してください。