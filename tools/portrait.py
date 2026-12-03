#!/usr/bin/env python3
"""Recadre une photo d'article en portrait 9:16 (2160x3840) avec la personne EN GRAND (format « une personne, une actu »).

Usage :
  python3 tools/portrait.py SRC OUT --cx 0.49 --cy 0.29 --fw 0.10 [--size 0.30] [--y 0.60]

- --cx, --cy : centre du visage dans la photo source (fractions de la largeur et de la hauteur).
- --fw : largeur du visage dans la source (fraction de la largeur de la source).
- --size : largeur du visage voulue dans l'image finale (fraction de la largeur, 0.30 par défaut).
- --y : hauteur du centre du visage dans l'image finale (0.60 : sous les titres, au-dessus des sous-titres).
Les zones hors de la photo sont comblées par un fond flou de la même photo. Toujours regarder le résultat.
"""
import argparse

import cv2
import numpy as np

OW, OH = 2160, 3840


def hd_upscale(bgr, scale):
    """Agrandit d'un facteur `scale` par paliers x2 en Lanczos, après débruitage des artefacts JPEG,
    avec renforcement de netteté à chaque palier puis des détails fins."""
    h, w = bgr.shape[:2]
    tw, th = int(w * scale), int(h * scale)
    img = cv2.fastNlMeansDenoisingColored(bgr, None, 3, 3, 7, 21)
    while img.shape[1] < tw:
        f = min(2.0, tw / img.shape[1])
        img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(img, (0, 0), 1.2)
        img = cv2.addWeighted(img, 1.25, bl, -0.25, 0)
    img = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--cx", type=float, required=True)
    ap.add_argument("--cy", type=float, required=True)
    ap.add_argument("--fw", type=float, required=True)
    ap.add_argument("--size", type=float, default=0.30)
    ap.add_argument("--y", type=float, default=0.60)
    a = ap.parse_args()
    src = cv2.imread(a.src)
    if src is None:   # webp ou autre format : passage par Pillow
        from PIL import Image
        src = cv2.cvtColor(np.array(Image.open(a.src).convert("RGB")), cv2.COLOR_RGB2BGR)
    h, w = src.shape[:2]
    # fond : photo agrandie pour couvrir, très floue et un peu assombrie
    s0 = max(OW / w, OH / h)
    bg = cv2.resize(src, (int(w * s0) + 2, int(h * s0) + 2), interpolation=cv2.INTER_LINEAR)
    y0, x0 = (bg.shape[0] - OH) // 2, (bg.shape[1] - OW) // 2
    bg = cv2.GaussianBlur(bg[y0:y0 + OH, x0:x0 + OW], (0, 0), 60) * 0.75
    # premier plan : la photo à l'échelle voulue, le visage placé en (0.5, y)
    s = a.size * OW / (a.fw * w)
    if s > 1:   # agrandissement soigné (paliers x2 Lanczos, débruitage, détails) : vignette 4K nette
        fg = hd_upscale(src, s)
    else:
        fg = cv2.resize(src, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    ox = int(OW * 0.5 - a.cx * fg.shape[1])
    oy = int(OH * a.y - a.cy * fg.shape[0])
    # masque aux bords adoucis (fondu dans le fond flou)
    m = np.zeros(fg.shape[:2], np.float32)
    f = int(0.04 * OW)
    m[f:-f or None, f:-f or None] = 1
    m = cv2.GaussianBlur(m, (0, 0), f / 2)
    out = bg.astype(np.float32)
    xa, ya, xb, yb = max(0, ox), max(0, oy), min(OW, ox + fg.shape[1]), min(OH, oy + fg.shape[0])
    if xb > xa and yb > ya:
        sub = fg[ya - oy:yb - oy, xa - ox:xb - ox].astype(np.float32)
        mm = m[ya - oy:yb - oy, xa - ox:xb - ox][..., None]
        out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - mm) + sub * mm
    cv2.imwrite(a.out, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("OK", a.out)


if __name__ == "__main__":
    main()
