#!/usr/bin/env python3
"""Test de survie de Gendargotchi : simule 21 jours de phase 3 (GD, GM, GR, rebelle)
avec un joueur qui n'ouvre le jeu que 2 fois par jour (matin et soir, ou seulement le soir). Échoue si une recrue disparaît.
Usage : python3 tests/survie.py [index.html]"""
import sys,json,os,re,tempfile
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),'..','index.html')
DAYS=21;SCHED={'matin+soir':[7.6,21.5],'soir':[19,22]}
html=open(SRC,encoding='utf8').read()
html=html.replace('let S=null, events=[];','let S=null, events=[];window.__T=c=>eval(c);',1)
html=html.replace('<head>','<head><script>window.__VT=null;const __dn=Date.now.bind(Date);Date.now=()=>window.__VT??__dn();</script>',1)
html=re.sub(r"const rpc=\(fn,args\)=>",r"const rpc=(fn,args)=>window.__OFF?Promise.resolve({data:null}):",html,count=1)
tmp=tempfile.NamedTemporaryFile('w',suffix='.html',delete=False,encoding='utf8');tmp.write(html.replace('<head>','<head><script>window.__OFF=1</script>',1));tmp.close()
CHROME=next((p for p in ['/usr/bin/google-chrome','/usr/bin/chromium'] if os.path.exists(p)),None)
SETUP="""(()=>{const t0=new Date('2026-12-01T08:00:00+01:00').getTime();window.__VT=t0;
  S=newGame();S.t=t0;S.stage='gav';S.born=t0-40*D;S.hatch=100;S.name='Test';S.sex='M';S.lastSeen=t0;S.lastSport=t0;
  S.kind='%s'==='REB'?4:1;
  if('%s'==='REB'){S.stage='autre';S.end=null;S.derive=null;S.autreStart=t0;S.rep=20;S.discr=50;S.motiv=70;S.casier=0;}else{S.sub='%s';startService(S);}
  S.careerTip=1;S.campIntro=1;start(S);hideHome();events=[];closeSheet();
  window.toast=()=>{};window.fx=()=>{};window.sfx=()=>{};window.runTests=()=>{};window.sportGame=()=>{};window.tagGame=()=>{};window.banGame=()=>{};})()"""
VISIT="""(()=>{const t=new Date('2026-12-01T00:00:00+01:00').getTime()+%d*D+%s*H;window.__VT=t;tick();events=[];closeSheet();
  const s=S;if(s.stage!=='service'&&s.stage!=='autre')return {st:s.stage,end:s.end,log:s.log.slice(-3).map(l=>l.txt)};
  const A=a=>{try{act(a);}catch(e){}closeSheet();},O=o=>{try{option(o);}catch(e){}closeSheet();},C=ctxOf(s),hr=%s;
  if(s.gavUntil>s.t)return {st:s.stage};
  if(s.sleeping&&hr<21){A('sleep');O('wakeYes');}
  if(C==='grDuty'){if(s.food<40||s.sick)A('releve');if(s.food<40)O('eat:popote');A('impassible');if(s.tenue<50)A('rectif');}
  else{if(s.food<70){if(C.startsWith('gm_')&&C!=='gm_rf')A('ration');else O('eat:popote');}
    if(s.sick)A('heal');if(s.moral<70){if(C.startsWith('gm_'))A('famille');else O(hr>=18?'fun:collegues':'fun:famille');}
    if(s.tenue<60)A(C==='gm_mo'?'equip':'wash');if(s.stage==='service'&&s.motiv<70)O(s.moral>=40?'talk:career':'talk:praise');
    if(s.stage==='service'&&hr<12){s.ctrlPick=1;A('patrol');}if(hr>=20.5&&!s.sleeping)A('sleep');}
  return {st:s.stage};})()"""
def run(arg):
  sub,sk=arg;HOURS=SCHED[sk]
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+tmp.name);pg.wait_for_timeout(2000);E=lambda c:pg.evaluate("c=>__T(c)",c)
    E(SETUP%(sub,sub,sub));res=None
    for d in range(DAYS):
      for h in HOURS:
        r=E(VISIT%(d,h,h))
        if r['st'] not in ('service','autre'):res=(d,r);break
      if res:break
    b.close();return sub+' ('+sk+')',res,errs
ok=True
with ThreadPoolExecutor(2) as ex:
  for sub,res,errs in ex.map(run,[(u,k) for k in SCHED for u in ['GD','GM','GR','REB']]):
    if res or errs:ok=False
    print(('❌' if res or errs else '✅'),sub,'survit %d jours'%DAYS if not res else 'perdu au jour %d : %s'%(res[0],json.dumps(res[1],ensure_ascii=False)),('erreurs JS : '+'; '.join(errs[:2])) if errs else '')
os.unlink(tmp.name);sys.exit(0 if ok else 1)
