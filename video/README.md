# Animated intro

`intro.html` is the 30-second intro animation (1920x1080). `render.py` records it frame by frame in headless Chrome and encodes it with ffmpeg.

```bash
pip install playwright && playwright install chromium   # needs ffmpeg too
python render.py frames 5 12 20 26    # still frames to check
python render.py video                # writes satarkai_intro.mp4
```

To change text or timing, edit `intro.html` (each scene's timing is in `seek(t)`), then render again.

## Version 2 (with sound)

`intro2.html` is the 34-second version with a cold open, day counter, glitch, the real Pune case and a rewind. `sound.py` synthesises its music and sound effects in sync with the animation (`music.wav`, `sfx.wav`).

```bash
python render2.py video     # silent video
python sound.py             # music.wav, sfx.wav, mix.wav
ffmpeg -i satarkai_intro_v2_silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k -shortest satarkai_intro_v2.mp4
```
