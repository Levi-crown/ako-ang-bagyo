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

Everything is in one file, [`index.html`](index.html): plain JavaScript and Canvas 2D, with no libraries, images, or build step.

- 11 scenes timed to the song, from the intro to the outro
- Stickman arms and legs posed with two-bone inverse kinematics
- Rain, wind, lightning, a tornado, and a house that breaks apart, all drawn in code
- A camera that pans and zooms with each scene
- A timeline, chapter buttons, volume, and fullscreen

## Run it

Download the repo and open `index.html` in a browser. Click the scene or press Space to play or pause.

## Music and lyrics

The song and its lyrics belong to SHEAN, so they are not in this repo. The animation plays silently without them.

- **Music:** put your own copy beside `index.html` and name it `ako-ang-bagyo.mp3`.
- **Captions:** add lines to `LYRICS` in `index.html`, as `[startSeconds, endSeconds, 'text']`.
