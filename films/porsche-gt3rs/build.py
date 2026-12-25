# generates gt3rs/index.html
SH=[('s01',0,4),('s02',4,4),('s04',8,4),('s03',12,4),('s05',16,6),('s06',22,4),('s08',26,6),('s12',32,4),('s13',36,4),('s09',40,6),('s07',46,4),('s10',50,6),('s11',56,10)]
v='\n'.join(f'      <video id="v-{s}" class="clip shot" data-start="{a}" data-duration="{d}" data-track-index="0" src="assets/video/{s}.mp4" muted playsinline></video>' for s,a,d in SH)
def ln(t,c=''): return f'<span class="mask"><span class="ln {c}">{t}</span></span>'
LOGO='<svg viewBox="30 4 80 32" aria-hidden="true"><path d="M70 20C60 8 40 8 40 20s20 12 30 0 30-12 30 0-20 12-30 0" fill="none" stroke="#62e6e6" stroke-width="3" stroke-linecap="round"/></svg><span>Limitless7.5</span>'
ticks=''.join(f'<i class="{"red" if k>=85 else ""}{" big" if k%10==0 else ""}" style="left:{k/90*100:.3f}%"></i>' for k in range(0,91,2 if False else 1) if k%5==0 or True)
nums=''.join(f'<b style="left:{k/9*100:.3f}%">{k}</b>' for k in range(0,10))
html=f'''<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <title>Porsche 911 GT3 RS — film de présentation</title>
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Archivo"; src: url("assets/fonts/archivo.woff2") format("woff2"); font-weight: 100 900; font-stretch: 62% 125%; }}
      @font-face {{ font-family: "Great Vibes"; src: url("assets/fonts/great-vibes.woff2") format("woff2"); }}
      :root {{ --ground: #000; --ink: #eef6f6; --soft: #a9bcbe; --accent: #62e6e6; --red: #ff3b2f; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: var(--ground); }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: var(--ground); color: var(--ink); font-family: "Archivo", sans-serif; font-stretch: 125%; font-variant-numeric: tabular-nums; }}
      .shot {{ position: absolute; left: 0; top: 138px; width: 1920px; height: 804px; object-fit: cover; }}
      #hero-title {{ z-index: 2; }}
      #v-cut {{ z-index: 3; }}
      .txt {{ position: absolute; z-index: 4; }}
      .mask {{ display: block; overflow: hidden; padding: 0.06em 0 0.16em; margin-bottom: -0.1em; }}
      .ln {{ display: block; white-space: nowrap; will-change: transform; }}
      .row {{ display: flex; gap: 0.32em; }}
      .phrase {{ font-size: 84px; font-weight: 640; line-height: 1.08; letter-spacing: -0.022em; }}
      .stat .n {{ font-size: 236px; font-weight: 760; line-height: 0.92; letter-spacing: -0.045em; white-space: nowrap; }}
      .stat .u {{ font-size: 72px; font-weight: 560; letter-spacing: -0.01em; margin-left: 0.28em; }}
      .stat .l {{ font-size: 38px; font-weight: 480; color: var(--ink); letter-spacing: -0.005em; line-height: 1.3; margin-top: 14px; }}
      .scrim {{ position: absolute; z-index: 1; left: 0; top: 480px; width: 1920px; height: 462px; background: linear-gradient(0deg, rgba(0,0,0,.82), rgba(0,0,0,0)); }}
      #hero-title {{ position: absolute; left: 0; top: 0; width: 1920px; height: 942px; overflow: hidden; }}
      #hero-title .big {{ position: absolute; left: 96px; top: 72px; font-size: 384px; font-weight: 860; line-height: .9; letter-spacing: -0.05em; white-space: nowrap; }}
      #hero-title .small {{ position: absolute; left: 118px; top: 38px; font-size: 48px; font-weight: 560; }}
      #tach {{ left: 120px; top: 806px; width: 1680px; height: 84px; }}
      #tach .bar {{ position: absolute; left: 0; top: 0; width: 100%; height: 5px; background: var(--accent); transform-origin: 0 50%; }}
      #tach i {{ position: absolute; top: 16px; width: 2px; height: 14px; background: rgba(238,246,246,.45); }}
      #tach i.big {{ height: 26px; background: var(--ink); }}
      #tach i.red {{ background: var(--red); }}
      #tach b {{ position: absolute; top: 50px; font-size: 28px; font-weight: 560; transform: translateX(-50%); }}
      .logo {{ display: flex; align-items: center; gap: 12px; font-family: "Great Vibes", cursive; font-stretch: 100%; color: #e6f7f8; }}
      .logo svg {{ width: 58px; height: 24px; overflow: visible; }}
      .logo span {{ font-size: 34px; line-height: 1; white-space: nowrap; }}
      #bug {{ right: 120px; bottom: 50px; }}
      #end-logo {{ left: 0; right: 0; bottom: 214px; justify-content: center; gap: 18px; }}
      #end-logo svg {{ width: 92px; height: 38px; }}
      #end-logo span {{ font-size: 54px; }}
      #end-title {{ left: 0; right: 0; top: 206px; text-align: center; font-size: 168px; font-weight: 800; letter-spacing: -0.045em; line-height: 1; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="66" data-width="1920" data-height="1080">
{v}
      <video id="v-cut" class="clip shot" data-start="16" data-duration="6" data-track-index="2" src="assets/video/s05cut.webm" muted playsinline></video>

      <div id="t01" class="clip txt phrase" data-start="0" data-duration="4" data-track-index="4" style="left:120px;top:776px">{ln('Pas de turbo.')}</div>
      <div id="t02" class="clip txt phrase" data-start="4" data-duration="4" data-track-index="4" style="left:120px;top:176px">{ln('Pas de compromis.')}</div>
      <div id="t04" class="clip txt phrase" data-start="8" data-duration="4" data-track-index="4" style="left:120px;top:706px">{ln('Six cylindres à plat.')}<div class="row">{ln('Atmosphérique.')}{ln('Quatre litres.')}</div></div>
      <div id="s03" class="clip scrim" data-start="12" data-duration="4" data-track-index="3"></div>
      <div id="s07" class="clip scrim" data-start="46" data-duration="4" data-track-index="3"></div>
      <div id="t03" class="clip txt stat" data-start="12" data-duration="4" data-track-index="4" style="left:120px;top:592px"><div class="n" style="font-size:200px"><span id="c-rpm">0</span><span class="u">tr/min</span></div></div>
      <div id="tach" class="clip txt" data-start="12" data-duration="4" data-track-index="5"><div class="bar"></div>{ticks}{nums}</div>

      <div id="hero-title" class="clip" data-start="16" data-duration="6" data-track-index="1"><div class="small" data-layout-allow-occlusion>Porsche 911</div><div class="big" data-layout-allow-occlusion>GT3 RS</div></div>

      <div id="t06" class="clip txt stat" data-start="22" data-duration="4" data-track-index="4" style="right:120px;top:590px;text-align:right"><div class="n"><span id="c-ch">0</span><span class="u">ch</span></div><div class="l">aux roues arrière</div></div>
      <div id="t08" class="clip txt stat" data-start="26" data-duration="6" data-track-index="4" style="left:120px;top:650px"><div class="n" style="font-size:184px"><span id="c-kmh">0</span></div><div class="l">km/h</div></div>
      <div id="t08b" class="clip txt stat" data-start="26" data-duration="6" data-track-index="5" style="right:120px;top:650px;text-align:right"><div class="n" style="font-size:184px"><span id="c-sec">0,0</span><span class="u" style="font-size:64px">s</span></div><div class="l">de 0 à 100 km/h</div></div>
      <div id="t12a" class="clip txt phrase" data-start="32" data-duration="4" data-track-index="4" style="left:120px;top:686px">{ln('Du carbone.')}{ln('Du magnésium.')}</div>
      <div id="t13" class="clip txt stat" data-start="36" data-duration="4" data-track-index="4" style="left:120px;top:176px"><div class="n"><span id="c-kg">1&#8239;430</span><span class="u">kg</span></div><div class="l">avec le Pack Weissach</div></div>
      <div id="t09" class="clip txt phrase" data-start="40" data-duration="6" data-track-index="4" style="left:120px;top:838px;font-size:66px"><div class="row">{ln('L’air devient une force.')}{ln('Il la plaque au sol.')}</div></div>
      <div id="t07" class="clip txt phrase" data-start="46" data-duration="4" data-track-index="4" style="right:120px;top:686px;text-align:right">{ln('Freiner plus tard.')}{ln('Tourner plus fort.')}</div>
      <div id="t10" class="clip txt stat" data-start="50" data-duration="6" data-track-index="4" style="left:120px;top:166px;color:#04100f"><div class="l" style="color:#04100f;font-weight:600">Nürburgring, boucle nord</div><div class="n" style="font-size:176px"><span id="c-lap">0:00,0</span></div></div>
      <div id="t11" class="clip txt phrase" data-start="56" data-duration="4" data-track-index="4" style="left:0;right:0;top:164px;text-align:center">{ln('Née pour la piste.')}{ln('Autorisée sur la route.')}</div>
      <div id="end-title" class="clip txt" data-start="60" data-duration="6" data-track-index="4">{ln('911 GT3 RS')}</div>
      <div id="end-logo" class="clip txt logo" data-start="60" data-duration="6" data-track-index="5">{LOGO}</div>
      <div id="bug" class="clip txt logo" data-start="0" data-duration="60" data-track-index="6">{LOGO}</div>

      <audio id="mix" class="clip" data-start="0" data-duration="66" data-track-index="10" data-volume="1" src="assets/audio/mix.wav"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const rise = (sel, at, d = 0.7) => tl.fromTo(sel, {{ yPercent: 112 }}, {{ yPercent: 0, duration: d, ease: "expo.out" }}, at);
      const lines = (id, ats) => document.querySelectorAll(id + " .ln").forEach((el, i) => rise(el, ats[i]));
      const NB = "\\u202f";
      const fr = (n) => String(Math.round(n)).replace(/\\B(?=(\\d{{3}})+$)/g, NB);
      // counter: value is a pure function of the timeline position, so any frame can be sought
      const count = (id, from, to, at, d, ease, fmt) => {{
        // written through a setter, so seeking never depends on callbacks
        const el = document.querySelector(id); let cur = from;
        const o = {{ get v() {{ return cur; }}, set v(x) {{ cur = x; el.textContent = fmt(x); }} }};
        o.v = from;
        tl.fromTo(o, {{ v: from }}, {{ v: to, duration: d, ease }}, at);
      }};
      const show = (sel, at, d = 0.35) => tl.fromTo(sel, {{ opacity: 0 }}, {{ opacity: 1, duration: d, ease: "power2.out" }}, at);
/*CUES*/
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
cues=open('cues.js').read()
open('gt3rs/index.html','w').write(html.replace('/*CUES*/',cues))
