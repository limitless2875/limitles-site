"""Assemble les plans Blender : halo, éclat, transitions, grain. usage : post.py dossier_rendus sortie.mp4 [f0,f1,…]"""
import cv2, numpy as np, sys, subprocess, os
from concurrent.futures import ThreadPoolExecutor
R, OUT = sys.argv[1:3]; W, H = 1080, 1920
CUT = [('S1', 45), ('S2a', 22), ('S2b', 23), ('S3', 60), ('S4a', 15), ('S4b', 15), ('S4d', 15), ('S5', 105), ('S6', 75), ('S7', 105)]
L = [(s, i, n) for s, n in CUT for i in range(n)]; START = {}; k = 0
for s, n in CUT: START[s] = k; k += n
cv2.setNumThreads(1); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot((xx-W/2)/W, (yy-H/2)/H*1.25); VIG = (1-.55*np.clip(rr-.32, 0, 1)**1.6*2)[..., None]
def zoomblur(x, a, n=24, c=(W/2, H/2)):
    o = np.zeros_like(x)
    for i in range(n): s = 1+a*i/n; o += cv2.warpAffine(x, np.float32([[s, 0, c[0]*(1-s)], [0, s, c[1]*(1-s)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return o/n
def whip(x, d, n=28):
    o = np.zeros_like(x)
    for i in range(n): t = d*(i/(n-1)-.5); o += cv2.warpAffine(x, np.float32([[1, 0, t], [0, 1, t*.12]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return o/n
def split(x, d):
    f = lambda c, s: cv2.warpAffine(x[..., c], np.float32([[1+s, 0, -s*W/2], [0, 1+s, -s*H/2]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return np.dstack([f(0, d), x[..., 1], f(2, -d*.6) if d < 0 else cv2.warpAffine(x[..., 2], np.float32([[1-d*.0+d*.6, 0, -d*.6*W/2], [0, 1+d*.6, -d*.6*H/2]]), (W, H), borderMode=cv2.BORDER_REFLECT)])
def frame(g):
    s, i, n = L[g]; p = f'{R}/{s}_{i:04d}.png'
    if not os.path.exists(p): return np.zeros((H, W, 3), np.uint8)
    x = cv2.imread(p, -1).astype(np.float32)/65535; x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); x = np.clip(x, 0, 1); x = x+.35*(x-cv2.GaussianBlur(x, (0, 0), 1.3)); x = np.clip(x, 0, 1)
    # transitions
    a = i; b = n-1-i
    if s in ('S4a', 'S4b', 'S4d') and a < 3: x = whip(x, (260, 120, 40)[a]*(1 if s != 'S4b' else -1)); x = split(x, (.016, .009, .004)[a])
    if s == 'S3' and b < 5: x = zoomblur(x, (.30, .20, .12, .06, .03)[b])
    if s == 'S4d' and b < 3: x = zoomblur(x, (.32, .18, .07)[b])
    if s == 'S5' and a < 3: x = zoomblur(x, (.28, .13, .05)[a])
    if s == 'S2a' and a < 3: x = whip(x, (300, 130, 40)[a])
    if s == 'S2b' and a < 3: x = whip(x, (-300, -130, -40)[a]); 
    if s == 'S1' and b < 3: x = whip(x, (300, 120, 40)[b])
    if s in ('S5', 'S6') and b < 5: x = zoomblur(x, (.34, .22, .13, .07, .03)[b])
    if s == 'S7' and a < 4: x = zoomblur(x, (.30, .18, .09, .04)[a])
    if s == 'S3' and a < 8: x = split(x, .013*(1-a/8)**2)
    if s == 'S5' and 30 <= a < 37: x = split(x, .010*(1-(a-30)/7)**2)
    if s == 'S6':
        for h in (0, 7.5, 15):
            if 0 <= a-h < 5: x = split(x, .010*(1-(a-h)/5)**2)
    # halo cyan : hautes lumières étalées
    sm = cv2.resize(x, (W//4, H//4), interpolation=cv2.INTER_AREA); lum = sm.max(2, keepdims=True); sat = (lum-sm.min(2, keepdims=True))/np.maximum(lum, 1e-3); hi = sm*np.clip((lum-.55)/.4, 0, 1)*(.10+.9*np.clip(sat*3.2, 0, 1)); glow = sum(cv2.GaussianBlur(hi, (0, 0), q)*w for q, w in ((4, .45), (14, .42), (42, .5)))
    x = 1-(1-x)*(1-np.clip(cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR), 0, 1)*np.float32([1.1, 1.0, .85]))
    x = x*VIG; x = np.clip(x, 0, 1); x = x*(1+.10*(x-.5)*(1-x)*4*.5)   # léger contraste
    # éclats
    fl = {('S3', 0): .85, ('S3', 1): .45, ('S3', 2): .22, ('S3', 3): .1, ('S6', 0): .35, ('S6', 1): .15, ('S7', 0): .55, ('S7', 1): .28, ('S7', 2): .12, ('S5', 30): .22, ('S5', 31): .1}.get((s, i), 0)
    x = x+(np.float32([.98, .97, .86])-x)*fl
    if s == 'S2b' and b < 4: x = x*(0, 0, .15, .55)[b]
    if s == 'S1' and a < 5: x = x*(a/5)
    if s == 'S7': x = x*(1-.38*np.clip((yy-1220)/260, 0, 1)-.18*np.clip((560-yy)/300, 0, 1))[..., None]
    x = x+np.random.default_rng(g).normal(0, .011, (H, W, 1)).astype(np.float32)
    return (np.clip(x, 0, 1)*255+.5).astype(np.uint8)
if len(sys.argv) > 3:
    for g in map(int, sys.argv[3].split(',')): cv2.imwrite(f'{OUT}_{g:04d}.png', frame(g))
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '11', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for f in ex.map(frame, range(len(L))): p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
