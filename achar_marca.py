"""Procura as marcas d'água dos perfis de origem do Italo (todas as imagens marca_*.png desta pasta) no vídeo.
Uso: python3 -I achar_marca.py video.mp4 X Y W H   (X Y W H = área do vídeo real, saída de detectar_area)
Imprime uma linha 'x y w h score nome' por marca encontrada (na escala do vídeo recortado),
'MOVEL nome' se uma marca muda de lugar durante o vídeo, ou nada se não achar nenhuma.
Uma mesma marca pode aparecer em mais de um lugar (ex.: @biscoitonoelito em cima e embaixo)."""
import subprocess, sys, os, glob
import numpy as np, cv2

src = sys.argv[1]; X, Y, W, H = map(int, sys.argv[2:6])
pasta = os.path.dirname(os.path.abspath(__file__))
marcas = []
for f in sorted(glob.glob(os.path.join(pasta, "marca_*.png"))):
    t = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if t is not None and t.shape[0] < H and t.shape[1] < W:
        marcas.append((os.path.basename(f)[6:-4], cv2.Canny(t, 60, 160), t.shape[1], t.shape[0]))

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout)
LIM = 0.30
achados = {m[0]: [] for m in marcas}      # nome -> lista de (frame, score, x, y)
NF = 6
for i, t in enumerate(np.linspace(0.5, max(0.6, dur - 0.5), NF)):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                          "-vf", f"crop={W}:{H}:{X}:{Y}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    if len(raw) != W * H: continue
    ed = cv2.Canny(np.frombuffer(raw, np.uint8).reshape(H, W), 60, 160)
    for nome, tp, tw, th in marcas:
        r = cv2.matchTemplate(ed, tp, cv2.TM_CCOEFF_NORMED)
        for _ in range(3):                     # até 3 cópias da mesma marca por frame
            _, mx, _, loc = cv2.minMaxLoc(r)
            if mx < LIM: break
            achados[nome].append((i, mx, loc[0], loc[1]))
            x0, y0 = max(0, loc[0] - tw // 2), max(0, loc[1] - th // 2)
            r[y0:loc[1] + th // 2 + 1, x0:loc[0] + tw // 2 + 1] = -1

saida = []
for nome, tp, tw, th in marcas:
    pts = achados[nome]
    if len({p[0] for p in pts}) < 2: continue          # precisa aparecer em pelo menos 2 frames
    grupos = []                                         # agrupa por posição
    for f, s, x, y in sorted(pts, key=lambda p: -p[1]):
        for g in grupos:
            if abs(g["x"] - x) <= 25 and abs(g["y"] - y) <= 25:
                g["frames"].add(f); g["s"] = max(g["s"], s); break
        else:
            grupos.append({"x": x, "y": y, "s": s, "frames": {f}})
    fixos = [g for g in grupos if len(g["frames"]) >= 2]
    if not fixos:
        print("MOVEL", nome); sys.exit(0)               # marca se mexe: delogo fixo não resolve
    for g in fixos:
        saida.append(f'{g["x"]} {g["y"]} {tw} {th} {g["s"]:.2f} {nome}')
print("\n".join(saida))
