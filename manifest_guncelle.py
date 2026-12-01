# Repodaki Excel dosyalarını adına göre sınıflandırır, her türün en son commitlenen dosyasını manifest.json'a yazar.
#   komisyon: adında KOMİSYON geçen (banka komisyon oranları)
#   maliyet : adında MALİYET / MALIYET geçen
#   toptan  : adında TOPTAN geçen
#   stok    : adında STOK geçen (Horoz_Stok_...)
#   fiyat   : geri kalan .xlsx (örn. 01_ARALIK_2026.xlsx)
import json, os, subprocess, datetime

def tur(ad):
    u = ad.upper().replace('İ', 'I')
    if 'KOMISYON' in u: return 'komisyon'
    if 'MALIYET' in u: return 'maliyet'
    if 'TOPTAN' in u: return 'toptan'
    if 'STOK' in u: return 'stok'
    if u.endswith('.XLSX'): return 'fiyat'
    return None

def commit_zamani(ad):
    out = subprocess.run(['git', 'log', '-1', '--format=%ct', '--', ad], capture_output=True, text=True).stdout.strip()
    return int(out) if out else int(os.path.getmtime(ad))

secim = {}
for ad in os.listdir('.'):
    if not ad.lower().endswith(('.xlsx', '.xls')) or ad.startswith('~$'):
        continue
    t = tur(ad)
    if not t:
        continue
    z = commit_zamani(ad)
    if t not in secim or z > secim[t][1]:
        secim[t] = (ad, z)

manifest = {t: ad for t, (ad, _) in sorted(secim.items())}
manifest['guncelleme'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).strftime('%d.%m.%Y %H:%M')

eski = {}
if os.path.exists('manifest.json'):
    try:
        eski = json.load(open('manifest.json', encoding='utf-8'))
    except Exception:
        pass
if {k: v for k, v in eski.items() if k != 'guncelleme'} != {k: v for k, v in manifest.items() if k != 'guncelleme'}:
    json.dump(manifest, open('manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('manifest.json güncellendi:', manifest)
else:
    print('Değişiklik yok:', manifest)
