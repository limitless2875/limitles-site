"""Bande-son : musique composée en code (ré mineur, 120 bpm) + bruitages earshot calés à l'image.
usage : python3 son.py dossier_sfx sortie.wav"""
import numpy as np, soundfile as sf, subprocess, sys, os
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; DUR = 16.0; N = int(SR*DUR); D, OUT = sys.argv[1:3]; os.makedirs(D, exist_ok=True)
rng = np.random.default_rng(7); f2s = lambda f: f/30
def filt(x, fc, t='low', o=2): return sosfilt(butter(o, np.array(fc)/(SR/2), t, output='sos'), x, axis=0)
def st(x, p=0.): x = x if x.ndim == 2 else np.stack([x, x], 1); return x*np.array([min(1, 1-p), min(1, 1+p)])
def put(b, x, t, g=1.): i = int(round(t*SR)); j0 = max(0, -i); i = max(0, i); n = min(len(b)-i, len(x)-j0); b[i:i+n] += x[j0:j0+n]*g if n > 0 else 0
def load(p):
    x, r = sf.read(p, always_2d=True); x = x if r == SR else resample_poly(x, SR, r, axis=0); return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
hz = lambda m: 440*2**((m-69)/12)
tt = lambda d: np.arange(int(SR*d))/SR
def saw(f, d, n=1, det=0.): t = tt(d); return sum(2*((f*(1+det*(k-(n-1)/2))*t+rng.random()) % 1)-1 for k in range(n))/n
def env(d, a, r): t = tt(d); return np.minimum(1, t/a)*np.minimum(1, np.maximum(0, (d-t)/r))

mus = np.zeros((N, 2)); dr = np.zeros((N, 2)); bass = np.zeros((N, 2)); rev = np.zeros((N, 2))
kick = load(f'{D}/kick_punch.wav')*1.; clap = load(f'{D}/clap_group.wav'); hat = load(f'{D}/hat_closed.wav'); oh = load(f'{D}/hat_open.wav')[:int(.22*SR)]; oh = oh*np.linspace(1, 0, len(oh))[:, None]**1.5; crash = load(f'{D}/crash_dark.wav')
# grosse caisse renforcée d'un sinus grave
t = tt(.34); sub = np.sin(2*np.pi*(46*t+(120/28)*(1-np.exp(-28*t))))*np.exp(-t*9); kk = np.zeros((int(.5*SR), 2)); put(kk, st(sub), 0, .9); put(kk, kick/np.abs(kick).max(), -.012, .55)
def pluck(m, d=.42, cut=3200, g=1.):
    t = tt(d); x = saw(hz(m), d, 2, .006)*.5+np.sin(2*np.pi*hz(m)*t)*.6+.25*np.sin(4*np.pi*hz(m)*t)*np.exp(-t*18); x *= np.exp(-t*9)*np.minimum(1, t/.002)*np.minimum(1, (d-t)/.02); return filt(x, cut)*g
def pad(ms, d, cut, a=.25, r=.5):
    out = np.zeros((int(SR*d), 2))
    for m in ms:
        for p in (-.7, .7): out += st(saw(hz(m), d, 3, .005), p)
    return filt(out*env(d, a, r)[:, None], cut)/len(ms)
CH = {0: ([62, 65, 69, 76], 26), 1: ([58, 62, 65, 72], 34), 2: ([57, 60, 65, 72], 29), 3: ([60, 64, 67, 74], 24)}   # Dm9 Sib F Do
bars = [(3, 0, 2), (5, 1, 2), (7, 2, 2), (9, 3, 1), (10, 0, 2), (12, 3, .5), (12.5, 1, 1), (13.5, 3, 1)]   # début, accord, durée
kicks = []
def inbreak(t): return 6.5 <= t < 7.5 or 9.95 <= t < 10.5 or 12 <= t < 12.5
END = 14.5
for b0, c, d0 in bars:
    ms, r = CH[c]
    put(mus, pad(ms, d0+.1, 1900 if b0 < 12.5 else 1500, .02, .12), b0, .30)
    for k in range(int(d0*2)):
        t0 = b0+k*.5
        if t0 < END and not inbreak(t0): kicks.append(t0); put(dr, kk, t0, .74)
        if k % 2 and t0 < END and not inbreak(t0): put(dr, clap/np.abs(clap).max(), t0-.022, .20 if t0 < 12.5 else .15)
        if t0 < END and not inbreak(t0+.25): put(dr, oh/np.abs(oh).max(), t0+.25-.006, .13)
    for k in range(int(d0*8)):
        t0 = b0+k*.125
        if t0 >= END: continue
        if not inbreak(t0) and k % 4: put(dr, st(hat[:int(.09*SR), 0]/np.abs(hat).max()*np.linspace(1, 0, int(.09*SR)), .35*(-1)**k), t0, .055+.03*(k % 2))
        m = (ms+[ms[0]+12, ms[1]+12])[[0, 2, 3, 4, 2, 5, 3, 1][k % 8]]+12
        x = st(pluck(m, .4, 2600+1500*np.sin(t0*1.3)), .5*np.sin(k*2.4)); put(mus, x, t0, .15 if not inbreak(t0) else .08); put(rev, x, t0, .12)
        if not inbreak(t0) and k % 4 != 0:
            d = .118; f = hz(r+12); x = np.tanh(2.2*filt(saw(f, d, 2, .004)*env(d, .004, .03), 520))*.5+np.sin(2*np.pi*f*tt(d))*env(d, .004, .03)*.6; put(bass, st(x), t0, .30)
# intro : nappe sourde, étoiles en notes montantes, montée
put(mus, pad([38, 50, 57], 3.0, 420, .3, .1), 0, .55); put(mus, pad([62, 69, 76], 1.5, 900, 1.2, .08), 1.45, .30)
for i, m in enumerate([74, 77, 81, 84, 86]): x = st(pluck(m, 1.0, 5200), (i-2)*.28); put(mus, x, .25*(i+1), .34); put(rev, x, .25*(i+1), .45)
for i in range(10): t0 = 1.5+i*.125; put(dr, st(hat[:int(.05*SR), 0]/np.abs(hat).max()*np.linspace(1, 0, int(.05*SR)), .3*(-1)**i), t0, (.03+.012*i))
for i, m in enumerate([74, 77, 81, 84, 86]): x = st(pluck(m, .9, 5200), (i-2)*.2); t0 = f2s([255, 259, 262, 266, 270][i]); put(mus, x, t0, .26); put(rev, x, t0, .35)
put(mus, pad([50, 57, 62, 66, 69, 76], 1.5, 1500, .02, 1.3), 14.5, .55); put(bass, st(np.sin(2*np.pi*hz(26+12)*tt(1.4))*env(1.4, .01, 1.2)), 14.5, .32)   # accord final en majeur
# pompage sous la grosse caisse
g = np.ones(N)
for k in kicks: i = int(k*SR); e = 1-.62*np.exp(-np.arange(int(.3*SR))/SR/.085); n = min(len(e), N-i); g[i:i+n] = np.minimum(g[i:i+n], e[:n])
mus *= (.35+.65*g)[:, None]; bass *= g[:, None]
def automate(x, t0, t1, fc):
    a, b = int(t0*SR), int(t1*SR); y = filt(x, fc); w = np.zeros(N); w[a:b] = 1; k = int(.04*SR); w = np.convolve(w, np.ones(k)/k, 'same')[:, None]; return x*(1-w)+y*w
mus = automate(mus, 6.5, 7.48, 620); mus = automate(mus, 12, 12.47, 700)
# réverbe : bruit décroissant
n = int(1.9*SR); ir = rng.standard_normal((n, 2))*np.exp(-np.arange(n)/SR/.42)[:, None]; ir = filt(filt(ir, 6500), 300, 'high'); ir /= np.sqrt((ir**2).sum(0)); from scipy.signal import fftconvolve
wet = np.stack([fftconvolve(rev[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
music = mus+bass+dr+wet*.55

# ---------- bruitages : (son, image du pic, niveau dB, panoramique, options)
SFX = [('toggle/on', 0, -13, 0, {}),
 *[('pro_tap/glass', 7.5*(i+1), -9-i*.3, (i-2)*.25, {'--seed': i+1}) for i in range(5)],
 ('pro_click/snap', 3, -15, 0, {}), ('pro_click/snap', 15, -14, 0, {}), ('whoosh_fast/tight', 45, -9, 0, {}),
 ('pro_click/mouse', 49, -12, 0, {}), ('pro_click/mouse', 60, -11, 0, {}), ('swish/blade', 67, -11, .3, {}),
 ('riser/rush', 88, -9, 0, {'--dur': 1.3}), ('reverse_swell/cymbal', 88, -13, 0, {}),
 ('impact/punch', 90, -3.5, 0, {}), ('sub_drop/punch', 90, -6, 0, {}), ('whoosh_fast/whip', 91, -11, 0, {}), ('toggle/latch', 99, -11, 0, {}), ('swish/zing', 94, -17, .2, {}),
 ('pro_pop/thup', 118, -11, -.2, {}), ('pro_pop/tink', 124, -11, .2, {}), ('whoosh_fast/tight', 148, -8, 0, {}),
 *[x for i, (f, p) in enumerate(((150, -.3), (165, .3), (180, 0))) for x in (('shutter/snap', f, -9, p, {'--seed': i+1}), ('cut_hit/punch', f, -11, 0, {}))],
 ('swish/flick', 163, -14, .4, {}), ('swish/flick', 178, -14, -.4, {}), ('whoosh_fast/tight', 194, -9, 0, {}), ('pro_click/soft', 200, -13, 0, {}), ('swipe/velvet', 212, -12, .3, {}),
 ('tap/glass', 225, -4, 0, {}), ('pro_notify/ding_1930', 227, -10, 0, {}), ('sub_drop/808', 225, -13, 0, {}), ('shimmer/m3', 230, -21, 0, {}), ('swipe/glide', 240, -12, 0, {}), ('pro_click/soft', 248, -14, 0, {}),
 *[('pro_pop/bloop', f, -10, (i-2)*.15, {'--pitch': n}) for i, (f, n) in enumerate(zip((255, 259, 262, 266, 270), ('D5', 'F5', 'A5', 'C6', 'D6')))],
 ('pro_click/mouse', 276, -6, 0, {}), ('notify/mid_tine', 283, -9, 0, {'--pitch': 'D6'}), ('whoosh_big/thump_airy', 298, -8, 0, {}),
 ('impact/punch', 300, -6.5, -.15, {}), ('cut_hit/sub', 307.5, -6, 0, {}), ('impact/punch', 315, -5, .1, {'--seed': 3}), ('toggle/latch', 300, -12, -.3, {}), ('toggle/latch', 307.5, -12, 0, {}), ('toggle/latch', 315, -11, .3, {}),
 ('pro_click/snap', 322.5, -9, -.2, {'--seed': 2}), ('pro_click/snap', 330, -9, 0, {'--seed': 3}), ('pro_click/snap', 337.5, -8, .2, {'--seed': 4}), ('swish/zing', 345, -16, 0, {}),
 ('riser/snatch', 373, -11, 0, {}), ('whoosh_big/reverse', 372, -12, 0, {}),
 ('impact/punch', 375, -6, 0, {'--seed': 5}), ('shimmer/m0', 384, -18, 0, {}), ('pro_pop/thup', 392, -11, -.1, {}), ('pro_pop_in/round', 400, -8, 0, {}), ('pro_pop/tink', 408, -12, .1, {}), ('click/snap', 432, -8, 0, {}), ('notify/mid_tine', 435, -14, 0, {'--pitch': 'A5'})]
fx = np.zeros((N, 2)); cache = {}
for s, f, db, p, o in SFX:
    key = s.replace('/', '_')+''.join(f'{k}{v}' for k, v in o.items())
    path = f'{D}/{key}.wav'
    if not os.path.exists(path): subprocess.run(['earshot', 'sfx', 'render', s, '-o', path, *[str(z) for kv in o.items() for z in kv]], check=True, capture_output=True)
    x = load(path); x = x/np.abs(x).max(); pk = int(np.argmax(np.abs(filt(x.mean(1)**2, 30)))) if 'whoosh' in s or 'sw' in s or 'riser' in s else int(np.argmax(np.abs(x.mean(1)) > .5))
    n0 = min(len(x), 480); x[-n0:] *= np.linspace(1, 0, n0)[:, None]; put(fx, st(x, p), f2s(f)-pk/SR, 10**(db/20))
music[int(2.89*SR):int(2.99*SR)] *= .12   # souffle avant le drop
ar = np.interp(np.arange(N)/SR, [0, 1.4, 2.9, 3.0, 6.45, 6.55, 7.45, 7.5, 16], [.50, .55, .8, 1, 1, .72, .72, 1, 1])[:, None]; mix = music*ar*.60+fx*.78
fade = np.ones(N); k = int(.8*SR); fade[-k:] = np.linspace(1, 0, k)**1.5; mix *= fade[:, None]; mix = filt(mix, 28, 'high')
sf.write(OUT.replace('.wav', '_brut.wav'), mix, SR, subtype='FLOAT')
af = 'acompressor=threshold=-14dB:ratio=2:attack=12:release=140,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=summary'
def ff(a, o): return subprocess.run(['ffmpeg', '-v', 'info', '-y', '-i', OUT.replace('.wav', '_brut.wav'), '-af', a, '-ar', '48000', *o], capture_output=True, text=True).stderr
import pyloudnorm as pl
m = pl.Meter(SR); y = mix.copy()
for _ in range(4):   # niveau -14 LUFS avec limiteur doux
    y = y*10**((-14-m.integrated_loudness(y))/20); a = np.abs(y).max(1); lim = .80; g = np.minimum(1, lim/np.maximum(a, 1e-9)); w = int(.004*SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = uniform_filter1d(minimum_filter1d(g, 2*w+1), 2*w+1); y = y*g[:, None]
sf.write(OUT, np.clip(y, -.82, .82), SR, subtype='PCM_24'); print('LUFS', m.integrated_loudness(y), 'pic', 20*np.log10(np.abs(y).max()))
