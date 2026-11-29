import re
MAP = {
 # Central main
 'csmt':'CSMT','mumbai csmt':'CSMT','masjid':'MSD','sandhurst road':'SNRD','byculla':'BY','chinchpokli':'CHG','currey road':'CRD','parel':'PR',
 'dadar':'DR','matunga':'MTN','sion':'SION','kurla':'CLA','vidyavihar':'VVH','ghatkopar':'GC','vikhroli':'VK','kanjur marg':'KJRD','bhandup':'BND',
 'nahur':'NHU','mulund':'MLND','thane':'TNA','kalva':'KLVA','mumbra':'MBQ','diva':'DIVA','diwa':'DIVA','kopar':'KOPR','dombivli':'DI','thakurli':'THK',
 'kalyan':'KYN','vithalwadi':'VLDI','ulhas nagar':'ULNR','ambernath':'ABH','badlapur':'BUD','vangani':'VGI','shelu':'SHLU','neral':'NRL',
 'bhivpuri road':'BVS','karjat':'KJT','palasdhari':'PDI','kelavli':'KLY','dolavli':'DLV','lowjee':'LWJ','khopoli':'KHPI','shahad':'SHAD',
 'ambivli':'ABY','titwala':'TLA','khadavli':'KDV','vasind':'VSD','asangaon':'ASO','atgaon':'ATG','thansit':'THS','khardi':'KE',
 'umbermalli':'OMB','umbermali':'OMB','kasara':'KSRA',
 # Harbour
 'dockyard road':'DKRD','reay road':'RRD','cotton green':'CTGN','sewri':'SVE','vadala road':'VDLR',"king's circle":'KCE','mahim jn':'MM','mahim jn.':'MM',
 'bandra':'BA','khar road':'KHAR','santacruz':'STC','santa cruz':'STC','vileparle':'VLP','vile parle':'VLP','andheri':'ADH','jogeshwari':'JOS',
 'ramnagar':'RMAR','ram mandir':'RMAR','goregaon':'GMN','gtb nagar':'GTBN','chunabhatti':'CHF','tilaknagar':'TKNG','chembur':'CMBR','govandi':'GV',
 'mankhurd':'MNKD','vashi':'VSH','sanpada':'SNCR','juinagar':'JNJ','nerul':'NEU','seawood darave':'SWDV','seawoods darawe':'SWDV',
 'seawoods darave karave':'SWDV','seawood darave karave':'SWDV','belapur cbd':'BEPR','belapur':'BEPR','kharghar':'KHAG','mansarovar':'MANR','khandeshwar':'KNDS','panvel':'PNVL',
 # Trans-harbour
 'snpd':'SNCR','digha gaon':'DIGH','airavali':'AIRL','rabada':'RABE','ghansoli':'GNSL','kopar khairna':'KPHN','turbhe':'TUH',
 # Port
 'targhar':'TRGR','bamandongri':'BMDR','kharkopar':'KARP','gavhan':'GAVN','shematikhar':'SEMK','nhave sheva':'NESA','dronagiri':'DRGI','uran':'URAN',
 # Western
 'churchgate':'CCG','marine lines':'MEL','charni road':'CYR','grant road':'GTR',"m'bai central (l)":'MMCT',"m'bai central(l)":'MMCT','mahalakshmi':'MX',
 'lower parel':'PL','prabhadevi':'PBHD','matunga road':'MRU','malad':'MDD','kandivli':'KILE','kandivali':'KILE','borivali':'BVI','dahisar':'DIC',
 'mira road':'MIRA','bhayandar':'BYR','naigaon':'NIG','vasai road':'BSR','nalla sopara':'NSP','nallasopara':'NSP','virar':'VR',
 # Western, Virar – Dahanu Road (and the Dahanu Road sheet's spellings)
 'vaitarna':'VTN','saphale':'SAH','kelve road':'KLV','keve road':'KLV','palghar':'PLG','umroli':'UOI','boisar':'BOR','vangaon':'VGN',
 'dahanu road':'DRD','chuchgate':'CCG',"mum'ai central(l)":'MMCT','mumbai central':'MMCT','bhayander':'BYR','cherni road':'CYR',
 'merine line':'MEL',
}
def code(label, western=False):
    k = re.sub(r'\s+', ' ', label.strip().lower())
    if western and k == 'dadar': return 'DDR'
    return MAP.get(k)
