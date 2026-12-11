from PIL import Image, ImageDraw
import numpy as np, cv2, base64, json
from scipy import ndimage as ndi
U='./'
def load(f): return np.array(Image.open(U+f).convert('RGB'))
o = load('envelope-open.png'); c = load('envelope-closed.png')

def bg_alpha(a):
    d = 255 - a.min(axis=2).astype(float)
    fg = d > 6
    fg = ndi.binary_fill_holes(ndi.binary_closing(fg, iterations=2))
    lab, n = ndi.label(fg)
    sizes = ndi.sum(fg, lab, range(1, n+1)); fg = lab == (1+int(np.argmax(sizes)))
    return fg
def soft(m, s=0.8): return np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),s),0,1)

def strict_bbox(a, thr=40):
    d = 255 - a.min(axis=2).astype(int)
    m = d > thr
    # use rows/cols with substantial coverage to ignore shadows
    cols = np.where(m.sum(0) > 0.3*m.sum(0).max())[0]; rows = np.where(m.sum(1) > 0.3*m.sum(1).max())[0]
    return cols.min(), cols.max(), rows.min(), rows.max()
print('closed body', strict_bbox(c)); print('open body', strict_bbox(o))

# ---------- open envelope layers
fgO = bg_alpha(o); aO = soft(fgO)
# card mask -> hole
card = (o[:,:,2] >= 214) & (o[:,:,0] >= 248); card[:380]=False; card[700:]=False
lab,_ = ndi.label(card); card = lab == lab[520,540]
card = ndi.binary_fill_holes(ndi.binary_closing(card, iterations=2))
card = ndi.binary_opening(card, iterations=1)
card = ndi.binary_erosion(card, iterations=1)
hole = soft(card, 0.8)
# flap polygon
H,W = o.shape[:2]
poly = [(0,0),(W,0),(W,350),(902,350),(869,372),(801,406),(273,406),(205,372),(172,350),(0,350)]
pm = Image.new('L',(W,H),0); ImageDraw.Draw(pm).polygon(poly, fill=255)
flapm = soft(np.array(pm)>0, 0.8)

X0,X1,Y0,Y1 = 150,940,0,1030
def rgba(rgb, alpha): return np.dstack([rgb, (np.clip(alpha,0,1)*255).astype(np.uint8)])
rows = np.arange(H)[:,None]*np.ones((1,W))
below = (rows >= 340).astype(np.float32)
back   = rgba(o, aO*below)                              # whole body, card included
pocket = rgba(o, aO*below*(1-flapm)*(1-hole))           # front panel: flap + card window cut out
flap   = rgba(o, aO*flapm*(rows<=410))                  # the flap (above the hinge at y=406)
def crop(a): return Image.fromarray(a).crop((X0,Y0,X1,Y1))
layers = {'back':crop(back),'pocket':crop(pocket),'flap':crop(flap)}

# closed envelope, aligned later in CSS
fgC = bg_alpha(c); closed = Image.fromarray(rgba(c, soft(fgC)))
cx0,cx1,cy0,cy1 = strict_bbox(c)
closed.save('closed_full.png')

S = 0.78
out = {}
for k,im in layers.items():
    im2 = im.resize((int(im.width*S), int(im.height*S)), Image.LANCZOS)
    im2.save(f'{k}.webp', quality=92, method=6); im2.save(f'{k}.png')
    out[k] = 'data:image/webp;base64,'+base64.b64encode(open(f'{k}.webp','rb').read()).decode()
cl = closed.resize((int(closed.width*S), int(closed.height*S)), Image.LANCZOS)
cl.save('closed.webp', quality=92, method=6)
out['closed'] = 'data:image/webp;base64,'+base64.b64encode(open('closed.webp','rb').read()).decode()
json.dump(out, open('assets.json','w'))
print({k: len(v)//1024 for k,v in out.items()}, 'KB b64')

# ---- preview: static open composite (back + pocket + flap) to verify seams
bgc = Image.new('RGBA', layers['back'].size, (255,255,255,255))
for k in ('back','flap','pocket'): bgc.alpha_composite(layers[k])
bgc.convert('RGB').save('prev_open.png')
# alignment numbers
print('crop origin', X0,Y0, 'size', X1-X0, Y1-Y0)
