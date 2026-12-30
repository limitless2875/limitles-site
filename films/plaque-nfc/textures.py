"""Fabrique les textures : la face de la plaque et l'écran du téléphone (séquence)."""
import segno, sys, math, json, pathlib
H = pathlib.Path(__file__).parent
qr = segno.make('https://limitles.fr', error='q', micro=False)
m = [list(r) for r in qr.matrix]; n = len(m)
def finder(x, y): return (x < 7 and y < 7) or (x >= n-7 and y < 7) or (x < 7 and y >= n-7)
dots = ''.join(f'<circle cx="{x+.5}" cy="{y+.5}" r=".46"/>' for y in range(n) for x in range(n) if m[y][x] and not finder(x, y))
eyes = ''.join(f'<rect x="{x+.5}" y="{y+.5}" width="6" height="6" rx="1.7" fill="none" stroke="#0b0f12" stroke-width="1"/><rect x="{x+2}" y="{y+2}" width="3" height="3" rx=".8"/>' for x, y in ((0, 0), (n-7, 0), (0, n-7)))
QR = f'<svg viewBox="0 0 {n} {n}" fill="#0b0f12">{dots}{eyes}</svg>'
STAR = 'M50 4 L63.6 34.9 L97 38.4 L72 60.8 L79.2 93.8 L50 76.8 L20.8 93.8 L28 60.8 L3 38.4 L36.4 34.9Z'
faces = ''.join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url('fonts/{p}')}}" for f, w, p in (
 ('Outfit', 500, 'Outfit-500.ttf'), ('SG', 500, 'SpaceGrotesk-500.ttf'), ('SG', 700, 'SpaceGrotesk-700.ttf'), ('GV', 400, 'GreatVibes-400.ttf'), ('Inter', 500, 'Inter-500.ttf'), ('Inter', 600, 'Inter-600.ttf')))
G = '<span style="color:#4285F4">G</span><span style="color:#EA4335">o</span><span style="color:#FBBC05">o</span><span style="color:#4285F4">g</span><span style="color:#34A853">l</span><span style="color:#EA4335">e</span>'
stars = lambda c='#F9AB00', s=1: ''.join(f'<svg viewBox="0 0 100 100"><path d="{STAR}" fill="{c}" stroke="{c}" stroke-width="5" stroke-linejoin="round"/></svg>' for _ in range(5))
nfc = '''<svg viewBox="0 0 300 300" fill="none" stroke="#0b0f12" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">
<path d="M52 118a48 48 0 0 1 0 64M84 92a86 86 0 0 1 0 116M116 66a124 124 0 0 1 0 168"/>
<g transform="rotate(14 212 150)"><rect x="166" y="60" width="96" height="180" rx="18"/><path d="M200 82h28"/></g></svg>'''
(H/'face.html').write_text(f'''<!doctype html><meta charset=utf8><style>{faces}
*{{margin:0;box-sizing:border-box}}body{{width:2048px;height:2048px;background:#fbfcfd;position:relative;color:#0b0f12;font-family:SG}}
.a{{position:absolute}}.c{{left:0;width:100%;text-align:center}}</style>
<div class="a c" style="top:170px;font:500 132px SG;letter-spacing:-3px">Votre avis nous intéresse</div>
<div class="a c" style="top:330px;font:500 410px/1.1 Outfit;letter-spacing:-17px">{G}</div>
<div class="a c" style="top:850px;display:flex;justify-content:center;gap:28px"><style>.s svg{{width:150px;height:150px}}</style><span class=s style="display:flex;gap:28px">{stars()}</span></div>
<div class="a" style="left:215px;top:1130px;width:640px;height:640px">{nfc.replace('<svg','<svg width=640 height=640')}</div>
<div class="a" style="left:1095px;top:1130px;width:680px;height:680px">{QR.replace('<svg','<svg width=680 height=680')}</div>
<div class="a" style="left:230px;top:1800px;font:500 62px SG;color:#0b0f12"><span style="font:400 100px GV">Limitless7.5</span>&nbsp; limitles.fr</div>''')
CHK='<svg viewBox="0 0 100 100" width=300 height=300 fill=none stroke-width=8 stroke-linecap=round stroke-linejoin=round><circle cx=50 cy=50 r=42 stroke="#1a9fae" pathLength=1 id=ck1 stroke-dasharray=1 /><path d="M31 52l13 13 26-29" stroke="#1a9fae" pathLength=1 id=ck2 stroke-dasharray=1 /></svg>'
# écran : f = images depuis le contact NFC (peut être négatif)
(H/'ecran.html').write_text(f'''<!doctype html><meta charset=utf8><style>{faces}
*{{margin:0;box-sizing:border-box}}body{{width:900px;height:1900px;background:#02070a;position:relative;font-family:SG;overflow:hidden;color:#0b0f12}}
.a{{position:absolute}}.c{{left:0;width:100%;text-align:center}}
#lock{{inset:0;background:radial-gradient(900px 900px at 50% 105%,#1a7f8c,transparent 70%),radial-gradient(700px 700px at 0 0,#0c3b42,transparent 70%),#03080b;color:#e6f7f8}}
#ban{{left:40px;right:40px;top:60px;height:230px;border-radius:56px;background:#f4fefe;box-shadow:0 20px 60px #0008;padding:44px 48px;display:flex;gap:36px;align-items:center;color:#0b0f12}}
#page{{inset:0;background:#fbfcfd}}#st{{top:880px;display:flex;justify-content:center;gap:20px}}#st div{{width:128px;height:128px;position:relative}}#st svg{{position:absolute;inset:0}}
#btn{{left:90px;right:90px;top:1330px;height:180px;border-radius:90px;background:linear-gradient(180deg,#8ff0ee,#3fcad3);display:grid;place-items:center;font:700 68px SG;color:#02262a}}
#ok{{inset:0;background:#fbfcfd;}}</style>
<div id=lock class=a><div class="a c" style="top:330px;font:500 250px/1 SG">19:30</div><div class="a c" style="top:600px;font:500 52px Inter;opacity:.8">Approchez de la plaque</div></div>
<div id=page class=a><div class="a c" style="top:210px;font:500 220px Outfit;letter-spacing:-9px">{G}</div>
<div class="a c" style="top:590px;font:700 92px/1.1 SG;letter-spacing:-2px">Votre avis compte</div>
<div id=st class="a c">{''.join(f'<div><svg viewBox="0 0 100 100"><path d="{STAR}" fill="#dfe5e8"/></svg><svg class=on viewBox="0 0 100 100"><path d="{STAR}" fill="#F9AB00" stroke="#F9AB00" stroke-width=5 stroke-linejoin=round /></svg></div>' for _ in range(5))}</div>
<div id=btn class=a>Publier</div></div>
<div id=ok class=a><div class="a c" style="top:560px">{CHK}</div><div class="a c" style="top:930px;font:700 170px SG;letter-spacing:-5px" id=mer>Merci !</div></div>
<div id=ban class=a><span style="font:500 130px Outfit;color:#4285F4;width:130px;text-align:center">G</span><span><b style="font:700 56px SG;display:block">Avis Google</b><span style="font:500 44px Inter;color:#51636a">Toucher pour ouvrir</span></span></div>
<script>
const $=i=>document.getElementById(i),c=(x)=>Math.max(0,Math.min(1,x)),eo=x=>1-Math.pow(1-c(x),4),bk=x=>{{x=c(x);return x<=0?0:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2)}};
window.set=f=>{{
 $('ban').style.transform=`translateY(${{-340*(1-eo((f-1)/8))-400*eo((f-16)/6)}}px)`;
 const p=eo((f-14)/9);$('page').style.transform=`translateY(${{1900*(1-p)}}px)`;$('page').style.borderRadius=80*(1-p)+'px';
 [...document.querySelectorAll('.on')].forEach((e,i)=>{{const k=bk((f-STARS[i])/7);e.style.transform=`scale(${{k}})`}});
 const b=Math.max(0,1-Math.abs(f-PUB)/4);$('btn').style.transform=`scale(${{1-.07*b}})`;$('btn').style.filter=`brightness(${{1-.15*b}})`;
 const o=eo((f-PUB-4)/8);$('ok').style.clipPath=`circle(${{o*2000}}px at 450px 1420px)`;
 $('ck1').style.strokeDashoffset=1-eo((f-PUB-6)/9);$('ck2').style.strokeDashoffset=1-eo((f-PUB-11)/7);$('mer').style.transform=`scale(${{.6+.4*bk((f-PUB-8)/9)}})`;$('mer').style.opacity=c((f-PUB-8)/3);
}};const STARS=[30,34,37,41,45],PUB=51;
</script>''')
