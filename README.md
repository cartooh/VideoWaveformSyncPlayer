# VideoWaveformSyncPlayer

このPythonツールは、動画を再生しながら音声波形を同期表示できます。動画と音声波形を比較しながら、ミリ秒単位でのシークや時間計測が可能です。

## 機能

- PyQt5による動画再生（QMediaPlayer/QVideoWidget、MP4/AVI/MOV等対応）
- matplotlibによる音声波形の同期表示
- ミリ秒単位のシーク
- HH:MM:SS.mmm形式の時間表示
- 波形クリックでシーク
- Ctrl+ホイールで波形の横方向拡大縮小、ホイール/スクロールバーで左右移動
- Pause中にAキー（1フレーム戻し）、Dキー（1フレーム送り）
- 下部ラベルに「Video FPS」「Actual FPS」「Time（秒・小数第3位まで）」「Pos（ms）」をリアルタイム表示

## 必要条件

必要なパッケージは以下でインストールできます：

```
pip install -r requirements.txt
```

**注意:** WindowsでPyQt5のQMediaPlayerを使ってMP4等を再生する場合、コーデックパックが必要です。動画が再生できない場合は[K-Lite Codec Pack](https://www.codecguide.com/download_kl.htm)（Full推奨）をインストールしてください。

winget例：
```
winget install -e --id CodecGuide.K-LiteCodecPack.Full
```

## 使い方

メインスクリプトを実行：

```
python main.py
```

またはコマンドライン引数で動画ファイルを指定：

```
python main.py path/to/video.mp4
```

ファイル未指定時はダイアログで選択できます。

- 動画が上部、音声波形が下部に表示されます。
- スライダーでミリ秒単位のシークが可能です。
- 下部ラベルに現在位置やFPS等が表示されます。

## 主な操作

- Play/Pauseボタンで再生・一時停止
- スライダーで任意位置にシーク
- 波形クリックでその位置にシーク
- Ctrl+ホイールで波形の拡大縮小、ホイール/スクロールバーで左右移動
- Pause中はAキーで1フレーム戻し、Dキーで1フレーム送り
- 下部ラベルでVideo FPS, Actual FPS, Time（秒・小数第3位まで）, Pos（ms）をリアルタイム表示

## 依存モジュール

- PyQt5 (>=5.15.11)
- opencv-python (>=4.11.0.86)
- numpy (>=2.4.0)
- matplotlib (>=3.10.8)
- scipy (>=1.16.3)
- moviepy (>=2.2.1)
- pydub (>=0.25.1)
- pygame (>=2.6.1)
- pyqt5-qt5==5.15.2

requirements.txt または pyproject.toml を参照してください。