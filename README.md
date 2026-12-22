# The VISUAL pack: Claude drew a video from a song

![A yellow dot jumps from rooftop to rooftop on the beat](demo.webp)

Give it a song. One Python file listens for every kick, clap and hi-hat. A second one turns each hit into a move in a little story: a dot walks home, climbs on the build, leaps at the drop and dances over the rooftops, and nothing is placed by hand.

From the "Can You Trust AI?" reel *Claude drew a video from a song*.

## What is in here

| File | What it does |
|---|---|
| `analyze.py` | Listens to the song with numpy and scipy only: kicks, claps, hi-hats, the tempo, the loud parts, the drop and a 12-band spectrum. Writes `t/events.json`. |
| `draw.py` | Turns `t/events.json` into a story film, `film/index.html`, a [HyperFrames](https://hyperframes.heygen.com) film. Every animation line ends with the hit it came from, e.g. `// kick 12 @ 4.52s`. |
| `audio/song.mp3` | The song used in the reel (made with ElevenLabs Music). |
| `finished/` | The reel, the silent film, the film with the song, and the analysis it was drawn from. |

## Run it on your own song

You need Python 3 with numpy and scipy, ffmpeg, and Node.js (for rendering).

```bash
python3 analyze.py path/to/your-song.mp3 30 20   # start at 0:30, use 20 seconds
python3 draw.py
cd film && npx --yes hyperframes@0.8.216 render -o ../film.mp4
```

Then put the same 20 seconds of the song under `film.mp4` in any editor, or with ffmpeg:

```bash
ffmpeg -i film.mp4 -ss 30 -t 20 -i path/to/your-song.mp3 -map 0:v -map 1:a -c:v copy -shortest film-with-song.mp4
```

To make the reel's film again: `python3 analyze.py audio/song.mp3 10 22`.

## How it maps: a little story

- **Act 1, until the build:** a dot walks home down a night street. Each kick is a hop, each clap switches on a window, each hi-hat lights a star.
- **Act 2, the build** (where the kicks speed up): a staircase appears one step per kick and the dot climbs it.
- **The drop:** the dot leaps, the sky flashes, a skyline rises. Building heights come from the spectrum, bass on the left.
- **Act 3:** the dot dances across the rooftops, one roof per kick. Each clap is a firework, each building's windows glow with its band of the spectrum, and the moon glows with the loudness.
- **End:** "Every move is a beat." and the dot lands as the full stop on the last kicks.

Change the story in `draw.py`: it is plain Python writing plain GSAP.

## Honest limits

It finds hits, not meaning. Busy or quiet mixes may need the thresholds in `hits()` tuned (`k`, the gap per instrument). Use only songs you have the rights to.

MIT licence. Made with Claude by Hafiz Khalid, [hmsk.life](https://hmsk.life).
