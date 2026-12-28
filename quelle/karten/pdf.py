import json,math,sys,segno
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor as H,Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for n,f in dict(B='BarlowCondensed-Bold',S='BarlowCondensed-SemiBold',M='BarlowCondensed-Medium',T='Barlow-Medium',U='Barlow-SemiBold').items(): pdfmetrics.registerFont(TTFont(n,f+'.ttf'))
W,Ht,G,BL=63,88,3,1.5
MET={'common':('#c9d1dc','#8d97a6'),'rare':('#8fe3e6','#2c8f96'),'epic':('#ff9ab8','#b32b5a'),'legendary':('#ffd978','#b9811c'),'iconic':('#fff4cf','#e0b23c')}
RN=dict(common='Common',rare='Rare',epic='Epic',legendary='Legendary',iconic='Iconic')
BG={'cl':('#13246b','#040819'),'pl':('#0d4a3c','#03130f')}
CN={'cl':'Champions League','pl':'Premier League'}
sw=pdfmetrics.stringWidth
def star(p,x,y,r,rot=0,q=.42):
    for i in range(10):
        a=math.radians(rot+90+i*36);R=r if i%2==0 else r*q
        (p.moveTo if i==0 else p.lineTo)(x+R*math.cos(a),y+R*math.sin(a))
    p.close()
def motif(c,k,back):
    # eigenes Motiv: Sternenbahn (CL) bzw. gemähter Rasen mit Flutlicht (PL)
    c.saveState();c.setStrokeColor(Color(1,1,1,.16));c.setLineWidth(.22)
    if k=='cl':
        cx,cy=(W*.5,Ht*.5) if back else (W*.94,Ht*.86)
        for ring,(R,n,r) in enumerate([(17,9,2.1),(27,13,2.9),(39,17,3.8),(53,21,4.8),(69,25,5.8)]):
            c.setFillColor(Color(1,1,1,.10-.015*ring))
            for i in range(n):
                a=2*math.pi*i/n+ring*.35;p=c.beginPath();star(p,cx+R*math.cos(a),cy+R*math.sin(a),r,math.degrees(a)-90);c.drawPath(p,stroke=0,fill=1)
    else:
        for i in range(-3,16):
            if i%2: continue
            p=c.beginPath();x=i*7.4;p.moveTo(x,-2);p.lineTo(x+7.4,-2);p.lineTo(x+7.4-22,Ht+2);p.lineTo(x-22,Ht+2);p.close();c.setFillColor(Color(1,1,1,.045));c.drawPath(p,stroke=0,fill=1)
        cx,cy=(W*.5,Ht*.5) if back else (W*.94,Ht*.86);c.setStrokeColor(Color(1,1,1,.13));c.setLineWidth(.45)
        for R in(12,24,40): c.circle(cx,cy,R,stroke=1,fill=0)
        c.line(-2,cy,W+2,cy)
    c.restoreState()
def base(c,x,k,back):
    c.saveState();p=c.beginPath();p.rect(-BL,-BL,W+2*BL,Ht+2*BL);c.clipPath(p,stroke=0,fill=0)
    a,b=BG[k];c.linearGradient(0,Ht+BL,W*.45,-BL,(H(a),H(b)),extend=True);motif(c,k,back)
    m1,m2=MET[x['r']]
    c.saveState();p=c.beginPath();p.roundRect(2.2,2.2,W-4.4,Ht-4.4,2.6);p2=p;c.setLineWidth(.9);c.setStrokeColor(H(m2));c.drawPath(p,stroke=1,fill=0);c.setLineWidth(.28);c.setStrokeColor(H(m1));c.roundRect(2.75,2.75,W-5.5,Ht-5.5,2.1,stroke=1,fill=0);c.restoreState();c.restoreState()
def fit(c,t,f,s,w,x,y,al='l'):
    while sw(t,f,s)>w: s-=.1
    c.setFont(f,s);(c.drawString if al=='l' else c.drawCentredString if al=='c' else c.drawRightString)(x,y,t);return s
def front(c,x):
    base(c,x,x['k'],False);m1,_=MET[x['r']];wh=H('#ffffff');so=H('#b9c6e6' if x['k']=='cl' else '#b5d6cb');L,R=6,W-6
    c.setFillColor(so);c.setFont('T',2.55);c.drawString(L,Ht-8.4,CN[x['k']]);c.setFillColor(H(m1));c.setFont('S',3.5);c.drawRightString(R,Ht-8.5,RN[x['r']])
    c.setFillColor(wh);c.setFont('B',25);c.drawString(L-.6,Ht-30.2,x['st'])
    mi=x['m'].replace('.+','+').rstrip('.')+'. Minute' if '+' not in x['m'] else x['m'].replace('.+','.+ ').replace('+ ','+')+' Minute'
    c.setFillColor(H(m1));c.setFont('S',4.6);c.drawString(L,Ht-37,mi)
    c.setFillColor(wh);fit(c,x['n'],'B',8.4,R-L,L,Ht-47)
    # Paarung, Verein des Torschützen hervorgehoben
    y=Ht-52.6;s=3.5;t=[(x['h'],x['h']==x['v']),(' gegen ',None),(x['a'],x['a']==x['v'])];f=lambda b:'U' if b else 'T'
    while sum(sw(a,f(b),s) for a,b in t)>R-L: s-=.05
    X=L
    for a,b in t: c.setFillColor(wh if b else so);c.setFont(f(b),s);c.drawString(X,y,a);X+=sw(a,f(b),s)
    c.setStrokeColor(H(m1));c.setLineWidth(.25);c.line(L,Ht-55.6,R,Ht-55.6)
    def cell(lb,v,cx,cy,w):
        c.setFillColor(so);c.setFont('T',2.35);c.drawString(cx,cy,lb);c.setFillColor(wh);fit(c,v,'U',3.45,w,cx,cy-3.9)
    d='.'.join(reversed(x['d'].split('-')));mid=L+30.5
    cell(x['w'],d,L,Ht-59.6,24)
    cell('Anstoß (Ortszeit)' if x['k']=='pl' else 'Anstoß (dt. Zeit)',x['z']+' Uhr',mid,Ht-59.6,R-mid) if x['z'] else cell('Saison',x['s'],mid,Ht-59.6,R-mid)
    cell('Stadion',x['o'],L,Ht-67.6,R-L)
    if x['k']=='cl': cell('Runde',x['rd'],L,Ht-75.6,27)
    else: cell('Verein',x['v'],L,Ht-75.6,27)
    if x['z']: cell('Saison',x['s'],mid,Ht-75.6,R-mid)
    c.setFillColor(so);c.setFont('T',2.1);c.drawRightString(R,5.0,x['id'])
def qr(c,u,x,y,s):
    q=segno.make(u,error='m',micro=False);M=[list(r) for r in q.matrix];n=len(M);z=s/n;c.setFillColor(H('#05070f'));p=c.beginPath()
    for j,r in enumerate(M):
        i=0
        while i<n:
            if r[i]:
                k=i
                while k<n and r[k]: k+=1
                p.rect(x+i*z,y+s-(j+1)*z,(k-i)*z,z+.004);i=k
            else: i+=1
    c.drawPath(p,stroke=0,fill=1)
def url(x): return f"https://youtu.be/{x['vid']}"+(f"?t={x['ts']}" if x['ts'] else '')
def rear(c,x):
    base(c,dict(x,r='legendary' if x['k']=='cl' else 'common'),x['k'],True);wh=H('#ffffff')
    c.setFillColor(wh);c.setFont('B',8.6);c.drawCentredString(W/2,Ht-15.5,'Torkarten');c.setFont('T',3);c.setFillColor(H('#cfd9ff' if x['k']=='cl' else '#cfeadf'));c.drawCentredString(W/2,Ht-20,CN[x['k']])
    s=36;p=2.6;X=(W-s)/2;Y=(Ht-s)/2-2;c.setFillColor(wh);c.roundRect(X-p,Y-p,s+2*p,s+2*p,2.2,stroke=0,fill=1);qr(c,url(x),X,Y,s)
    c.setFillColor(wh);c.setFont('S',5);c.drawCentredString(W/2,13.6,'Scannen, Tor ansehen');c.setFillColor(H('#cfd9ff' if x['k']=='cl' else '#cfeadf'));c.setFont('T',2.75);c.drawCentredString(W/2,9.4,'Wann ist es gefallen?')
    c.setFont('T',2.1);c.drawCentredString(W/2,5.0,x['id'])
def sheet(c,cs,back):
    TW,TH=3*W+2*G,3*Ht+2*G;x0,y0=(210-TW)/2,(297-TH)/2;c.saveState();c.scale(mm,mm)
    c.setStrokeColor(H('#000000'));c.setLineWidth(.08)
    for i in range(3):
        for a in(x0+i*(W+G),x0+i*(W+G)+W):c.line(a,y0-6.5,a,y0-2.2);c.line(a,y0+TH+2.2,a,y0+TH+6.5)
        for a in(y0+i*(Ht+G),y0+i*(Ht+G)+Ht):c.line(x0-6,a,x0-2,a);c.line(x0+TW+2,a,x0+TW+6,a)
    for i,x in enumerate(cs):
        co=i%3;ro=i//3
        if back:co=2-co
        c.saveState();c.translate(x0+co*(W+G),y0+(2-ro)*(Ht+G));(rear if back else front)(c,x);c.restoreState()
    c.restoreState();c.showPage()
def book(fn,cs,title):
    c=canvas.Canvas(fn,pagesize=(210*mm,297*mm),pageCompression=1);c.setTitle(title);c.setAuthor('Torkarten');c.setViewerPreference('PrintScaling','None');c.setViewerPreference('Duplex','DuplexFlipLongEdge')
    for i in range(0,len(cs),9): sheet(c,cs[i:i+9],0);sheet(c,cs[i:i+9],1)
    c.save()
if __name__=='__main__':
    D=json.load(open('deck.json'))
    for k,n in(('cl','Champions-League'),('pl','Premier-League')): book(f'Torkarten-{n}.pdf',[x for x in D if x['k']==k],f'Torkarten {n}')
