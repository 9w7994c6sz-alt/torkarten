import json,re,glob,datetime as dt,pandas as pd
from collections import Counter,defaultdict
from match import nz,D
D0='/home/claude/data/'
M=json.load(open('matched.json'))
# --- Ergänzungen aus Quellen (ESPN, UEFA, worldfootball)
def man(vid,ch,emb,t,n,team,h,a,m,gh,ga,fin,d,s): M.append(dict(k='cl',vid=vid,ch=ch,emb=emb,t=t,n=n,team=team,h=h,a=a,m=m,gh=gh,ga=ga,fin=fin,d=d,s=s))
U='Vh0gj7PZ5iY';C='CBS Sports Golazo'
man('iVSbEVjD8E4','FC Barcelona',True,48,'Lionel Messi','FC Barcelona','FC Barcelona','Manchester United','70',2,0,'2:0','2009-05-27','2008-2009')
man('-nj-Y9tJ_Qc',C,True,0,'Lionel Messi','FC Barcelona','Real Madrid','FC Barcelona','87',0,2,'0:2','2011-04-27','2010-2011')
man(U,'UEFA',False,3400,'Michael Essien','Chelsea FC','Chelsea FC','FC Barcelona','9',1,0,'1:1','2009-05-06','2008-2009')
man('oTYzWpSstvc',C,True,0,'Andrés Iniesta','FC Barcelona','Chelsea FC','FC Barcelona','90+3',1,1,'1:1','2009-05-06','2008-2009')
man('rOLu1Xdg4ys',C,True,88,'Cristiano Ronaldo','Manchester United','Arsenal FC','Manchester United','11',0,2,'1:3','2009-05-05','2008-2009')
man('7H56QszsqsI',C,True,0,'Cristiano Ronaldo','Manchester United','FC Porto','Manchester United','6',0,1,'0:1','2009-04-15','2008-2009')
man(U,'UEFA',False,272,'Lionel Messi','FC Barcelona','FC Barcelona','Manchester United','54',2,1,'3:1','2011-05-28','2010-2011')
man('dg5XxDBFi0c','UEFA',False,33,'Wayne Rooney','Manchester United','FC Barcelona','Manchester United','34',1,1,'3:1','2011-05-28','2010-2011')
man('dg5XxDBFi0c','UEFA',False,77,'David Villa','FC Barcelona','FC Barcelona','Manchester United','69',3,1,'3:1','2011-05-28','2010-2011')
# --- Ronaldos nummerierte Tore
cr=D['cl'][D['cl'].scoring_player=='Cristiano Ronaldo'].sort_values(['date','GH','GA'])
base={2006:1,2007:4,2009:16,2011:29,2012:39,2013:51,2014:68,2015:78,2016:94,2017:106,2018:121,2019:127,2020:131};num={}
for y,b in base.items():
    for i,r in enumerate(cr[cr.y==y].itertuples()): num[b+i]=r
for n,t in {8:43,9:52,10:60,22:141,30:189,32:202,38:234,39:240,46:285,50:307,64:387,65:394,77:461,89:522,90:531,93:547,100:586,103:608,105:621,110:650,115:678,117:688,121:717,124:745,125:750,129:771,134:805}.items():
    r=num[n];M.append(dict(k='cl',vid='rOLu1Xdg4ys',ch=C,emb=True,t=t,n=r.scoring_player,team=r.scoring_team,h=r.h,a=r.a,m=str(r.time),gh=int(r.GH),ga=int(r.GA),fin=r.fin,d=r.date,s=r.season))
# --- Finaltore: Startzeiten; ohne geprüfte Startzeit raus
TS={('Uf-6aRJk8q0','Sol Campbell'):28,('Uf-6aRJk8q0',"Samuel Eto'o"):49,('Uf-6aRJk8q0','Belletti'):66,('1ahQNqglBJI','35'):18,('1ahQNqglBJI','70'):37,('eV3MOoAbv0w','Ivan Rakitić'):14,('eV3MOoAbv0w','Neymar'):77,('pl7GmELG9LA','Mo Salah'):15,('pl7GmELG9LA','Divock Origi'):53,('dg5XxDBFi0c','Wayne Rooney'):33,('dg5XxDBFi0c','David Villa'):77}
DROP={'GieEKm5HI8o','lBP7QQYN1IU','wA4ChhQ38GQ','Ji021RYgGXQ','dgY-w3meEu8','XrKBZS-IWoQ','HB3JnHb_IG4','NheGyuANjiI','LmJ5sOKkXh4'}
MULTI={'Uf-6aRJk8q0','1ahQNqglBJI','eV3MOoAbv0w','pl7GmELG9LA','dg5XxDBFi0c'}
X=[]
for o in M:
    if o['vid'] in DROP: continue
    if o['vid'] in MULTI:
        t=TS.get((o['vid'],o['n']),TS.get((o['vid'],o['m'])))
        if t is None: print('ohne zeit',o['n'],o['vid']);continue
        o['t']=t
    X.append(o)
# Datum liegt fest -> gleiche Tore zusammenfassen, einbettbare Quelle bevorzugen
MIN={('Ole Gunnar Solskjær','1999-05-26'):'90+3',('Sergio Ramos','2014-05-24'):'90+3',('Neymar','2015-06-06'):'90+7'}
for o in X: o['m']=MIN.get((o['n'],o['d']),o['m'])
best={}
for o in X:
    key=(o['k'],o['d'],o['n'],o['m'])
    if key not in best or (o['emb'] and not best[key]['emb']): best[key]=o
X=list(best.values())
# --- Anstoßzeiten + Runden
def tk(s): return {w for w in re.findall(r'[a-z0-9]+',nz(s)) if w not in {'fc','afc','ac','sc','sv','rb','bk','if','cf','ssc','as','rsc','club','de','clube','the','and','united','city','town','1893','1909','royal','sport','sporting','real'} or w in{'sporting','real'}}
def eq(a,b):
    A,B=nz(a),nz(b)
    if ('united' in A)!=('united' in B) and 'manchester' in A and 'manchester' in B: return False
    SY={'kiev':'kyiv','internazionale':'inter','kopenhagen':'kobenhavn'}
    f=lambda s:{SY.get(w,w) for w in tk(s)}
    if 'manchester' in A: return 'manchester' in B
    return bool(f(a)&f(b)-{'fc'})
MON={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
def parse(f,y0):
    out=[];sec='';day=None;tm=None;yr=y0
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if l.startswith('▪'): sec=l[1:].strip();continue
        m=re.match(r'^\s*(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\w{3}) (\d+)(?: (\d{4}))?',l)
        if m:
            mo=MON[m[2]];yr=y0 if mo>=7 else y0+1
            if y0==2019 and mo in(7,8) and sec and not re.search('Group|Matchday 1$|Matchday [1-3]$',sec): yr=2020
            try: day=dt.date(yr,mo,int(m[3])).isoformat()
            except ValueError: day=None
            tm=None;continue
        m=re.match(r'^\s+(\d{1,2}:\d{2})\s+(.*)',l)
        if m: tm=m[1];l=m[2]
        if day and re.search(r'\d+-\d+',l): out.append((day,tm,l.strip(),sec))
    return out
F={}
for y in range(2011,2026): F[('cl',y)]=parse(D0+f'champions-league/{y}-{(y+1)%100:02d}/cl.txt',y)
for y in range(2000,2026): F[('pl',y)]=parse(D0+f'england/{y}-{(y+1)%100:02d}/1-premierleague.txt',y)
CH=pd.read_csv(D0+'jalapic_engsoccerdata_master_data-raw_champs.csv')
RN={'R16':'Achtelfinale','QF':'Viertelfinale','SF':'Halbfinale','final':'Finale'}
def info(o):
    y=int(o['s'][:4]);tm=None;rd=None
    for day,t,l,sec in F.get((o['k'],y),[]):
        if day!=o['d']: continue
        p=re.split(r'\s+v\s+|\s+\d+-\d+(?:\s+pen\.)?.*?\s{2,}',l,maxsplit=1)
        if len(p)<2: continue
        if (eq(p[0],o['h']) and eq(p[1],o['a'])) or (eq(p[0],o['a']) and eq(p[1],o['h'])): tm=t;rd=sec;break
    if o['k']=='pl': return tm,None
    if rd:
        r='Finale' if re.search(r'(^|, )Final$',rd) else 'Halbfinale' if 'Semi' in rd else 'Viertelfinale' if 'Quarter' in rd else 'Achtelfinale' if 'Round of 16' in rd else 'Ligaphase' if 'League' in rd else 'Gruppenphase'
    else:
        q=CH[(CH.Date==o['d'])];q=q[[eq(h,o['h']) and eq(a,o['a']) or eq(h,o['a']) and eq(a,o['h']) for h,a in zip(q.home,q.visitor)]]
        r=None
        if len(q):
            z=q.iloc[0]['round'];r=RN.get(z) or ('Zwischenrunde' if 'inter' in z else 'Gruppenphase' if 'Group' in z else z)
    return tm,r
DE={'AC Milan':'AC Mailand','Inter':'Inter Mailand','ACF Fiorentina':'AC Florenz','Lazio Roma':'Lazio Rom','AS Roma':'AS Rom','SSC Napoli':'SSC Neapel','Atlético Madrid':'Atlético Madrid','FC København':'FC Kopenhagen','Dinamo Kiev':'Dynamo Kiew','Shakhtar Donetsk':'Schachtar Donezk','Spartak Moskva':'Spartak Moskau','CSKA Moskva':'ZSKA Moskau','Liverpool FC':'FC Liverpool','Arsenal FC':'FC Arsenal','Chelsea FC':'FC Chelsea','Everton FC':'FC Everton','Fulham FC':'FC Fulham','Watford FC':'FC Watford','Burnley FC':'FC Burnley','Wimbledon FC':'FC Wimbledon','Middlesbrough FC':'FC Middlesbrough','Southampton FC':'FC Southampton','Sunderland AFC':'AFC Sunderland','Viktoria Plzeň':'Viktoria Pilsen','Legia Warszawa':'Legia Warschau','Club Brugge KV':'FC Brügge','Celtic FC':'Celtic Glasgow','Girondins Bordeaux':'Girondins Bordeaux','Olympiakos Piraeus':'Olympiakos Piräus','SL Benfica':'Benfica Lissabon','Sporting CP':'Sporting Lissabon','Zenit St. Petersburg':'Zenit St. Petersburg','FC Basel 1893':'FC Basel','Olympique Lyonnais':'Olympique Lyon','AS Monaco':'AS Monaco','Barnsley FC':'FC Barnsley','Portsmouth FC':'FC Portsmouth'}
PLS={'Arsenal FC':[(2005,'Highbury, London'),(9999,'Emirates Stadium, London')],'Aston Villa':'Villa Park, Birmingham','Birmingham City':"St Andrew's, Birmingham",'Blackburn Rovers':'Ewood Park, Blackburn','Bolton Wanderers':[(1996,'Burnden Park, Bolton'),(9999,'Reebok Stadium, Bolton')],'Burnley FC':'Turf Moor, Burnley','Chelsea FC':'Stamford Bridge, London','Coventry City':'Highfield Road, Coventry','Crystal Palace':'Selhurst Park, London','Derby County':[(1996,'Baseball Ground, Derby'),(9999,'Pride Park, Derby')],'Everton FC':'Goodison Park, Liverpool','Fulham FC':[(2001,'Craven Cottage, London'),(2003,'Loftus Road, London'),(9999,'Craven Cottage, London')],'Ipswich Town':'Portman Road, Ipswich','Leeds United':'Elland Road, Leeds','Leicester City':[(2001,'Filbert Street, Leicester'),(2010,'Walkers Stadium, Leicester'),(9999,'King Power Stadium, Leicester')],'Liverpool FC':'Anfield, Liverpool','Manchester City':[(2002,'Maine Road, Manchester'),(2010,'City of Manchester Stadium'),(9999,'Etihad Stadium, Manchester')],'Manchester United':'Old Trafford, Manchester','Middlesbrough FC':[(1994,'Ayresome Park, Middlesbrough'),(9999,'Riverside Stadium, Middlesbrough')],'Newcastle United':"St James' Park, Newcastle",'Nottingham Forest':'City Ground, Nottingham','Oldham Athletic':'Boundary Park, Oldham','Queens Park Rangers':'Loftus Road, London','Sheffield United':'Bramall Lane, Sheffield','Sheffield Wednesday':'Hillsborough, Sheffield','Southampton FC':[(2000,'The Dell, Southampton'),(9999,"St Mary's Stadium, Southampton")],'Stoke City':'Britannia Stadium, Stoke','Sunderland AFC':[(1996,'Roker Park, Sunderland'),(9999,'Stadium of Light, Sunderland')],'Swindon Town':'County Ground, Swindon','Tottenham Hotspur':[(2016,'White Hart Lane, London'),(2017,'Wembley, London'),(9999,'Tottenham Hotspur Stadium, London')],'Watford FC':'Vicarage Road, Watford','West Bromwich Albion':'The Hawthorns, West Bromwich','West Ham United':[(2015,'Upton Park, London'),(9999,'London Stadium')],'Wigan Athletic':[(2008,'JJB Stadium, Wigan'),(9999,'DW Stadium, Wigan')],'Wimbledon FC':'Selhurst Park, London','Wolverhampton Wanderers':'Molineux, Wolverhampton','AFC Bournemouth':'Vitality Stadium, Bournemouth'}
CLS={'AC Milan':'San Siro, Mailand','Inter':'San Siro, Mailand','ACF Fiorentina':'Stadio Artemio Franchi, Florenz','AS Monaco':'Stade Louis II, Monaco','AS Roma':'Stadio Olimpico, Rom','Lazio Roma':'Stadio Olimpico, Rom','Arsenal FC':PLS['Arsenal FC'],'Aston Villa':'Villa Park, Birmingham','Atlético Madrid':[(2016,'Vicente Calderón, Madrid'),(9999,'Metropolitano, Madrid')],'Bayer Leverkusen':'BayArena, Leverkusen','Bayern München':[(2004,'Olympiastadion, München'),(9999,'Allianz Arena, München')],'Borussia Dortmund':'Westfalenstadion, Dortmund','Celtic FC':'Celtic Park, Glasgow','Chelsea FC':'Stamford Bridge, London','Club Brugge KV':'Jan-Breydel-Stadion, Brügge','Dinamo Kiev':'Olympiastadion, Kiew','FC Barcelona':[(2022,'Camp Nou, Barcelona'),(2024,'Olympiastadion, Barcelona'),(9999,'Camp Nou, Barcelona')],'FC Basel 1893':'St. Jakob-Park, Basel','FC København':'Parken, Kopenhagen','FC Porto':[(2003,'Estádio das Antas, Porto'),(9999,'Estádio do Dragão, Porto')],'Galatasaray':'Ali Sami Yen Spor Kompleksi, Istanbul','Hamburger SV':'Volksparkstadion, Hamburg','Juventus':[(2005,'Stadio delle Alpi, Turin'),(9999,'Juventus Stadium, Turin')],'Legia Warszawa':'Stadion Wojska Polskiego, Warschau','Liverpool FC':'Anfield, Liverpool','Manchester City':PLS['Manchester City'],'Manchester United':'Old Trafford, Manchester','Newcastle United':"St James' Park, Newcastle",'Olympique Lyonnais':'Stade de Gerland, Lyon','PSV Eindhoven':'Philips Stadion, Eindhoven','Paris Saint-Germain':'Parc des Princes, Paris','RB Leipzig':'Red Bull Arena, Leipzig','RSC Anderlecht':'Constant-Vanden-Stock-Stadion, Brüssel','Real Madrid':'Santiago Bernabéu, Madrid','SL Benfica':'Estádio da Luz, Lissabon','SSC Napoli':'Stadio Diego Armando Maradona, Neapel','Sevilla FC':'Sánchez Pizjuán, Sevilla','Sturm Graz':'Arnold-Schwarzenegger-Stadion, Graz','Tottenham Hotspur':PLS['Tottenham Hotspur'],'Valencia CF':'Mestalla, Valencia','Viktoria Plzeň':'Doosan Arena, Pilsen','FC Schalke 04':'Veltins-Arena, Gelsenkirchen','AFC Ajax':'Johan-Cruyff-Arena, Amsterdam','CSKA Moskva':'Luschniki, Moskau'}
FIN={'1994':'Olympiastadion, Athen','1997':'Olympiastadion, München','1998':'Amsterdam Arena, Amsterdam','1999':'Camp Nou, Barcelona','2000':'Stade de France, Saint-Denis','2002':'Hampden Park, Glasgow','2005':'Atatürk-Olympiastadion, Istanbul','2006':'Stade de France, Saint-Denis','2007':'Olympiastadion, Athen','2008':'Luschniki, Moskau','2009':'Stadio Olimpico, Rom','2010':'Santiago Bernabéu, Madrid','2011':'Wembley, London','2012':'Allianz Arena, München','2013':'Wembley, London','2014':'Estádio da Luz, Lissabon','2015':'Olympiastadion, Berlin','2016':'San Siro, Mailand','2017':'Millennium Stadium, Cardiff','2018':'Olympiastadion, Kiew','2019':'Metropolitano, Madrid'}
SPEC={'2021-02-23':'Arena Națională, Bukarest','2021-04-13':'Sánchez Pizjuán, Sevilla','2020-10-21':'Alfredo-Di-Stéfano-Stadion, Madrid','2020-11-03':'Alfredo-Di-Stéfano-Stadion, Madrid'}
def stad(o,rd):
    y=int(o['s'][:4])
    if rd=='Finale' and o['k']=='cl': return FIN[o['d'][:4]]
    if o['k']=='cl' and o['d'] in SPEC and o['h'] in('Atlético Madrid','Chelsea FC','Real Madrid'): return SPEC[o['d']]
    x=(CLS if o['k']=='cl' else PLS).get(o['h'])
    if isinstance(x,list): x=next(n for l,n in x if y<=l)
    return x
WD=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag']
ICON={('Zinédine Zidane','2002-05-15'),('Cristiano Ronaldo','2018-04-03'),('Ole Gunnar Solskjær','1999-05-26'),('Gareth Bale','2018-05-26'),('Lionel Messi','2011-04-27'),('Sergio Ramos','2014-05-24'),('Didier Drogba','2012-05-19'),('Divock Origi','2019-05-07'),('Steven Gerrard','2004-12-08'),('Andrés Iniesta','2009-05-06'),('David Beckham','1996-08-17'),('Dennis Bergkamp','1997-08-27'),('Paolo Di Canio','2000-03-26'),('Wayne Rooney','2002-10-19'),('Thierry Henry','2002-11-16'),('Thierry Henry','2004-04-09'),('Wayne Rooney','2011-02-12'),('Papiss Demba Cissé','2012-05-02'),('Vincent Kompany','2019-05-06'),('Mo Salah','2017-12-10'),('Mohamed Salah','2017-12-10'),('Emre Can','2017-05-01'),('Alisson','2021-05-16'),('Alisson Becker','2021-05-16'),('Alejandro Garnacho','2023-11-26'),('Olivier Giroud','2017-01-01'),('Brian Deane','1992-08-15'),('Éric Cantona','1994-08-01')}
BIG={'Manchester United','Liverpool FC','Arsenal FC','Chelsea FC','Manchester City','Tottenham Hotspur','Everton FC'}
def rar(o,rd):
    late=int(re.match(r'\d+',o['m'])[0])>=88
    if (o['n'],o['d']) in ICON: return 'iconic'
    if o['k']=='cl': return {'Finale':'legendary','Halbfinale':'epic','Viertelfinale':'epic','Achtelfinale':'rare'}.get(rd,'rare' if late else 'common')
    b=o['h'] in BIG and o['a'] in BIG
    return 'epic' if b and late else 'rare' if b or late else 'common'
NM={'Alisson':'Alisson Becker','Portillo':'Javier Portillo','Belletti':'Juliano Belletti','Mo Salah':'Mohamed Salah','Mariano':'Mariano Díaz','Morten Pedersen':'Morten Gamst Pedersen','Papiss Demba Cissé':'Papiss Cissé','Thiago':'Thiago Alcântara','Jay Jay Okocha':'Jay-Jay Okocha','Robert Pirés':'Robert Pirès','Éric Cantona':'Eric Cantona'}
out=[]
for k,pre in(('cl','UCL'),('pl','EPL')):
    L=sorted([o for o in X if o['k']==k],key=lambda o:(o['d'],int(re.match(r'\d+',o['m'])[0]),o['n']))
    for i,o in enumerate(L,1):
        tm,rd=info(o)
        if k=='cl' and rd=='Finale' and not tm: tm='20:45'
        if (o['n'],o['d'])==('Steven Gerrard','2004-12-08'): rd='Gruppenphase'
        if k=='cl' and rd is None: print('RUNDE?',o['n'],o['d'],o['h'],o['a'])
        st=stad(o,rd)
        if not st: print('STADION?',o['h'],o['d'])
        d=dt.date.fromisoformat(o['d']);opp=o['a'] if o['team']==o['h'] else o['h']
        s=o['s'][:4]+'/'+o['s'][7:9]
        m=o['m'].replace(' ','')
        out.append(dict(id=f'{pre}-{i:05d}',k=k,r=rar(o,rd),n=NM.get(o['n'],o['n']),v=DE.get(o['team'],o['team']),g=DE.get(opp,opp),h=DE.get(o['h'],o['h']),a=DE.get(o['a'],o['a']),st=f"{o['gh']}:{o['ga']}",s=s,m=(m.replace('+','.+') if '+' in m else m+'.'),d=o['d'],w=WD[d.weekday()],z=tm or '',o=st or '',rd=rd or 'Premier League',vid=o['vid'],ts=o['t'],ch=o['ch'],e=1 if o['emb'] else 0))
# IDs mischen: die Nummer darf die zeitliche Reihenfolge nicht verraten
import random
for k,pre in(('cl','UCL'),('pl','EPL')):
    L=[x for x in out if x['k']==k];ix=list(range(1,len(L)+1));random.Random('torkarten-'+k).shuffle(ix)
    for x,i in zip(L,ix): x['id']=f'{pre}-{i:05d}'
out.sort(key=lambda x:(x['k'],x['id']))
for x in out:
    v=x['vid'];x['te']=x['ts']+14 if x['ch']=='Premier League' else x['ts']+9 if v=='rOLu1Xdg4ys' else {'BE5jRBS9gTE':590,'eOdW6eOGBWo':200,'ZWYGRehfmR4':468,'U3_EgMWsM6Q':163,'iVSbEVjD8E4':72,'buoMlAshKXQ':96}.get(v,0)
json.dump(out,open('deck.json','w'),ensure_ascii=False,indent=0)
for k in('cl','pl'):
    L=[x for x in out if x['k']==k];print(k,len(L),'einbettbar',sum(x['e'] for x in L),'mit anstoß',sum(bool(x['z']) for x in L),Counter(x['r'] for x in L),Counter(x['s'][:4] for x in L).most_common(40),Counter(x['rd'] for x in L))
print(Counter(x['n'] for x in out).most_common(8))
