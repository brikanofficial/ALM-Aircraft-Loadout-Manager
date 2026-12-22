import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import csv,json,collections,os
from lib import *
r=list(csv.DictReader(open(ALM+'/research/limits.csv',encoding='utf-8')))
a=json.load(open(ALM+'/build/scan/aircraft.json'))
lay={}
for x in a: lay[os.path.basename(x['file'])[:-4]]=x.get('layer_title') or x.get('layer')
V=collections.OrderedDict()
for x in r:
    v=V.setdefault(x['real_type_variant'],{'variant':x['real_type_variant'],'files':[],'mods':[],'limits_mtow':x['mtow_kg']})
    v['files'].append(x['aircraft_file']); m=lay.get(x['aircraft_file'],'?')
    if m not in v['mods']: v['mods'].append(m)
extra={'ara_b-707':'Boeing 707','civ_707':'Boeing 707','civ_c340':'Cessna 340','civ_dc-10':'McDonnell Douglas DC-10','civ_e100':'E100 (civil)','civ_h700':'Hawker 700','civ_il-18':'Il-18','civ_il-62':'Il-62','civ_tu-154':'Tu-154','civ_v35':'Beechcraft V35 Bonanza','fr_camcopters':'Camcopter S-100','fr_vsr700':'VSR700','plan_kj-600':'KJ-600','pol_mi4me':'Mi-4ME','raf_sc-7':'Short SC.7 Skyvan','sov_mi4a':'Mi-4A','sov_mi4m':'Mi-4M','sov_mi4ps':'Mi-4PS','sov_mig19s':'MiG-19S','usaf_vc-137c':'VC-137C','usn_e-2c':'E-2C Hawkeye','usn_e-2d':'E-2D Advanced Hawkeye','wp_p-42_rldn':'Su-27 P-42 record aircraft','wp_yak-44':'Yak-44'}
for f,n in extra.items():
    if n in V: V[n]['files'].append(f); continue
    ff=[x for x in a if os.path.basename(x['file'])[:-4]==f]
    V[n]={'variant':n,'files':[f],'mods':[ff[0].get('layer_title')] if ff else ['?'],'limits_mtow':'','extra':True}
json.dump(list(V.values()),open(ROOT+'/variants.json','w'),indent=1,ensure_ascii=False)
print(len(V))
