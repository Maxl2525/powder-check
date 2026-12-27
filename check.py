import json,math,sys,urllib.request
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
A=[["Spitzingsee",47.6622,11.8653,1332,47.6622,11.8563,1490,1080,1650],["Sudelfeld",47.6598,12.0436,1245,47.6598,12.0346,1493,800,1563],["Brauneck",47.6702,11.5248,1286,47.6642,11.5248,1533,700,1555],["Christlum",47.5093,11.6611,1410,47.4973,11.6521,1803,930,1800],["Rofan",47.4356,11.763,1464,47.4416,11.763,1817,970,1840],["Ski Juwel",47.3612,11.9409,1522,47.3612,11.9229,2078,670,2025],["SkiWelt Wilder Kaiser",47.471,12.2042,1467,47.465,12.2042,1811,620,1957],["Steinplatte",47.6042,12.5621,1435,47.6042,12.5801,1837,750,1869],["St. Johann",47.4907,12.4283,1332,47.4787,12.4283,1706,670,1700],["Spieljoch",47.3303,11.8072,1544,47.3243,11.7892,1986,650,2050],["KitzSki",47.4189,12.3679,1530,47.4009,12.3679,1922,800,2000],["Fieberbrunn",47.4428,12.5401,1572,47.4308,12.5311,2047,800,2020],["Garmisch-Classic",47.4464,11.0666,1486,47.4464,11.0306,2046,720,2050],["Nordkette",47.3015,11.3697,1580,47.3135,11.3787,2263,860,2256],["Hochfügen / Hochzillertal",47.2696,11.7672,1761,47.2696,11.7402,2362,560,2500],["Zillertal Arena",47.2485,12.0402,1747,47.2545,11.9772,2460,580,2500],["Mayrhofen",47.1628,11.8087,1768,47.1928,11.7637,2446,630,2500],["Axamer Lizum",47.183,11.2725,1982,47.183,11.2815,2315,1580,2340],["Zugspitze",47.4272,10.9953,2351,47.4212,10.9953,2709,2000,2720],["Leogang",47.4086,12.7203,1544,47.4026,12.7023,1887,800,2096],["Saalbach Hinterglemm",47.36,12.649,1574,47.366,12.622,2018,1003,2096],["Hintertux",47.0839,11.6812,2315,47.0659,11.6812,3153,1500,3250],["Stubaier Gletscher",46.9991,11.133,2458,46.9811,11.106,3140,1750,3210],["Kitzsteinhorn",47.17,12.7055,1993,47.188,12.6875,3099,911,3029]]
API='https://dataset.api.hub.geosphere.at/v1/timeseries/';MIN=15;TZ=ZoneInfo('Europe/Berlin')
PTS=''.join(f'&lat_lon={a[1]},{a[2]}&lat_lon={a[4]},{a[5]}' for a in A)
get=lambda u:json.load(urllib.request.urlopen(API+u+PTS,timeout=90))
ts=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
def near(d,la,lo):
    f=min(d['features'],key=lambda f:(f['geometry']['coordinates'][0]-lo)**2+(f['geometry']['coordinates'][1]-la)**2)
    return {k:v['data'] for k,v in f['properties']['parameters'].items()}
def run(h):
    cm=rain=melt=sw=st=cap=gust=0;why=''
    for T,p,g in h:
        if p>=.1:
            if T>.3:
                rain+=p
                if rain>=1:cm=0;why='Regen'
            elif T>-2 or (cm>=5 and sw and T>=-3 and T-st/sw>=1.5):
                cap+=p
                if cap>=3:cm=0;why='Deckel/schwer';sw=st=cap=0
            else:
                cm+=p*(1.3 if T<-8 else 1 if T<-3 else .7);sw+=p;st+=p*T
                if cm>=MIN:rain=0
        melt=melt+1 if T>1 else 0
        if melt>=3 and cm>0:cm=0;why='Waerme'
        gust=max(gust,g)
    return round(cm),why,round(gust)
now=datetime.now(timezone.utc);f=lambda d:d.strftime('%Y-%m-%dT%H:%M')
P=get(f'historical/inca-v2-1h-1km?parameters=2t,tp&start={f(now-timedelta(hours=48))}&end={f(now)}')
F=get('forecast/ensemble-v2-1h-1km?parameters='+','.join(f'{k}_p{q}' for k in('snowlmt','tp','2t') for q in(10,50,90))+',10fg_p90')
PT=[ts(t) for t in P['timestamps']];FT=[ts(t) for t in F['timestamps']]
print('Prognoselauf',F.get('reference_time'))
for d in(1,2):
    end=(now.astimezone(TZ)+timedelta(days=d)).replace(hour=9,minute=0,second=0,microsecond=0);print('\n== Morgen 9 Uhr am',end.strftime('%a %d.%m.'));out=[]
    for n,la,lo,z1,la2,lo2,z2,zl,zh in A:
        a,b,c,e=near(P,la,lo),near(P,la2,lo2),near(F,la,lo),near(F,la2,lo2);R={}
        for nm,q,pq in(('warm',90,50),('mittel',50,50),('kalt',10,90)):
            R[nm]=[]
            for z in range(max(1000,math.ceil(zl/100)*100),zh+1,100):
                at=lambda m,o:m+(o-m)*min(1.3,max(-1.5,(z-z1)/(z2-z1))) if z2-z1>250 else m-.0065*(z-z1)
                up=z>(z1+z2)/2;h=[];last=None
                for i,t in enumerate(PT):
                    v=(a['2t'][i],b['2t'][i],a['tp'][i],b['tp'][i])
                    if None in v:continue
                    h.append((at(v[0],v[1]),v[3] if up else v[2],0));last=t
                for i,t in enumerate(FT):
                    if (last and t<=last) or t>end:continue
                    T=at(c[f'2t_p{q}'][i] or 0,e[f'2t_p{q}'][i] or 0);s=e if up else c;p=s[f'tp_p{pq}'][i] or 0
                    if p>=.1:T=max(T,((c[f'snowlmt_p{q}'][i] or 0)+80-z)*.0065)
                    h.append((T,p,(s['10fg_p90'][i] or 0)*3.6))
                R[nm].append((z,)+run(h))
        def frm(r):
            o=None
            for x in reversed(r):
                if x[1]<MIN:break
                o=x[0]
            return o
        lv,v,z=next(((l,v,frm(R[k])) for l,v,k in((3,'POWDER','warm'),(2,'POWDER MOEGLICH','mittel'),(1,'WACKELIG','kalt')) if frm(R[k])),(0,'KEIN POWDER',None))
        top=R['mittel'][-1];rz=[x[0] for x in R['mittel'] if x[2]=='Regen']
        out.append((lv,top[1],f"{n}: {v}{f' ab {z} m' if z else ''} | Gipfel {top[1]} cm trocken{', Problem oben: '+top[2] if top[2] and not lv else ''} | Regen bis {max(rz) if rz else '-'} m | Boeen {top[3]} km/h"))
    print('\n'.join(x[2] for x in sorted(out,reverse=True)))
