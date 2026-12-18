"""Turn the song analysis in t/events.json into a short story film (film/index.html). Every move comes from a hit:

Act 1 (until the build): a little dot walks home down a night street. Each kick is a hop forward,
      each clap switches on a window, each hi-hat lights a star.
Act 2 (the build, kicks speed up): a staircase appears one step per kick and the dot climbs it.
The drop: the dot leaps, the sky flashes, a skyline rises. Building heights come from the spectrum (bass left, treble right).
Act 3 (after the drop): the dot dances across the rooftops, one roof per kick; each clap is a firework,
      the windows of each building glow with its band of the spectrum, the moon glows with the loudness.
End: "Every move is a beat." and the dot lands as the full stop. Nothing is placed by hand.
"""
import json, os, random
here = os.path.dirname(os.path.abspath(__file__))
ev = json.load(open(os.path.join(here, 't', 'events.json')))
D, DROP = ev['duration'], ev['drop']
END = round(D - 2.6, 2)
K = [h for h in ev['kick'] if h['t'] < END]
C = [h for h in ev['clap'] if h['t'] < END]
H = [h for h in ev['hat'] if h['t'] < END]
# the build = the run of fast kicks (closer than 0.45 s) that leads into the drop
pre = [h['t'] for h in K if h['t'] < DROP]
i = len(pre) - 1
while i > 0 and pre[i] - pre[i - 1] < .45: i -= 1
BUILD = pre[i] - .05
rnd = random.Random(7)                    # fixed seed: same film every run
GROUND, HW = 1250, 40                     # street level, half the hero's width
L = []
def add(code, why): L.append(f'  {code} // {why}')

def hop(t_land, x0, y0, x1, y1, dur, peak, why):
    """jump that lands exactly on the beat; y = the hero's feet"""
    t0 = round(t_land - dur, 3)
    add(f'tl.to("#hero",{{x:{x1 - HW:.0f},duration:{dur:.3f},ease:"none"}},{t0})', why + ' (move)')
    add(f'tl.to("#hero",{{y:{min(y0, y1) - peak - 80:.0f},duration:{dur / 2:.3f},ease:"power3.out"}},{t0})', why + ' (up)')
    add(f'tl.to("#hero",{{y:{y1 - 80:.0f},duration:{dur / 2:.3f},ease:"power3.in"}},{round(t0 + dur / 2, 3)})', why + ' (down)')
    add(f'tl.fromTo("#body",{{scaleX:1.35,scaleY:.65}},{{scaleX:1,scaleY:1,duration:.16,ease:"back.out(4)",immediateRender:false}},{t_land})', why)
    add(f'tl.fromTo("#world",{{scale:1.035}},{{scale:1,duration:.16,ease:"power2.out",immediateRender:false}},{t_land})', why + ' (camera punch)')

# ---- act 1 + 2: street and stairs ----
a1 = [h for h in K if h['t'] < BUILD]
a2 = [h for h in K if BUILD <= h['t'] < DROP]
a3 = [h for h in K if h['t'] >= DROP]
X0, XW = 130, 470                         # walk from x=130 to x=600
SX, SDX, SDY = 600, 52, 92                # stairs: start, step width, step height
x, y, prev = X0, GROUND, 0.0
for i, h in enumerate(a1):
    nx = X0 + (XW - X0) * (i + 1) / len(a1)
    hop(h['t'], x, y, nx, GROUND, min(.26, (h['t'] - prev) * .6), 60 + 50 * h['v'], f'kick {K.index(h) + 1} @ {h["t"]:.2f}s')
    x, prev = nx, h['t']
steps = ''
for j, h in enumerate(a2):
    sx, sy = SX + SDX * j, GROUND - SDY * (j + 1)
    steps += f'<div class="step" id="st{j}" style="left:{sx}px;top:{sy}px;width:{SDX + 2}px;height:{GROUND - sy}px"></div>'
    add(f'tl.fromTo("#st{j}",{{scaleY:0}},{{scaleY:1,duration:.12,ease:"power3.out",immediateRender:false}},{round(h["t"] - .22, 3)})', f'step {j + 1} for kick {K.index(h) + 1}')
    nx = sx + SDX / 2
    hop(h['t'], x, y, nx, sy, min(.2, (h['t'] - prev) * .6), 34, f'kick {K.index(h) + 1} @ {h["t"]:.2f}s')
    x, y, prev = nx, sy, h['t']
TOPX, TOPY = x, y

# houses with windows: claps before the drop switch them on, one by one
pre_c = [h for h in C if h['t'] < DROP]
HOUSES = [(60, 300, 330), (380, 200, 250), (130, 0, 0)][:2]
wins, wi = '', 0
for hx, hw, hh in HOUSES:
    for r in range(4):
        for c in range(3):
            wins += f'<div class="win" id="wn{wi}" style="left:{hx + 40 + c * (hw - 80) / 2 - 18:.0f}px;top:{GROUND - hh + 50 + r * (hh - 90) / 3:.0f}px"></div>'
            wi += 1
order = list(range(wi)); rnd.shuffle(order)
for i, h in enumerate(pre_c):
    add(f'tl.fromTo("#wn{order[i % wi]}",{{opacity:.08,scale:1.6}},{{opacity:1,scale:1,duration:.25,ease:"power2.out",immediateRender:false}},{h["t"]})', f'clap {C.index(h) + 1} @ {h["t"]:.2f}s')
houses = ''.join(f'<div class="house" style="left:{hx}px;top:{GROUND - hh}px;width:{hw}px;height:{hh}px"></div>' for hx, hw, hh in HOUSES)

# ---- the drop ----
add(f'tl.fromTo("#flash",{{opacity:1}},{{opacity:0,duration:.7,ease:"power2.out",immediateRender:false}},{DROP})', f'the drop @ {DROP}s')
add(f'tl.to("#street",{{opacity:0,y:120,duration:.5,ease:"power2.in"}},{DROP})', 'the drop: the street sinks')
add(f'tl.fromTo("#city",{{y:700}},{{y:0,duration:.6,ease:"power3.out",immediateRender:false}},{DROP})', 'the drop: the skyline rises')

# ---- act 3: rooftops ----
spec = ev['spectrum']; NB = len(spec)
f0, f1 = int(DROP * 10), int(END * 10)
means = [sum(b[f0:f1]) / max(1, f1 - f0) for b in spec]
lo, hi = min(means), max(means)
BW, GAP = 78, 9
heights = [round(300 + 380 * (m - lo) / (hi - lo + 1e-9)) for m in means]
bx = [round((1080 - NB * BW - (NB - 1) * GAP) / 2 + b * (BW + GAP)) for b in range(NB)]
city = ''.join(f'<div class="bld" style="left:{bx[b]}px;top:{GROUND - heights[b]}px;width:{BW}px;height:{heights[b]}px"><div class="lit" id="lt{b}"></div></div>' for b in range(NB))
for b, col in enumerate(spec):
    kf = ','.join(f'{{opacity:{round(.15 + .85 * v ** 2, 2)},duration:.1}}' for v in col[f0:f1])
    add(f'tl.to("#lt{b}",{{keyframes:[{kf}],ease:"none"}},{f0 / 10})', f'windows of building {b + 1} = band {b + 1} of the spectrum')
idx, step = 0, 1
x, y, prev = TOPX, TOPY, None
for h in a3:
    nx, ny = bx[idx] + BW / 2, GROUND - heights[idx]
    if prev is None:   # the leap off the stairs at the drop lands on the first kick after it
        hop(h['t'], x, y, nx, ny, round(h['t'] - DROP + .1, 3), 380, f'kick {K.index(h) + 1} @ {h["t"]:.2f}s, the leap')
    else:
        hop(h['t'], x, y, nx, ny, min(.28, (h['t'] - prev) * .6), 80 + 70 * h['v'], f'kick {K.index(h) + 1} @ {h["t"]:.2f}s')
    x, y, prev = nx, ny, h['t']
    if not 0 <= idx + step < NB: step = -step
    idx += step
# fireworks: each clap after the drop is one burst (4 bursts reused in turn)
post_c = [h for h in C if h['t'] >= DROP]
fw = ''
for f in range(4):
    fw += f'<div class="fw" id="fw{f}">' + ''.join(f'<i id="p{f}_{p}"></i>' for p in range(10)) + '</div>'
import math
for i, h in enumerate(post_c):
    f = i % 4
    cx, cy = rnd.randint(160, 920), rnd.randint(170, 520)
    add(f'tl.set("#fw{f}",{{x:{cx},y:{cy}}},{h["t"]})', f'clap {C.index(h) + 1} @ {h["t"]:.2f}s (where)')
    add(f'tl.fromTo("#city",{{filter:"brightness(1.7)"}},{{filter:"brightness(1)",duration:.25,ease:"power2.out",immediateRender:false}},{h["t"]})', f'clap {C.index(h) + 1} city flash')
    for p in range(10):
        a = 2 * math.pi * p / 10 + i
        r = 130 + 90 * h['v']
        add(f'tl.fromTo("#p{f}_{p}",{{x:0,y:0,opacity:1,scale:1}},{{x:{r * math.cos(a):.0f},y:{r * math.sin(a):.0f},opacity:0,scale:.4,duration:.45,ease:"power3.out",immediateRender:false}},{h["t"]})',
            f'clap {C.index(h) + 1} @ {h["t"]:.2f}s' if p == 0 else f'clap {C.index(h) + 1} spark')
# stars: every hi-hat lights one, they stay
stars = ''
for i, h in enumerate(H):
    sx, sy, sz = rnd.randint(30, 1050), rnd.randint(40, 640), rnd.choice([6, 8, 10, 12])
    stars += f'<i class="star" id="s{i}" style="left:{sx}px;top:{sy}px;width:{sz}px;height:{sz}px"></i>'
    add(f'tl.fromTo("#s{i}",{{opacity:1,scale:2.8}},{{opacity:.55,scale:1,duration:.22,ease:"power3.out",immediateRender:false}},{h["t"]})', f'hi-hat {i + 1} @ {h["t"]:.2f}s')
    add(f'tl.fromTo("#bob",{{scaleY:.86,scaleX:1.08}},{{scaleY:1,scaleX:1,duration:.12,ease:"power2.out",immediateRender:false}},{h["t"]})', f'hi-hat {i + 1} bob')
# the moon glows with the loudness
loud = ev['loud']
for k in range(0, int(END * 10), 2):
    v = max(loud[k:k + 2] or [0])
    add(f'tl.to("#glow",{{opacity:{round(.15 + .7 * v, 2)},scale:{round(.8 + .6 * v, 2)},duration:.2,ease:"none"}},{k / 10:.1f})', f'loudness {v:.2f} @ {k / 10:.1f}s')
# end card: the dot lands as the full stop on the last kicks
add(f'tl.fromTo("#end",{{yPercent:100}},{{yPercent:0,duration:.45,ease:"power3.out",immediateRender:false}},{END})', 'end card')
add(f'tl.to("#hero",{{opacity:0,duration:.2}},{END})', 'end card: the dot leaves the city')
last = [h for h in ev['kick'] if h['t'] >= END + .4][:2]
for j, h in enumerate(last):
    add(f'tl.fromTo("#w{j}",{{opacity:0,y:-160}},{{opacity:1,y:0,duration:.3,ease:"bounce.out",immediateRender:false}},{round(h["t"] - .25, 3)})', f'last kicks @ {h["t"]:.2f}s')

html = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1350"/>
<title>A dot walks home</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:#0E1116}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;font-family:Inter,sans-serif;background:linear-gradient(#0B0E13,#161B26 70%,#1C2230)}}
.star{{position:absolute;border-radius:50%;background:#F2EDE4;opacity:0}}
#moon{{position:absolute;left:800px;top:120px;width:150px;height:150px;border-radius:50%;background:#F2EDE4}}
#glow{{position:absolute;left:675px;top:-5px;width:400px;height:400px;border-radius:50%;background:radial-gradient(circle,rgba(242,237,228,.45),rgba(242,237,228,0) 65%);opacity:.2}}
#street,#city{{position:absolute;inset:0}}
.house{{position:absolute;background:#232A36;border-radius:10px 10px 0 0}}
.win{{position:absolute;width:36px;height:44px;border-radius:5px;background:#FFC72C;opacity:.08}}
.step{{position:absolute;background:#2E3646;border-top:5px solid #FFC72C;transform-origin:50% 100%}}
#road{{position:absolute;left:0;right:0;top:{GROUND}px;bottom:0;background:#0B0E13;border-top:4px solid #3A4456}}
.bld{{position:absolute;background:#232A36;border-radius:8px 8px 0 0;overflow:hidden}}
.lit{{position:absolute;inset:26px 14px 0;opacity:.15;background:repeating-linear-gradient(90deg,#0000 0 6px,#FFC72C 6px 22px,#0000 22px 28px,#FFC72C 28px 44px,#0000 44px 50px);-webkit-mask:repeating-linear-gradient(180deg,#000 0 18px,#0000 18px 34px)}}
.fw{{position:absolute;left:0;top:0;width:0;height:0}}
.fw i{{position:absolute;left:-10px;top:-10px;width:20px;height:20px;border-radius:50%;background:#FFC72C;opacity:0}}
.fw i:nth-child(even){{background:#F2EDE4}}
#hero{{position:absolute;left:0;top:0;width:80px;height:80px}}
#bob{{position:absolute;inset:0;transform-origin:50% 100%}}
#world{{position:absolute;inset:0;transform-origin:50% 75%}}
#body{{position:absolute;inset:0;border-radius:50%;background:#FFC72C;transform-origin:50% 100%}}
.eye{{position:absolute;top:26px;width:12px;height:18px;border-radius:6px;background:#0E1116}}
#flash{{position:absolute;inset:0;background:#FFC72C;opacity:0}}
#end{{position:absolute;inset:0;background:#F2EDE4}}
#endt{{position:absolute;left:110px;top:420px;font-weight:900;font-size:170px;line-height:.95;letter-spacing:-6px;color:#0E1116}}
#w0,#w1{{display:inline-block;opacity:0}}
#w1{{width:56px;height:56px;border-radius:50%;background:#FFC72C;margin-left:10px;position:relative}}
#w1 b{{position:absolute;top:17px;width:8px;height:13px;border-radius:4px;background:#0E1116}}
#foot{{position:absolute;left:116px;bottom:150px;font-family:'JetBrains Mono',monospace;font-size:34px;color:#0E1116}}
#foot b{{color:#B08000}}
</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1350">
  <div id="world">{stars}
  <div id="glow"></div><div id="moon"></div>
  <div id="fws">{fw}</div>
  <div id="city">{city}</div>
  <div id="street">{houses}{wins}{steps}</div>
  <div id="road"></div>
  <div id="hero"><div id="bob"><div id="body"><i class="eye" style="left:42px"></i><i class="eye" style="left:60px"></i></div></div></div></div>
  <div id="flash"></div>
  <div id="end"><div id="endt">Every move<br>is a <span id="w0">beat</span><span id="w1"><b style="left:26px"></b><b style="left:38px"></b></span></div><div id="foot">a story drawn by <b>Claude</b>, from the song</div></div>
</div>
<script>
  gsap.set("#end",{{yPercent:100}}); gsap.set("#city",{{y:700}}); gsap.set(".step",{{scaleY:0}});
  gsap.set("#hero",{{x:{X0 - HW},y:{GROUND - 80}}});
  const tl = gsap.timeline({{paused:true}});
{chr(10).join(L)}
  tl.set({{}},{{}},{D});
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
</script></body></html>
'''
os.makedirs(os.path.join(here, 'film'), exist_ok=True)
open(os.path.join(here, 'film', 'index.html'), 'w').write(html)
hits = len(K) + len(C) + len(H)
json.dump({'hits': hits, 'kicks': len(K), 'claps': len(C), 'hats': len(H), 'lines': len(L), 'end': END, 'drop': DROP,
           'build': BUILD, 'bpm': ev['bpm']}, open(os.path.join(here, 't', 'draw.json'), 'w'))
print(f'{hits} hits -> {len(L)} lines of animation ({len(K)} kicks, {len(C)} claps, {len(H)} hi-hats), build at {BUILD:.2f}s, drop at {DROP}s')
