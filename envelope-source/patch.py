import re, json, shutil
src = 'book-gift.original.html'
h = open(src, encoding='utf-8').read()
A = json.load(open('assets.json'))

# ---------- geometry (all in "crop" coordinates: 790 x 1030 source px) ----------
CW, CH = 790, 1030
sx, sy = 745/957, 659/750                      # closed body -> open body
cl_left = (164-150) - 84*sx; cl_top = 347 - 216*sy
cl_w, cl_h = 1120*sx, 1073*sy
org_y = (1006 - cl_top)/cl_h*100               # body bottom, inside the closed image
rest = sx/sy                                   # natural (un-stretched) height of the closed envelope
pct = lambda v, t: f'{v/t*100:.3f}%'
hinge = 406
# card window (paper) rect in crop coords
px0, px1, py0, py1 = 270-150, 802-150, 404, 652

css = f'''
/* ---- the envelope (two photos + layered cut-outs so the flap really swings open) ---- */
.lt{{position:absolute;top:50%;left:calc(50% + 250px);width:clamp(150px,calc(50vw - 270px),250px);margin-top:calc(clamp(150px,calc(50vw - 270px),250px)*-.93);display:flex;flex-direction:column;align-items:center;gap:6px}}
.lt[hidden]{{display:none}}
.lt-env{{position:relative;width:100%;aspect-ratio:{CW}/{CH};perspective:900px;filter:drop-shadow(0 10px 12px rgba(120,95,20,.22))}}
.lt-env>*{{position:absolute;display:block;pointer-events:none;-webkit-user-drag:none}}
.lt-env img{{width:100%;height:100%}}
.lt-closed{{left:{pct(cl_left,CW)};top:{pct(cl_top,CH)};width:{pct(cl_w,CW)};height:{pct(cl_h,CH)};transform-origin:50% {org_y:.2f}%;transform:scaleY({rest:.4f});z-index:9;transition:transform .55s cubic-bezier(.3,.7,.2,1),opacity .4s ease .12s}}
.lt-closed img{{width:100%;height:100%}}
.lt-layer{{inset:0;opacity:0;transition:opacity .3s ease}}
.lt.open .lt-layer{{opacity:1}}
.lt.open .lt-closed{{transform:scaleY(1);opacity:0}}
.lt-back{{z-index:1}}
.lt-paper{{z-index:2;left:{pct(px0,CW)};top:{pct(py0,CH)};width:{pct(px1-px0,CW)};height:{pct(py1-py0,CH)};overflow:hidden;background:#fdfaf0;transition:opacity .2s}}
.lt-paper img{{object-fit:cover;object-position:top}}
.lt-paper::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(90,70,20,.22),rgba(90,70,20,0) 30%)}}
.lt-flap{{z-index:3;left:0;top:0;width:100%;height:{pct(hinge,CH)};transform-style:preserve-3d;transform-origin:50% 100%;transform:rotateX(-180deg);transition:transform 1.05s cubic-bezier(.5,.05,.25,1) .32s}}
.lt.open .lt-flap{{transform:rotateX(0)}}
.lt-flap>div{{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden}}
.lt-flap .ff img{{width:100%;height:{CH/hinge*100:.3f}%}}
.lt-flap .fb{{transform:rotateX(180deg)}}
.lt-flap .fb img{{width:100%;height:{CH/hinge*100:.3f}%;transform:scaleY(-1);transform-origin:50% {hinge/2/hinge*100:.0f}%;filter:brightness(1.045) saturate(1.05)}}
.lt-flap .fb::after{{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(120,95,20,.0),rgba(120,95,20,.14));transition:opacity .9s ease .3s}}
.lt.open .lt-flap .fb::after{{opacity:0}}
.lt-pocket{{z-index:4}}
.lt-cap{{font-family:var(--bv-hand),cursive;font-size:18px;color:rgba(23,23,27,.6);text-decoration:underline;text-underline-offset:4px;padding:4px 2px;position:relative;z-index:1}}
/* one invisible button on top so the envelope is clickable even though it is drawn behind the gift */
.lt-hit{{position:absolute;inset:0;z-index:10;border:0;padding:0;background:transparent;cursor:pointer;opacity:0}}
.lt-hit:focus-visible{{opacity:1;outline:2px solid #3b82f6;outline-offset:2px;border-radius:6px;background:transparent}}
.lt-box{{position:fixed;inset:0;z-index:30;display:grid;place-items:center;padding:16px;background:rgba(247,242,230,.94);touch-action:pan-y;-webkit-user-select:none;user-select:none;transition:opacity .35s ease}}
.lt-box[hidden]{{display:none}}
.lt-box .sheet{{max-width:min(92vw,680px);max-height:90dvh;overflow:auto;border-radius:4px;box-shadow:0 10px 40px rgba(23,23,27,.25);background:#fdfaf0;transform-origin:0 0}}
.lt-box img{{display:block;width:100%;height:auto}}
.lt-box .x{{position:fixed;top:14px;right:18px;border:0;background:none;font-size:30px;line-height:1;color:rgba(23,23,27,.6);cursor:pointer}}
@media(max-width:960px){{.lt{{top:auto;bottom:30px;left:auto;right:6px;width:112px;margin:0;gap:0}}.lt-cap{{font-size:14px;padding:2px}}}}
@media(prefers-reduced-motion:reduce){{.lt-flap,.lt-closed,.lt-layer{{transition-duration:.01s;transition-delay:0s}}}}
'''
# replace old letter css block
a = h.index('.lt{position:absolute;top:50%')
b = h.index('</style>', a)
h = h[:a] + css.lstrip('\n') + h[b:]

# ---------- markup ----------
a = h.index('<div class="lt" id="lt" hidden>')
b = h.index('<div class="lt-box" id="ltBox" hidden>')
markup = '''<div class="lt" id="lt" hidden>
    <div class="lt-env" id="ltEnv">
      <span class="lt-layer lt-back"><img id="eBack" alt=""></span>
      <span class="lt-layer lt-paper" id="ltPaper"><img id="ltImg" alt=""></span>
      <span class="lt-layer lt-flap"><div class="ff"><img id="eFlap" alt=""></div><div class="fb"><img id="eFlap2" alt=""></div></span>
      <span class="lt-layer lt-pocket"><img id="ePocket" alt=""></span>
      <span class="lt-closed"><img id="eClosed" alt=""></span>
      <button type="button" class="lt-hit" id="ltHit" aria-label="Open the envelope"></button>
    </div>
    <span class="lt-cap" id="ltCap">open the letter</span>
  </div>
  '''
h = h[:a] + markup + h[b:]

# ---------- remove the credit + the "sample pictures" note ----------
h = re.sub(r'\s*<a href="https://x\.com/ann_nnng"[^>]*class="bv-credit">.*?</a>', '', h, flags=re.S)
h = h.replace('  <div class="bv-note-warn" id="warn" hidden></div>\n', '')
h = re.sub(r'\n\s*if \(CONFIG\.warnings\) \{[^\n]*\}\n', '\n', h)
h = re.sub(r',\s*\n\s*warnings: true[^\n]*', '', h)

# ---------- letter script ----------
a = h.index('/* ---------- the letter')
b = h.index('build();\n})();', a)
js = '''/* ---------- the envelope + letter ---------- */
  var ENV = __ENV__;
  $("eClosed").src = ENV.closed; $("eBack").src = ENV.back; $("ePocket").src = ENV.pocket;
  $("eFlap").src = ENV.flap; $("eFlap2").src = ENV.flap;
  var lt = $("lt"), ltBox = $("ltBox"), hit = $("ltHit"), sheet = ltBox.querySelector(".sheet"), paper = $("ltPaper");
  lt.hidden = !CONFIG.showLetter;
  [$("ltImg"), $("ltBig")].forEach(function (i) {
    i.onerror = function () { i.onerror = null; i.src = ASSETS.letter; };
    i.src = CONFIG.letter || ASSETS.letter;
  });
  function setOpen(on) {
    lt.classList.toggle("open", on);
    $("ltCap").textContent = on ? "read it" : "open the letter";
    hit.setAttribute("aria-label", on ? "Read the letter" : "Open the envelope");
  }
  /* the letter lifts out of the envelope and grows to full size (and goes back the same way) */
  var fromBox = null, busy = false;
  function flip(reverse, done) {
    var r = paper.getBoundingClientRect(), s = sheet.getBoundingClientRect();
    var k = r.width / s.width;
    var from = "translate(" + (r.left - s.left) + "px," + (r.top - s.top) + "px) scale(" + k + ")";
    var kf = reverse ? [{ transform: "none", opacity: 1 }, { transform: from, opacity: .85 }] : [{ transform: from, opacity: .85 }, { transform: "none", opacity: 1 }];
    var an = sheet.animate(kf, { duration: 650, easing: "cubic-bezier(.2,.8,.2,1)", fill: "both" });
    ltBox.animate(reverse ? [{ opacity: 1 }, { opacity: 0 }] : [{ opacity: 0 }, { opacity: 1 }], { duration: 500, easing: "ease", fill: "both" });
    an.onfinish = function () { an.cancel(); done && done(); };
  }
  function readLetter() {
    if (busy) return; busy = true;
    ltBox.hidden = false; paper.style.opacity = 0;
    flip(false, function () { busy = false; });
  }
  function closeLetter() {
    if (busy || ltBox.hidden) return; busy = true;
    flip(true, function () { ltBox.hidden = true; paper.style.opacity = ""; busy = false; });
  }
  hit.onclick = function () { if (lt.classList.contains("open")) readLetter(); else setOpen(true); };
  $("ltClose").onclick = closeLetter;
  ltBox.onclick = function (e) { if (e.target === ltBox) closeLetter(); };
  window.addEventListener("keydown", function (e) { if (e.key === "Escape") closeLetter(); });

  '''.replace('__ENV__', json.dumps(A))
h = h[:a] + js + h[b:]
open('../book-gift.html','w',encoding='utf-8').write(h)
print(len(h)//1024, 'KB')
