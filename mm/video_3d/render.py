"""Video 3D a lápiz. Cuadros sueltos: python render.py 1.5,4.9   ·   Video: python render.py --video  (MM_FFMPEG = ffmpeg)."""
import base64, os, subprocess, sys, time
from playwright.sync_api import sync_playwright
AQUI = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(AQUI, "cache")
sys.path.insert(0, os.path.join(AQUI, "..", "video_depresion")); sys.path.insert(0, os.path.join(AQUI, ".."))
FPS, DUR = 24, 33.0


def main():
    import video as V
    os.makedirs(CACHE, exist_ok=True)
    subs = [[float(a), float(b), s] for a, b, s in V.tiempos_subtitulos()]
    for s in subs:                                      # una palabra clave por frase (Clash Grotesk Semibold)
        for k in ("solo", "enorme", "Pesa", "cueste más", "tratamiento", "alguien de confianza", "repartir el peso"):
            s[2] = s[2].replace(k, f"*{k}*", 1)
    lee = lambda n: open(os.path.join(AQUI, n), encoding="utf-8").read()
    video = sys.argv[1] == "--video"
    ts = [i / FPS for i in range(int(DUR * FPS))] if video else [float(x) for x in sys.argv[1].split(",")]
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True, args=["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"])
        g = b.new_page(); g.set_default_timeout(0)
        g.on("pageerror", lambda e: print("ERROR", e))
        g.goto("file:///" + os.path.join(AQUI, "index.html").replace("\\", "/"))
        url = lambda n, m: f"data:{m};base64," + base64.b64encode(open(os.path.join(AQUI, "marca", n), "rb").read()).decode()
        g.evaluate("m=>marca(m)", dict(
            fuentes=[["Clash Display", url("ClashDisplay-Medium.woff2", "font/woff2"), "500"], ["Clash Grotesk", url("ClashGrotesk-Regular.woff2", "font/woff2"), "400"],
                     ["Clash Grotesk", url("ClashGrotesk-Semibold.woff2", "font/woff2"), "600"], ["Waiting for the Sunrise", url("WaitingfortheSunrise-Regular.ttf", "font/ttf"), "400"]],
            img={k: url(n, "image/svg+xml") for k, n in dict(trama="trama-pizarra.svg", logo="logotipo-sobre-niebla.svg", doble="grafismo-subrayado-doble-mandarina.svg",
                                                             onda="grafismo-subrayado-onda-mandarina.svg").items()}))
        g.evaluate("([a,b,c])=>iniciar(a,b,c)", [lee("motor.glsl"), lee("lapiz.glsl"), subs])
        carpeta = os.path.join(CACHE, "render" if video else "pruebas"); os.makedirs(carpeta, exist_ok=True)
        t0 = time.time()
        for i, t in enumerate(ts):
            d = g.evaluate("t=>{cuadro(t);return out.toDataURL('image/jpeg',.96)}", t)
            with open(os.path.join(carpeta, f"f{i:04d}.jpg" if video else f"{t:05.2f}.jpg"), "wb") as f:
                f.write(base64.b64decode(d.split(",")[1]))
            if not video or i % 48 == 0:
                print(f"{t:.2f}s  ({time.time()-t0:.0f}s)", flush=True)
        b.close()
    if video:
        wav = V.pista_audio(os.path.join(CACHE, "pista.wav")); sal = os.path.join(AQUI, "..", "revision", "video", "depresion_3d_v2_kiron.mp4")
        subprocess.run([os.environ["MM_FFMPEG"], "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(carpeta, "f%04d.jpg"), "-i", wav,
                        "-vf", "scale=in_range=pc:out_range=tv", "-af", "apad", "-t", str(DUR), "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", sal], check=True)
        print(sal, os.path.getsize(sal))


main()
