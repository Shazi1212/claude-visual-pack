# Prompt: make Claude draw a video from your song

Paste this into Claude Code in this folder:

> Here is a song: `<path>`. Run `analyze.py` on the 20 seconds from `<start>`, check the numbers it prints (hits, BPM, drop) and listen-check them against the waveform. Then change `draw.py` so the film fits this song: tell a new little story that fits this song (a new place, a new character, what happens at the drop) but keep the rule that every move comes from a hit in `t/events.json` and every animation line ends with the hit it came from. Render it with HyperFrames, put the song under it, and show me three frames: before the drop, the drop, and after.
