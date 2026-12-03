from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance, ImageDraw
import numpy as np
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
N=3600
rng=np.random.default_rng(42)
# Portrait cropped to head and shoulders; true 1-bit Floyd–Steinberg dithering.
im=Image.open(ROOT/'assets/source/portrait.jpg').convert('RGB')
w,h=im.size
im=im.crop((int(w*.04),int(h*.09),int(w*.96),int(h*.09+w*.92*340/300)))
im=ImageOps.fit(im,(300,340)).convert('L')
im=ImageEnhance.Contrast(ImageOps.autocontrast(im)).enhance(1.3)
portrait=np.asarray(im.convert('1',dither=Image.Dither.FLOYDSTEINBERG))
def sample(mask):
    y,x=np.where(mask); idx=rng.choice(len(x),N,replace=len(x)<N)
    return np.column_stack((x[idx],y[idx]))
def symbol(name):
    im=Image.new('L',(300,340)); d=ImageDraw.Draw(im)
    def line(p,w=9): d.line(p,fill=255,width=w,joint='curve')
    if name=='DNA':
        t=np.linspace(0,2*np.pi,100); a=150+75*np.sin(t); b=150-75*np.sin(t); y=np.linspace(35,305,100)
        line(list(zip(a,y))); line(list(zip(b,y)))
        for i in range(0,100,8): line([(a[i],y[i]),(b[i],y[i])],6)
    elif name=='AI':
        d.rounded_rectangle((70,90,230,250),radius=24,outline=255,width=10); d.rounded_rectangle((105,125,195,215),radius=12,outline=255,width=8)
        for v in range(95,226,32):
            line([(v,90),(v,55)]); line([(v,250),(v,285)]); line([(70,v+20),(35,v+20)]); line([(230,v+20),(265,v+20)])
        line([(125,190),(150,145),(175,190)]); line([(135,173),(165,173)],5)
    elif name=='MOLECULE':
        pts=[(150,55),(235,108),(235,210),(150,265),(65,210),(65,108)]; line(pts+[pts[0]],9); line([(150,55),(150,18)]); line([(235,210),(272,245)]); line([(65,210),(28,245)])
        for x,y in pts+[(150,18),(272,245),(28,245)]: d.ellipse((x-12,y-12,x+12,y+12),fill=255)
    elif name=='HEALTH':
        t=np.linspace(0,2*np.pi,180); x=150+7.1*16*np.sin(t)**3; y=151-7.1*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)); line(list(zip(x,y)),9)
        line([(45,155),(105,155),(120,130),(140,200),(163,105),(185,155),(255,155)],8)
    else:
        line([(105,100),(38,170),(105,240)],13); line([(195,100),(262,170),(195,240)],13); line([(174,75),(126,265)],12)
    return sample(np.asarray(im)>0)
# Match particles by spatial ordering, to avoid arbitrary long-distance crossing.
def order(p):
    return p[np.lexsort((p[:,0],p[:,1]//12,p[:,0]//30))]
frames=[order(sample(portrait))]+[order(symbol(x)) for x in ['DNA','AI','MOLECULE','HEALTH','CODE']]
frames.append(frames[0]); times=[0]; seq=[frames[0]]
for p in frames[1:]:
    times.extend([times[-1]+3,times[-1]+4.3]); seq.extend([seq[-1],p])
times.append(times[-1]+1); seq.append(seq[-1]); duration=times[-1]; keys=';'.join(f'{t/duration:.7f}' for t in times)
head='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 610" role="img" aria-labelledby="title desc"><title id="title">Amanda Sampaio — visual profile</title><desc id="desc">Dithered portrait transforms into DNA, AI chip, molecule, heart and code symbols.</desc><rect width="1180" height="610" rx="18" fill="#000000"/><rect x="14" y="14" width="1152" height="582" rx="12" fill="none" stroke="#493044"/><path d="M14 64H1166" stroke="#493044"/><circle cx="39" cy="39" r="6" fill="#F78CA0"/><circle cx="60" cy="39" r="6" fill="#C9B1D9"/><circle cx="81" cy="39" r="6" fill="#8B728D"/><g font-family="JetBrains Mono,monospace" fill="#C9B1D9"><text x="108" y="45" font-size="16">vim profile.yml</text><text x="1138" y="45" text-anchor="end" font-size="13">SCIENCE / TECH</text><rect x="35" y="90" width="410" height="472" rx="8" fill="#080808" stroke="#493044"/><path d="M35 132H445" stroke="#493044"/><text x="51" y="116" fill="#F78CA0" font-size="16" font-weight="bold">VISUAL.MAP</text><text x="429" y="116" text-anchor="end" font-size="12">300×340 / 1-BIT</text><text x="51" y="542" font-size="12">PARTICLE MORPH / LOOP</text></g><path d="M54 163v-14h14M412 149h14v14M54 506v14h14M412 520h14v-14" fill="none" stroke="#C9B1D9" opacity=".65"/><g transform="translate(75 148) scale(1.1)">'''
parts=[head]
for i in range(N):
    x,y=seq[0][i]; vals=';'.join(f'{p[i,0]} {p[i,1]}' for p in seq); color='#F78CA0' if i%5 else '#C9B1D9'
    parts.append(f'<rect width="1.45" height="1.45" fill="{color}" transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" dur="{duration}s" repeatCount="indefinite" keyTimes="{keys}" values="{vals}"/></rect>')
parts.append('</g><g font-family="JetBrains Mono,monospace" font-size="23" fill="#EADCEC">')
rows=[(0,'profile:',''),(1,'name:','Amanda Sampaio'),(1,'location:','Brazil, Amazon Region'),(1,'focus:',''),(2,'-','Artificial Intelligence'),(2,'-','Software Development'),(2,'-','Data Science'),(2,'-','Computational Drug Discovery'),(2,'-','Health Informatics'),(1,'interests:',''),(2,'-','Science · Technology · Research · Culture')]
for i,(indent,k,v) in enumerate(rows):
    parts.append(f'<text x="{480+indent*18}" y="{121+i*32}" font-size="{19 if i==10 else 23}"><tspan fill="#F78CA0">{escape(k)}</tspan> {escape(v)}</text>')
parts.append('<path d="M480 475H1138" stroke="#493044"/><text x="480" y="510" font-size="17" fill="#C9B1D9">Connecting science, health and technology</text><text x="480" y="536" font-size="17" fill="#F78CA0">through code. &lt;/&gt;</text></g></svg>')
(ROOT/'assets/banner-dark.svg').write_text(''.join(parts),encoding='utf-8')