# generates gt3rs/index.html for the road film
import re
from edl import CUT,D
src=open('build.py').read()
head=src[src.index("html=f'''")+9:src.index("  <body>")].replace('{{','{').replace('}}','}')
extra='''      .phrase { left: 120px; top: 942px; height: 138px; display: flex; align-items: center; gap: 0.26em; white-space: nowrap; font-size: 62px; font-weight: 700; letter-spacing: -0.025em; }
      .stat { text-shadow: 0 2px 30px rgba(0,0,0,.45); }
      .stat .n { font-size: 220px; }
      .stat .l { font-size: 42px; font-weight: 600; }
      .stat.bar { left: 120px; top: 950px; display: flex; align-items: baseline; gap: 44px; white-space: nowrap; }
      .stat.bar .n { line-height: 1; } .stat.bar .l { margin: 0; font-size: 44px; } .stat.bar .u { font-size: 48px; }
      .scrim { top: 560px; height: 382px; background: linear-gradient(0deg, rgba(0,0,0,.72), rgba(0,0,0,0)); }
      #hero-title { height: 942px; }
      #hero-title .big { left: 0; width: 1920px; text-align: center; top: 278px; font-size: 330px; color: #f4f6f8; text-shadow: 0 0 60px rgba(0,0,0,.35); }
      #hero-title .small { left: 0; width: 1920px; text-align: center; top: 206px; font-size: 52px; font-weight: 680; color: #f4f6f8; }
      #v-cut { z-index: 3; }
      #bug { filter: drop-shadow(0 1px 6px rgba(0,0,0,.5)); bottom: 44px; }
'''
head=head.replace('    </style>',extra+'    </style>')
def ln(t): return f'<span class="mask"><span class="ln">{t}</span></span>'
LOGO=re.search(r"LOGO='(.*)'\n",src).group(1)
T={n:(a/24,(b-a)/24) for n,a,b,_ in CUT}
f=lambda x:f'{x:.4f}'.rstrip('0').rstrip('.')
v='\n'.join(f'      <video id="v-{n}" class="clip shot" data-start="{f(a)}" data-duration="{f(d)}" data-track-index="0" src="assets/video/{n}.mp4" muted playsinline></video>' for n,(a,d) in T.items())
H=[];J=[];k=0
def scrim(a,b):
    global k;k+=1;H.append(f'      <div id="sc{k}" class="clip scrim" data-start="{f(a)}" data-duration="{f(b-a)}" data-track-index="3"></div>')
def phrase(id,a,b,lines,size=62):
    H.append(f'      <div id="{id}" class="clip txt phrase" data-start="{f(a)}" data-duration="{f(b-a)}" data-track-index="4">'+''.join(ln(x) for x,_ in lines)+'</div>')
    J.append(f'lines("#{id}", {[y for _,y in lines]});');J.append(f'tl.to("#{id}", {{ opacity: 0, x: -40, duration: 0.16, ease: "power2.in" }}, {b-.17:.3f});')
def stat(id,a,b,num,unit,label,js,pos='left:120px;top:596px',size=220):
    big=False
    if not big: pos,size='',112
    H.append(f'      <div id="{id}" class="clip txt stat{"" if big else " bar"}" data-start="{f(a)}" data-duration="{f(b-a)}" data-track-index="4" style="{pos}"><div class="n" style="font-size:{size}px"><span id="n-{id}">{num}</span><span class="u">{unit}</span></div><div class="l">{label}</div></div>')
    if big: scrim(a,b)
    J.append(js);J.append(f'tl.to("#{id}", {{ opacity: 0, x: -40, duration: 0.16, ease: "power2.in" }}, {b-.17:.3f});')
e=lambda n:sum(T[n]);s=lambda n:T[n][0]
phrase('p01',.45,3.3,[('Regardez-la bien.',.42)])
phrase('p02',3.3,4.0,[('Déjà loin.',3.35)])
H.append(f'      <div id="hero-title" class="clip" data-start="{f(s("a02"))}" data-duration="{f(T["a02"][1])}" data-track-index="1"><div class="small" data-layout-allow-occlusion>Porsche 911</div><div class="big" data-layout-allow-occlusion>GT3 RS</div></div>')
H.append(f'      <video id="v-cut" class="clip shot" data-start="{f(s("a02"))}" data-duration="{f(T["a02"][1])}" data-track-index="2" src="assets/video/a02cut.webm" muted playsinline></video>')
J.append(f'tl.fromTo("#hero-title .big", {{ scale: 1.35, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.7, ease: "expo.out" }}, {s("a02")+.12:.3f});')
J.append(f'show("#hero-title .small", {s("a02")+.35:.3f}, 0.3);');J.append(f'tl.to("#hero-title", {{ x: 1500, opacity: 0, duration: 0.2, ease: "power3.in" }}, {e("a02")-.22:.3f});')
phrase('p03',s('a03')+.9,e('a03'),[('Née sur circuit.',10.55)])
phrase('p04',s('a04'),e('a04'),[('Lâchée sur la route.',11.75)])
phrase('p05',s('a05')+.3,e('a05'),[('Flat-six',14.9),('atmosphérique.',15.35)])
stat('q06',s('a06'),e('a06'),'4,0','litres','Pas de turbo','show("#q06 .n", 16.85, 0.12);show("#q06 .l", 17.25, 0.25);')
stat('q07',s('a07'),e('a07'),'0','ch','470&#8239;Nm',f'show("#q07", 18.43, 0.12);count("#n-q07", 0, 520, 18.42, 1.0, "expo.out", fr);show("#q07 .l", 19.38, 0.2);')
phrase('p08',20.95,s('a08')+1.95,[('Boîte PDK,',20.98),('7 rapports.',21.9)])
stat('q09',s('a09'),e('a09'),'0,0','s','De 0 à 100 km/h','count("#n-q09", 0, 3.2, 27.4, 1.45, "none", (v) => v.toFixed(1).replace(".", ","));')
stat('q10',s('a10'),e('a10'),'0,0','s','De 0 à 200 km/h','count("#n-q10", 0, 10.6, 29.65, 1.4, "none", (v) => v.toFixed(1).replace(".", ","));')
stat('q11',s('a11'),e('a11')+.0,'0','km/h','En pointe','count("#n-q11", 100, 312, 31.62, 1.0, "power2.out", fr);')
phrase('p12',s('a12')+.02,36.0,[('En montagne,',33.68),('elle attaque.',35.24)])
phrase('p13',36.02,e('a13'),[('Freiner tard.',36.05)])
phrase('p14',s('a14'),e('a14'),[('Plonger à la corde.',37.25)])
phrase('p15',s('a15'),e('a15'),[('Ressortir',38.5),('comme une balle.',39.0)])
phrase('p16',40.5,42.35,[('La nuit tombe.',40.75)])
phrase('p17',42.45,e('a17'),[('Elle ne ralentit pas.',42.6)])
phrase('p19',s('a19')+.2,e('a19'),[('L’aileron',46.65),('n’est pas là pour faire joli.',47.2)])
phrase('p20',s('a20'),e('a20'),[('Plus vite.',48.9),('Plus collée au sol.',49.85)])
phrase('p21',s('a21'),e('a21'),[('Du carbone partout.',51.0)])
stat('q22',s('a22'),e('a23'),'1&#8239;430','kg','Avec le Pack Weissach','show("#q22 .n", 52.8, 0.15);count("#n-q22", 1200, 1430, 52.8, 0.9, "expo.out", fr);show("#q22 .l", 54.3, 0.25);')
stat('q24',s('a24'),e('a26'),'0:00,0','','Nürburgring, boucle nord','show("#q24 .l", 56.15, 0.25);show("#q24 .n", 57.2, 0.15);count("#n-q24", 0, 4164, 57.2, 3.7, "power1.inOut", (v) => { const d = Math.round(v), m = Math.floor(d / 600), s = Math.floor((d % 600) / 10); return m + ":" + String(s).padStart(2, "0") + "," + (d % 10); });')
phrase('p27',s('a27')+.1,65.6,[('Et le lendemain matin…',64.35)])
phrase('p28',65.6,e('a27'),[('elle va chercher le pain.',65.75)])
A=s('a28');END=D
H.append(f'      <div id="end-title" class="clip txt" data-start="{f(A)}" data-duration="{f(END-A)}" data-track-index="4">{ln("911 GT3 RS")}</div>')
H.append(f'      <div id="end-logo" class="clip txt logo" data-start="{f(A)}" data-duration="{f(END-A)}" data-track-index="5">{LOGO}</div>')
H.append(f'      <div id="bug" class="clip txt logo" data-start="0" data-duration="{f(A)}" data-track-index="6">{LOGO}</div>')
J+=[f'rise("#end-title .ln", 74.35, 0.8);','show("#end-logo", 75.7, 0.5);',f'tl.to("#end-title, #end-logo", {{ opacity: 0, duration: 0.5, ease: "power2.in" }}, {END-.55:.3f});','tl.fromTo("#bug", { opacity: 0 }, { opacity: 0.9, duration: 0.5, ease: "power1.out" }, 0.3);']
js=src[src.index("    <script>\n      window.__timelines"):src.index("</html>")].replace('{{','{').replace('}}','}').replace('\\\\','\\')
body=f'''  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f(D)}" data-width="1920" data-height="1080">
{v}
'''+'\n'.join(H)+f'''
      <audio id="mix" class="clip" data-start="0" data-duration="{f(D)}" data-track-index="10" data-volume="1" src="assets/audio/mix.wav"></audio>
    </div>
'''
open('gt3rs/index.html','w').write(head+body+js.replace('/*CUES*/','\n'.join('      '+x for x in J))+'</html>\n')
