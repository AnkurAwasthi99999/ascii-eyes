# ascii-eyes

A small Python script that plays a video as ASCII art right inside your terminal.

I wrote it one evening when I was bored. I had seen a reel where a close-up of someone's eyes was turned into text characters, and I wanted to see how hard it would be to build something like that myself. It turned out to be around 100 lines.

It works with any video, not just eyes. Close-up faces, logos and high-contrast clips look the best.

## How it works

1. OpenCV reads the video frame by frame.
2. Black bars at the top and bottom are cropped away automatically.
3. Each frame is converted to grayscale and shrunk to fit your terminal window.
4. Every pixel's brightness is mapped to a character. Dark pixels become spaces, bright ones become `@`. The full set, from dark to bright, is ` .:-=+*#%@`.
5. The frames are printed one after another at the video's original FPS.

A couple of details that took me a while to get right:

- **Rows are halved.** A character in the terminal is roughly twice as tall as it is wide. Without halving the rows, the picture looks stretched.
- **One contrast range for the whole video.** My first version normalized each frame separately and the picture flickered badly. Now the brightness range is calculated once from all frames (2nd to 98th percentile), so it stays stable.

## Requirements

- Python 3.8 or newer
- `opencv-python`
- `numpy`

Tested on Windows 10/11 with Python 3.11. It should also work on Linux and macOS, but I haven't tried those yet.

## Setup

```
git clone https://github.com/YOUR-USERNAME/ascii-eyes.git
cd ascii-eyes
pip install -r requirements.txt
```

## Running it

Put a video in the same folder, name it `eyes.mp4`, and run:

```
python ascii_eyes.py
```

Or give it any video file:

```
python ascii_eyes.py path/to/video.mp4
```

Press `Ctrl+C` to stop.

### Options

| Option | What it does |
|--------|--------------|
| `--cols 120` | Force a specific width in characters instead of fitting the terminal |
| `--invert` | Swap light and dark (use this if the picture looks like a negative) |
| `--once` | Play the video one time instead of looping |

Example:

```
python ascii_eyes.py clip.mp4 --cols 160 --invert --once
```

## Getting a good picture

Most problems come down to the terminal, not the code.

- **Maximize the terminal.** In VS Code, click the maximize arrows on the terminal panel. A bigger window means more characters, which means more detail.
- **Make the font smaller.** Zoom out with `Ctrl` and `-`. Smaller characters act like smaller pixels.
- **Use a dark background.** The brightness mapping assumes white text on black. On a light theme, add `--invert`.
- **If the picture looks like random noise,** the lines are probably wrapping. Your terminal is too narrow for the width you picked, so make the window bigger or lower `--cols`.

## The video file

I haven't included a video in this repo. Use your own clip, or something you have permission to use. `.mp4` files are in the `.gitignore` so you don't commit them by accident.

## Changing the look

The easiest thing to play with is the character set at the top of the script:

```python
RAMP = np.array(list(" .:-=+*#%@"))
```

Try something like `" .oO0@"` for a bolder look, or a longer string for smoother shading. The characters need to go from dark to bright.

## Ideas for later

- Colored output using ANSI colors
- Live ASCII from a webcam
- Saving the result as a GIF or an HTML page

## License

MIT. Do whatever you want with it. See `LICENSE`.
