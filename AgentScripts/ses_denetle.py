# Oyun seslerini dinletip denetler (Earshot). Çalıştırma:
#   C:/Projects/AraclarIndirilen/earshot/.venv/Scripts/python -X utf8 AgentScripts/ses_denetle.py [klasör ya da ses adı …]   -> Logs/ses_denetim.json (seçerek çalıştırınca eskilerin üstüne yazar)
# Her ses için: ne olması gerektiği (birkaç İngilizce tarif, en iyisi alınır), en yakın etiketler, gerçek mi yapay mı.
import sys, os, json, glob, time
os.environ.setdefault('EARSHOT_THREADS', '4')
from earshot import api
K = 'Assets/_Game/Audio'
M = {  # motor sesleri tek tarifle
    'v8_truck': 'a V8 pickup truck engine running', 'v8_muscle': 'a V8 muscle car engine revving', 'baja': 'an off-road buggy engine revving', 'boxer': 'a boxer engine sports car revving',
    'diesel': 'a diesel engine running', 'electric': 'an electric motor whirring', 'flat_high': 'a high-revving sports car engine', 'turbo4': 'a four cylinder car engine revving'}
T = {
    'amb_col': ['wind blowing across a desert'], 'amb_dag': ['wind in the mountains'], 'amb_kanyon': ['wind blowing through a canyon'], 'amb_kar': ['cold winter wind blowing'], 'amb_liman': ['a harbour with seagulls and water', 'waves lapping at a dock'],
    'amb_maden': ['machinery humming in a mine', 'heavy industrial machinery'], 'amb_metropol': ['rain falling in a city', 'city street ambience'], 'amb_neon': ['city night ambience with electric hum', 'electrical humming'], 'amb_orman': ['birds singing in a forest'],
    'amb_otoyol': ['distant highway traffic noise'], 'amb_pist': ['a crowd at a stadium', 'crowd murmuring outdoors'], 'amb_sahil': ['ocean waves on a beach'], 'amb_sanayi': ['factory machinery ambience'], 'amb_sehir': ['city street ambience with distant traffic'],
    'amb_uzay': ['a deep science fiction drone', 'spaceship ambient hum'], 'amb_volkan': ['lava bubbling and rumbling', 'a deep rumble of a volcano'], 'amb_yeralti': ['water dripping in a cave'],
    'impact_1a': ['a light car bump, metal hit'], 'impact_1b': ['a light car bump, metal hit'], 'impact_2a': ['a car crash, metal impact'], 'impact_2b': ['a car crash, metal impact'], 'impact_3a': ['a heavy car crash with breaking parts'], 'impact_3b': ['a heavy car crash with breaking parts'],
    'land_1a': ['a soft thud, a car suspension landing'], 'land_1b': ['a soft thud, a car suspension landing'], 'land_2a': ['a heavy thud of a car landing'], 'land_2b': ['a heavy thud of a car landing'], 'land_3a': ['a very heavy thud, a car slamming down'], 'land_3b': ['a very heavy thud, a car slamming down'],
    'sacil_a': ['debris scattering, metal parts falling'], 'sacil_b': ['debris scattering, metal parts falling'], 'scrape': ['metal scraping along metal'],
    'skid_asphalt': ['car tires screeching on asphalt'], 'skid_loose': ['car tires sliding on gravel'], 'surface_ash': ['tires rolling on loose dirt'], 'surface_asphalt': ['tires rolling on asphalt, road noise'], 'surface_gravel': ['car driving on gravel'], 'surface_metal': ['wheels rolling over a metal bridge'],
    'surface_sand': ['tires rolling through sand'], 'surface_snow': ['tires rolling on snow, crunching'], 'surface_wet': ['car driving on a wet road, water spray'], 'surface_wood': ['wheels rolling over wooden planks'], 'wind': ['strong wind rushing past'],
    'countdown': ['a short beep', 'an electronic beep'], 'go': ['a loud start horn', 'a long electronic beep'], 'finish_lose': ['a sad short melody', 'a descending game over jingle'], 'finish_win': ['a victory fanfare', 'a triumphant jingle'],
    'ui_buy': ['coins jingling', 'a cash register'], 'ui_click': ['a short click'], 'ui_error': ['an error buzz'], 'ui_hold': ['a rising electronic tone', 'a short click'], 'ui_perfect': ['a bright chime'], 'ui_unlock': ['a bright magical chime', 'a lock opening'], 'ui_upgrade': ['a rising power up sound', 'a ratchet wrench'],
    'boost': ['a rocket boost whoosh', 'a jet engine burst'], 'bosal': ['a rush of released energy, a whoosh', 'air release hiss'], 'gear': ['a mechanical gear shift clunk'], 'gecis': ['a car passing by fast'], 'pop_a': ['exhaust backfire pop'], 'pop_b': ['exhaust backfire pop'], 'pop_c': ['exhaust backfire pop'],
    'sarj': ['a rising electric charging hum'], 'splash': ['a water splash'], 'turbo': ['a turbocharger blow-off valve hiss'], 'whoosh': ['a fast air whoosh']}
def tarif(ad, klas):
    if ad in T: return T[ad]
    if klas == 'Music': return ['energetic electronic music', 'upbeat racing game music', 'rock music']
    if klas == 'Engines': return next(([v, 'a car engine'] for k, v in M.items() if k in ad), ['a car engine'])
    return ['a short ambient sound event', 'a distant rumble', 'a nature sound']
if __name__ == '__main__':
    cik = 'Logs/ses_denetim.json'; bas = time.time(); sec = sys.argv[1:]; H = ['Vehicle', 'Surface', 'Impacts', 'Ui', 'Ambience', 'Events', 'Music', 'Engines']
    R = json.load(open(cik, encoding='utf8')) if sec and os.path.exists(cik) else {}
    for klas in H:
        for f in sorted(glob.glob(f'{K}/{klas}/*.*')):
            if f.endswith('.meta'): continue
            ad = os.path.basename(f).rsplit('.', 1)[0]
            if sec and klas not in sec and ad not in sec: continue
            r = {'klasor': klas}
            try:
                m = api.match(f, tarif(ad, klas)); g = api.realness(f)
                r.update(tarif=m['query'], z=round(m['z'], 2), hukum=m['verdict'], duyulan=[(x['term'], round(x['z'], 1)) for x in m['closest_vocab']], tepe=m['peak_dbfs'], gercek=g.get('p_real'), gercek_hukum=g.get('verdict'))
            except Exception as e: r['hata'] = f'{type(e).__name__}: {e}'[:300]
            R[ad] = r; json.dump(R, open(cik, 'w', encoding='utf8'), ensure_ascii=False, default=str)
        print(klas, len(R), f'{time.time() - bas:.0f} sn', flush=True)
