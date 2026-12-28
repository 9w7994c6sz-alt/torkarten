import pandas as pd,re,json,unicodedata,sys
B='/home/claude/data/football-data/data/goals_time/'
def nz(s): return unicodedata.normalize('NFKD',str(s).replace('ø','o').replace('Ø','O').replace('æ','ae').replace('ı','i')).encode('ascii','ignore').decode().lower()
AL={'milan':'ac milan'}
D={}
for k,f in (('cl','champions-league'),('pl','eng-premier-league')):
    d=pd.read_csv(B+f+'.csv').drop_duplicates();d['h']=d.game.str.split(' vs. ').str[0];d['a']=d.game.str.split(' vs. ').str[1].str.replace(r'(?s)\s+\d+:\d+.*$','',regex=True);d['fin']=d.game.str.extract(r'(\d+:\d+)')
    d['ns']=d.scoring_player.map(nz);d['nh']=d.h.map(nz);d['na']=d.a.map(nz);d['m']=pd.to_numeric(d.time.astype(str).str.extract(r'^(\d+)')[0]);d['y']=d.season.str[:4].astype(int);D[k]=d
def T(x):
    x=nz(x);return AL.get(x,x)
def find(k,s,h,a,y,mm):
    d=D[k];q=d[(d.y==y)&d.ns.str.contains(re.escape(nz(s)))]
    h,a=T(h),T(a)
    if a: q=q[(q.nh.str.contains(h)&q.na.str.contains(a))|(q.nh.str.contains(a)&q.na.str.contains(h))]
    else: q=q[q.nh.str.contains(h)|q.na.str.contains(h)]
    if mm:
        if '+' in mm: q=q[q.time.astype(str).str.replace(' ','').str.contains(re.escape(mm))|(q.m==90)]
        else:
            lo,hi=map(int,mm.split('-'));q=q[(q.m>=lo)&(q.m<=hi)]
    return q
HO=set('''690|Cantona|Chelsea|Manchester United
498|Beardsley|Oldham|Newcastle
94|Klinsmann|Sheffield Wed|Tottenham
242|Bohinen|Tottenham|Nottingham
390|Barnes|Blackburn|Liverpool
638|Collymore|Manchester United|Nottingham
710|Cantona|Manchester United|Blackburn
242|Collymore|Liverpool|Blackburn
158|Beckham|Manchester United|Wimbledon
366|Hasselbaink|Manchester United|Leeds
856|Bergkamp|Middlesbrough|Arsenal
730|Shearer|Blackburn|Tottenham|1-42
1352|Hasselbaink|Chelsea|Tottenham|80-83
162|Henry|West Ham|Arsenal
470|Rooney|Everton|Arsenal
218|Lampard|Wolver|Chelsea
294|Pires|Liverpool|Arsenal
782|Mutu|Leicester|Chelsea
278|Jenas|Manchester United|Tottenham
158|Gyan|Wigan|Sunderland
290|Hern|Stoke|Manchester United|26-28
150|Can|Watford|Liverpool||2016'''.split('\n'))
out=[];bad=[]
for k in('cl','pl'):
    for l in open(k+'.txt').read().split('\n'):
        if not l:continue
        if l[0]=='@':
            p=l[1:].split('|');vid=p[0]
            if k=='cl': ch,emb,off=p[1],bool(p[2]),int(p[3])
            else: ch,emb,off,yy='Premier League',True,6,int(p[1])
            continue
        p=l.split('|');t=int(p[0]);s,h,a=p[1:4]
        if k=='cl': y=int(p[4]);mm=p[5] if len(p)>5 else ''
        else: mm=p[4] if len(p)>4 else '';y=int(p[5]) if len(p)>5 else yy
        q=find(k,s,h,a,y,mm)
        if len(q)>1 and (k=='cl' or l in HO):
            z=q[q.nh.str.contains(T(h))]
            if len(z): q=z
        if len(q)==1:
            r=q.iloc[0];out.append(dict(k=k,vid=vid,ch=ch,emb=emb,t=max(0,t-off),n=r.scoring_player,team=r.scoring_team,h=r.h,a=r.a,m=str(r.time),gh=int(r.GH),ga=int(r.GA),fin=r.fin,d=r.date,s=r.season,ask=l))
        else: bad.append((k,l,y,len(q),[(z.scoring_player,z.time,z.game,z.date) for z in q.itertuples()][:4]))
json.dump(out,open('matched.json','w'),ensure_ascii=False,indent=0)
print({k:sum(o['k']==k for o in out) for k in('cl','pl')})
for b in bad:print(b)
