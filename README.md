<p align="center">
  <img src="assets/intro.webp" width="100%" alt="A stickman walking in the rain past a streetlight, under the title Ako Ang Bagyo">
</p>

<h1 align="center">Ako Ang Bagyo</h1>

<p align="center">
  A 4-minute stickman music video for the song "Ako Ang Bagyo" by SHEAN, drawn live in the browser.<br>
  Watch it with the music on <a href="https://chrisbenedict.vercel.app">my portfolio</a>: press play on the music player.
</p>

<table>
  <tr>
    <td><img src="assets/house.webp" alt="A tornado tearing the roof off a small house"></td>
    <td><img src="assets/eye.webp" alt="The calm eye of the storm"></td>
    <td><img src="assets/rain.webp" alt="The stickman alone in the rain under a streetlight"></td>
  </tr>
</table>

## About

- **`relapse.py`** starts the show. It serves the files on your own computer, opens the animation in its own centered window, and shows the lyrics in the terminal in time with the song. It uses only Python's standard library.
- **`scene.html`** is the animation itself: plain JavaScript and Canvas 2D, with no libraries or image files. Rain, wind, lightning, a tornado, and a house that breaks apart are all drawn in code, and the stickman's arms and legs are posed with two-bone inverse kinematics.

## How to run

You need Windows, [Python 3.10 or newer](https://www.python.org/downloads/), and Google Chrome or Microsoft Edge. There is nothing to install with pip.

1. Download the code. Click **Code**, then **Download ZIP**, and extract it. Or use Git:

   ```
   git clone https://github.com/Levi-crown/ako-ang-bagyo.git
   ```

2. Open a terminal in the folder and run:

   ```
   python relapse.py
   ```

The window opens and plays by itself, with music. Close it to exit.

| Control | Action |
| --- | --- |
| Space | Play or pause |
| F or double-click | Fullscreen |

## Music and lyrics

The song and its lyrics belong to SHEAN, so the files are not in this repo.

- **Music** plays from [SHEAN's own upload on YouTube](https://www.youtube.com/watch?v=dJRd8dms_rM), in a small player in the corner. This needs internet. Without it, the animation plays silently.
- **To hide the player**, put your own copy of the song in the folder and name it `ako-ang-bagyo.mp3`.
- **To show lyrics**, fill in both `LYRICS` lists: `(start_seconds, "text")` in `relapse.py` for the terminal, and `[startSeconds, endSeconds, 'text']` in `scene.html` for the captions.
