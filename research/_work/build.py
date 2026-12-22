import sys,re,os,csv,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from variants2 import V
import extras
R='..'
# v1 (read from tsv)
for line in open('v1.tsv'):
    f=line.rstrip('\n').split('\t')
    if len(f)>4 and f[4].startswith('http'): f.insert(4,'')
    k,name,mt,em,ext,url,conf,note=f[:8]
    V[k]=dict(name=name,mtow=mt,empty=em,ext=ext,url=url,conf=conf,note=note)
# mapping: (regex, key, conf_override or None, note_add)
M=[]
def m(pat,key,conf=None,note=''): M.append((re.compile(pat),key,conf,note))
# specific first
m(r'ch_p-3ach','p3ach'); m(r'ch_p-3a|spa_p-3a','p3a'); m(r'ara_p-3b','p3b')
m(r'raaf_ap-3c','ap3c'); m(r'rcaf_cp-140.*|rcaf_ep-140b','cp140'); m(r'usn_p-3c|rok_p-3c','p3c')
m(r'usn_p-8a|raaf_p8|rnzaf_p8','p8a'); m(r'usn_p-2h','p2h'); m(r'usn_s-3[ab]','s3'); m(r'usn_s-2e','s2e'); m(r'mm_s-2f_tracker','s2f')
m(r'rcaf_cp-107.*','argus')
m(r'usn_f-14a|iriaf_f-14a','f14a'); m(r'usn_f-14b','f14b')
m(r'usn_fa-18[acd].*|usn_fa-18a\+|usn_fa-18c\(n\)|raaf_fa-18a.*|rcaf_cf-18|spa_f-18a','f18ad')
m(r'spa_f-18m','f18ad','low','EF-18M/C.15M is the upgraded Hornet; sibling F/A-18A-D figure.')
m(r'usn_fa-18[ef].*|raaf_fa-18f','f18ef'); m(r'rcaf_ef-188b','ea18g','low','EF-188B appears to be a fictional/proposed Canadian Growler-type; EA-18G figure used.')
m(r'usn_ea-18g.*|raaf_ea-18g.*','ea18g')
m(r'usaf_f-15c','f15c'); m(r'usaf_f-15a','f15a'); m(r'rok_f15k','f15k')
m(r'ch_f-16|rok_kf16','f16c50'); m(r'ch_f-16_mlu','f16am')
m(r'usaf_f-5a','f5a'); m(r'ch_f-5e|rok_f5e|usaf_f-5e','f5e')
m(r'usaf_f-4d|iriaf_f-4d','f4d'); m(r'usaf_f-4e|iriaf_f-4e|rok_f4e|iaf_f-4e_kurnass','f4e'); m(r'spa_f-4c','f4c'); m(r'usn_f-4j','f4j'); m(r'jasdf_f-4ej','f4j_ej')
m(r'usn_a-4e|idn_a-4e','a4e'); m(r'usn_a-4f','a4f'); m(r'ara_a-4[pq]|arg_a-4[pq]_new','a4b')
m(r'idf_a-4h','a4e','low','A-4H is the Israeli A-4E-derived model; A-4E figure used.')
m(r'ran_a-4.*|rnzaf_a-4.*','a4f','low','A-4G/K/AU are A-4F-derived (theworldwars.net, opened); A-4F figure used.')
m(r'usn_a-6e','a6e'); m(r'usn_a-7e','a7e'); m(r'usn_a-3b','a3b'); m(r'usn_ea-6b','ea6b'); m(r'raaf_f-111c.*','f111c')
m(r'usaf_b-52d','b52d'); m(r'usaf_b-52g','b52g'); m(r'usaf_c-130','c130'); m(r'.*a400m.*','a400m')
m(r'usn_f-35c.*','f35c'); m(r'usmc_f-35b.*|ran_f-35b.*|jasdf_f-35b','f35b'); m(r'raaf_f-35a.*|rok_f35a','f35a')
m(r'.*rafale_b.*','rafale_b'); m(r'.*rafale_c.*','rafale_c'); m(r'.*rafale_m.*','rafale_m')
m(r'fr_m2kc_.*|bre_m2kc_rdi','m2kc'); m(r'bre_m2kb|eaf_m2kbm|gre_m2kbg','m2kb'); m(r'eaf_m2kem|gre_m2keg|uae_m2k_ead|fap_m2kp|fap_m2kdp','m2ke')
m(r'fr_m2kd.*|uae_m2k_dad','m2kd'); m(r'fr_m2k-5f|ukr_m2k-5f|gre_m2k-5.*|qeaf_.*|tw_m2k.*','m2k5'); m(r'uae_m2k-9.*','m2k9')
m(r'iaf_m2k.*','m2ki'); m(r'uae_m2k_rad','m2krad')
m(r'fr_f1[ace]|spa_f1[ce]','f1'); m(r'fr_super_etendard','setd'); m(r'fr_mirage_iii','mirage3'); m(r'spa_mirage_iii','mirage3e')
m(r'ch_mirage_v.*','mirage5'); m(r'ara_dagger','dagger'); m(r'spa_ef2000','typhoon')
m(r'am_tornado_adv','tornado_adv'); m(r'am_tornado_.*','tornado_ids'); m(r'am_f104g|spa_f104g','f104g'); m(r'am_f104s.*','f104s')
m(r'mm_av-8b_plus|spa_av-8b.*|usmc_av-8b\+','av8bp'); m(r'spa_av-8a|usmc_av-8a','av8a'); m(r'raf_gr[13]','harrier_gr3'); m(r'rn_frs1','frs1'); m(r'ms_p1154','p1154')
m(r'mr_gripen_jas39e','gripen_e'); m(r'mr_gripen_jas39[ac]','gripen_c'); m(r'mr_viggen_.*','viggen'); m(r'fin_j35fs|swe_j35f','draken')
m(r'swe_a32a|swe_j32[be]','lansen'); m(r'swe_j29f','tunnan')
m(r'ara_pucara','pucara'); m(r'ara_p-95','emb111'); m(r'fab_c-95','c95'); m(r'raaf_n22|raaf_searchmaster_b','nomad'); m(r'raaf_searchmaster_l','nomadl')
m(r'ch_canberra|rn_canberra','canberra'); m(r'raf_vulcan','vulcan'); m(r'raf_victor','victor'); m(r'rn_nimrod.*','nimrod'); m(r'mm_br1150','atlantic')
m(r'ch_shu_16b_albatros','hu16'); m(r'jasdf_t-2','t2'); m(r'jasdf_f-1','f1jp'); m(r'jmsdf_ps-1','ps1'); m(r'rok_fa50','fa50'); m(r'rok_kf21','kf21')
m(r'kaloija_yak-38m1','yak38m1'); m(r'wp_yak-38','yak38')
m(r'wp_mig-17.*|pla_j-5|pla_f-5|wp_lim-6','mig17'); m(r'wp_mig-21(bis.*)?|fi_mig-21bis','mig21bis'); m(r'wp_mig-21(mf|sm|pfm)','mig21mf'); m(r'fi_mig-21f','mig21f')
m(r'wp_mig-23mld','mig23mld'); m(r'wp_mig-23(ml|mla)','mig23ml'); m(r'wp_mig-23(m|mf|ms|a)','mig23m'); m(r'wp_mig-25(p|pd)','mig25p'); m(r'wp_mig-25.*','mig25o')
m(r'wp_mig-27','mig27'); m(r'wp_mig-28','mig28'); m(r'wp_su-15','su15'); m(r'wp_su-24a','su24a'); m(r'wp_su-24m','su24m'); m(r'wp_su-24km','su24mk')
m(r'wp_su-27sm','su27sm'); m(r'wp_su-27km|wp_su-27ku|wp_su-27kub','su27kub'); m(r'wp_su-27','su27'); m(r'wp_su-33|yns_su-33|wp_su-27k','su33')
m(r'wp_su-30m','su30pu'); m(r'wp_su-30mkk','su30mkk'); m(r'wp_su-30sm','su30sm'); m(r'wp_su-35s','su35s'); m(r'wp_su-47k','su47')
m(r'wp_taifun.*','taifun'); m(r'wp_p-42','p42'); m(r'wp_tu-142m','tu142'); m(r'wp_tu-16k?','tu16'); m(r'wp_tu-22m2','tu22m2'); m(r'sov_tu22b','tu22b'); m(r'sov_tu22kd','tu22kd')
m(r'wp_il-38','il38'); m(r'sov_be12.*','be12'); m(r'sov_il28.*','il28'); m(r'sov_il102','il102'); m(r'sov_yak28.*','yak28p'); m(r'sov_m4','m4')
m(r'plaaf_j-7e','j7mg'); m(r'plaaf_j-7ii.*|pla_j-7c','j7o'); m(r'plaaf_j-8.*|plaaf_jz-8f','j8'); m(r'plaaf_j-10a','j10a'); m(r'plaaf_j-10c','j10c')
m(r'plaaf_j-11$|plaaf_j-11a','j11a'); m(r'plaaf_j-11b.*','j11b'); m(r'plaaf_j-16.*','j16'); m(r'plan_j-15.*','j15'); m(r'plan_j-35','j35'); m(r'pla_q-5.*','q5')
m(r'pla_h-6[ad]|plaaf_h-6j','h6a'); m(r'plaaf_h-6[kn].*','h6k'); m(r'plan_sh-5','sh5'); m(r'plan_y-8fq','y8'); m(r'plan_y-9fq','y9')
# helicopters
m(r'usn_sh-60b.*|spa_sh-60b.*','sh60b'); m(r'usn_sh-60f|usn_hh-60h','sh60f'); m(r'ran_s-70b-2_seahawk','s70b2'); m(r'usn_mh-60[rs].*|dk_mh-60r|hn_mh-60r|ran_mh-60r|rok_mh60','mh60r')
m(r'jmsdf_sh-60j','sh60j'); m(r'jmsdf_sh-60k','sh60k'); m(r'ran_uh-60m','uh60m')
m(r'ara_s-61t','s61t'); m(r'ara_s-61d.*|spa_sh-3d|irina_sh-3d|mm_sh-3.*','sh3d'); m(r'usn_sh-3h','sh3h'); m(r'jmsdf_hss-2','hss2')
m(r'rn_sea_king.*','seaking5'); m(r'rcaf_ch-124.*','ch124'); m(r'rn_wessex.*','wessex'); m(r'rn_wasp_has1|rnn_ah-12a','wasp'); m(r'raf_scout_ah1','scout')
m(r'rn_lynx_has2','lynx2'); m(r'rn_sea_lynx_has3|ran_sea_lynx_3|rnn_sh-14[bc]','lynx3'); m(r'rn_sea_lynx_mk8','lynx8'); m(r'rok_mk99.*','lynxmk99'); m(r'raac_lynx_ah7','lynxah7')
m(r'rn_merlin.*|ita_sh-101a','merlin'); m(r'.*nh90.*|ita_sh90','nh90'); m(r'.*ec_665.*','tiger'); m(r'fr_ec_725','h225m')
m(r'fr_as_532l2','as532l2'); m(r'fr_as_532(l|sc)','as532'); m(r'fr_as_332f','as332f'); m(r'fr_as-565_sa','as565'); m(r'fr_sa-321.*','sa321'); m(r'fr_sa_342_gazelle','sa342')
m(r'fr_alouette_iii','sa316'); m(r'ch_sa-319|fr_sa-319','sa319'); m(r'fr_alouette_ii','alouette2')
m(r'.*ab212.*','ab212'); m(r'mm_ab47j','ab47j'); m(r'iaf_md500','md500a'); m(r'iqaf_md500|spa_md500','md500')
m(r'adf_ah-64e','ah64e'); m(r'raac_ah_mk_1','ah64ah1'); m(r'spa_ah-1g','ah1g'); m(r'iriaf_ah-1j','ah1j'); m(r'usmc_ah-1t','ah1t'); m(r'usmc_ah-1w.*','ah1w'); m(r'usmc_uh-1y','uh1y')
m(r'usn_sh-2f','sh2f'); m(r'usn_qh-50[cd]','qh50'); m(r'spa_s-55','s55b'); m(r'fr_mq-9a','mq9'); m(r'fr_h700','h700'); m(r'usn_v-19a','v19')
m(r'wp_ka-25','ka25'); m(r'wp_ka-27|plan_ka-28','ka27'); m(r'wp_ka-29','ka29'); m(r'wp_mi-14','mi14'); m(r'sov_mi8tv','mi8'); m(r'sov_mi24d','mi24'); m(r'pol_mi2urn','mi2')
m(r'pla_z-8','z8'); m(r'plan_z-9.*','z9'); m(r'plan_z-18fa','z18'); m(r'plan_z-20f','z20')

m(r'wp_tu-95rt','tu95'); m(r'sov_mi6','mi6'); m(r'sov_mi26','mi26'); m(r'usaf_c-141b','c141b'); m(r'usaf_e-3a|ch_e3d','e3'); m(r'usaf_kc-10','kc10'); m(r'usaf_sr-71a','sr71')
m(r'ch_kc135','kc135'); m(r'usaf_hh-3','hh3'); m(r'usmc_ch-46e|usn_ch-46.*','ch46'); m(r'usmc_ch-53d','ch53d'); m(r'usmc_kc-130t','c130','low','KC-130T tanker; C-130H figure.')
m(r'usmc_kc-130j','kc130j'); m(r'usmc_mv-22b|jgsdf_mv-22b','mv22'); m(r'usn_ra-5c','ra5c'); m(r'.*a330_mrtt','a330mrtt'); m(r'raaf_e-7a','e7a'); m(r'jmsdf_us-1','us1')
m(r'rok_kuh1','kuh1'); m(r'rok_uh60','uh60m','low','UH-60P/KUH variant; UH-60M figure.'); m(r'fr_as-350','as350'); m(r'usaf_f-16c_blk40','f16c50','low','Block 40; same family MTOW assumed.')
m(r'usn_ep-3e.*','p3c','low','EP-3E is a P-3C-derived SIGINT aircraft.'); m(r'usn_es-3a','s3','low','ES-3A is an S-3-derived aircraft.'); m(r'usn_(eka|ka|ra)-3b','a3b','low','Tanker/recon A-3 derivative.')
m(r'ara_s-61|spa_sh-3d_aew|spa_sh-3dv1','sh3d','low','Variant of SH-3D/S-61.'); m(r'rn_sea_king_hc4|ran_seakingmk50ab','seaking5','low','Sea King derivative.'); m(r'rn_wessex_has1','wessex','low','Wessex HAS.1.')
m(r'rnn_sh-14a','lynx3','low','Dutch Lynx.'); m(r'ger_sea_lynx_mk88','lynx8','low','Sea Lynx Mk88 (Super Lynx type).'); m(r'fr_sa_342_gazelle_special_forces','sa342'); m(r'fr_sa-321ga','sa321')
m(r'fr_as_332[bm]','as332f','low','AS332 variant.'); m(r'fr_as_532c','as532','low','AS532 variant.'); m(r'.*nh90_tth.*|sp_nh90_mspt|aus_mrh90_tth','nh90')
m(r'.*a400m_tankers','a400m','low','Tanker configuration; transport MTOW.'); m(r'plaaf_kj-500a?|plaaf_y-9.*','y9','low','Y-9 airframe derivative.'); m(r'plan_z-18[jy].*','z18','low','Z-18 derivative.'); m(r'plan_z-8j','z8','low','Z-8 derivative.')
m(r'plan_ka-31','ka27','low','Ka-31 AEW; Ka-27 figure (Ka-31 is commonly quoted 12,500 kg).'); m(r'sov_il28reb','il28','low','Il-28 ECM variant.'); m(r'sov_tu22[pr]d','tu22kd','low','Tu-22 derivative.')
m(r'wp_tu-16p','tu16','low','Tu-16 derivative.'); m(r'wp_ka-25ts','ka25','low','Ka-25 derivative.'); m(r'wp_p-42_rldn|wp_yak-44|plan_kj-600','p42b'); m(r'raf_victor_k2','victor','low','Victor K.2 tanker; B.2 figure.')
m(r'ara_b-707|civ_.*|raf_sc-7|usaf_vc-137c|usn_e-2[cd]|fr_vsr700|fr_camcopters|shared_settings|aus_mrh90_tth|fi_nh90_tth','unk')

SKIP={'profile_':'not an aircraft (profile placeholder file)'}
def lookup(stem):
    for rx,k,c,n in M:
        if rx.fullmatch(stem): return k,c,n
    return None
names={l.split('\t')[0]:l.split('\t') for l in open(R+'/_names.tsv').read().splitlines()}
stems=sorted(set(f[:-5] for f in os.listdir('../../build/stations') if f.endswith('.json'))|set(names))
sheets=set(f[:-5] for f in os.listdir('../../build/stations') if f.endswith('.json'))
rows=[];unm=[]
for s in stems:
    if s in SKIP: unm.append((s,SKIP[s])); continue
    r=lookup(s)
    if not r: unm.append((s,'no mapping')); continue
    if r[0] in ('unk','p42b'): unm.append((s,'not researched (civil/transport/AEW or unidentifiable)')); continue
    k,c,n=r
    if k not in V: unm.append((s,'missing variant '+k)); continue
    d=V[k]; conf=c or d['conf']
    note=d['note']+((' '+n) if n else '')+('' if s in sheets else ' [no station sheet existed at research time]')
    disp=names.get(s,[s,'?'])[1]
    rows.append([s,d['name'],d['mtow'],d['empty'],d['ext'],d['url'],conf,('['+disp+'] ' if disp not in('?',s) else '')+note,k])
with open('../limits.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['aircraft_file','real_type_variant','mtow_kg','empty_weight_kg','max_external_load_kg','source_url','confidence','note'])
    for r in rows: w.writerow(r[:8])
from collections import Counter
print(len(stems),'files',len(rows),'rows'); print(Counter(r[6] or 'blank' for r in rows))
print('blank mtow:',sum(1 for r in rows if r[2]==''))
print('unmapped:',unm)
print('variants used:',len(set(r[8] for r in rows)))
