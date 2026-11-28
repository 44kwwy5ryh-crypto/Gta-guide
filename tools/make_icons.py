"""Génère l'icône originale de Leonida Explorer (aucun logo Rockstar)."""
from PIL import Image, ImageDraw, ImageFilter
import math, sys
def icon(S, pad=0.0):
    im = Image.new("RGB", (S, S), "#0c0716"); d = ImageDraw.Draw(im)
    for y in range(S):  # ciel nocturne -> violet
        t = y / S; d.line([(0, y), (S, y)], fill=(int(12 + 70*t), int(7 + 10*t), int(22 + 60*t)))
    c, r = S/2, S*(0.30 - pad*0.3)
    sun = Image.new("RGBA", (S, S)); sd = ImageDraw.Draw(sun)
    for y in range(int(c - r), int(c + r)):
        t = (y - (c - r)) / (2*r); col = (255, int(61 + 150*t), int(139 - 90*t))
        h = math.sqrt(max(0, r*r - (y - c)**2)); sd.line([(c - h, y - S*0.05), (c + h, y - S*0.05)], fill=col + (255,))
    for i in range(5):  # bandes du soleil rétro
        yy = c - S*0.05 + r*0.15 + i*r*0.17; sd.rectangle([0, yy, S, yy + S*0.012*(i+1)], fill=(0, 0, 0, 0))
    glow = sun.filter(ImageFilter.GaussianBlur(S*0.04)); im.paste(glow, (0, 0), glow); im.paste(sun, (0, 0), sun)
    hz = int(S*0.68); d.rectangle([0, hz, S, S], fill="#120a22")  # mer
    for i in range(6):
        yy = hz + i*i*S*0.008 + S*0.01; d.line([(0, yy), (S, yy)], fill=(45, 226, 230), width=max(1, S//200))
    # palmier
    bx, by = S*0.70, hz + S*0.02; tx, ty = S*0.62, S*0.36
    d.line([(bx, by), (S*0.67, S*0.55), (tx, ty)], fill="#05020a", width=int(S*0.035), joint="curve")
    for ang, ln in [(-160, .22), (-130, .2), (-95, .14), (-40, .2), (-10, .22), (20, .16)]:
        a = math.radians(ang); pts = []
        for k in range(12):
            u = k/11; ex = tx + math.cos(a)*S*ln*u; ey = ty + math.sin(a)*S*ln*u + (u**2)*S*0.06
            pts.append((ex, ey))
        d.line(pts, fill="#05020a", width=int(S*0.03), joint="curve")
    # cadre néon
    m = int(S*0.06); d.rounded_rectangle([m, m, S-m, S-m], radius=int(S*0.16), outline=(255, 61, 139), width=max(2, S//60))
    return im
for size, name, pad in [(192, "icon-192.png", 0), (512, "icon-512.png", 0), (180, "apple-touch-icon.png", 0), (512, "maskable-512.png", 0.15)]:
    im = icon(512, pad).resize((size, size), Image.LANCZOS); im.save(f"icons/{name}")
print("ok")
