"""Render intro2.html to MP4: one encoded file per scene, joined with the concat demuxer.
Usage: python render.py frames 3.5 10 14.2 ...   -> JPEG stills for checking
       python render.py video                    -> satarkai_intro_v2_silent.mp4
"""
import asyncio
import os
import subprocess
import sys

from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, W, H = 30, 1920, 1080
SCENES = [(0, 8.6), (8.6, 19.2), (19.2, 26.0), (26.0, 34.0)]


async def page_ctx(p):
    b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--force-color-profile=srgb"])
    pg = await b.new_page(viewport={"width": W, "height": H})
    await pg.goto("file://" + os.path.join(HERE, "intro2.html"))
    await pg.evaluate("document.fonts.ready")
    return b, pg


async def frames(times):
    async with async_playwright() as p:
        b, pg = await page_ctx(p)
        for t in times:
            await pg.evaluate(f"seek({t})")
            await pg.screenshot(path=os.path.join(HERE, f"v2_{t:05.2f}.jpg"), type="jpeg", quality=92)
        await b.close()


async def video():
    parts = []
    async with async_playwright() as p:
        b, pg = await page_ctx(p)
        for si, (a, z) in enumerate(SCENES):
            out = os.path.join(HERE, f"v2scene{si}.mp4")
            tmp = os.path.join(HERE, f"v2scene{si}.part.mp4")
            ff = subprocess.Popen([
                "ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp],
                stdin=subprocess.PIPE)
            n = round((z - a) * FPS)
            for i in range(n):
                t = a + i / FPS
                await pg.evaluate(f"seek({t})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() != 0:
                raise SystemExit(f"ffmpeg failed on scene {si}")
            os.replace(tmp, out)
            parts.append(out)
            print(f"scene {si} done ({n} frames)", flush=True)
        await b.close()
    lst = os.path.join(HERE, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{x}'\n" for x in parts)
    final = os.path.join(HERE, "satarkai_intro_v2_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", final + ".part.mp4"], check=True)
    os.replace(final + ".part.mp4", final)
    print("wrote", final)


if __name__ == "__main__":
    if sys.argv[1] == "frames":
        asyncio.run(frames([float(x) for x in sys.argv[2:]]))
    else:
        asyncio.run(video())
