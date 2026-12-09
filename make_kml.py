# index.html のデータから Googleマイマップ用KMLを作る
# 使い方: python3 make_kml.py [出力ファイル] [カテゴリ,カテゴリ...]  (カテゴリ省略=全部)
import re,json,html,sys
s=open('index.html').read()
sp=json.loads(re.search(r'<script id="spot-data" type="application/json">(.*?)</script>',s,re.S).group(1))
gs=json.loads(re.search(r'<script id="goshoin-data" type="application/json">(.*?)</script>',s,re.S).group(1))
for b in gs: b.update(c='goshoin',d='御書印プロジェクト参加店',pf='?',p='駐車場は要確認')
seed=re.search(r'const SEED = \[(.*?)\n\];',s,re.S).group(1)
plans=[dict(title=m[0],spot=m[1],memo=m[2]) for m in re.findall(r"title: '([^']*)'.*?spot: (?:'([^']*)'|null), memo: '([^']*)'",seed)]
ALL={x['id']:x for x in sp+gs}
PF={'free':'無料駐車場あり','paid':'有料駐車場','?':'駐車場 要確認','none':'駐車場なし'}
CATS=[('plan','予定','A42025'),('market','市場・朝市','A42025'),('goshuin','御朱印','231815'),('goshoin','御書印','7F7F7F'),('fukei','風景印（こけし柄）','A42025'),('sight','観光','231815'),('food','グルメ','A42025'),('exp','こけし絵付け・体験','A42025'),('shop','お土産','7F7F7F')]
only=sys.argv[2].split(',') if len(sys.argv)>2 else None
def kc(h): return 'ff'+h[4:6]+h[2:4]+h[0:2]
e=lambda t: html.escape(str(t or ''))
out=['<?xml version="1.0" encoding="UTF-8"?>','<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>仙台旅行MAP</name>']
for k,n,c in CATS:
    out.append(f'<Style id="s-{k}"><IconStyle><color>{kc(c)}</color><Icon><href>https://www.gstatic.com/mapspro/images/stock/503-wht-blank_maps.png</href></Icon></IconStyle></Style>')
def pm(name,x,k,extra=''):
    desc='\n'.join(filter(None,[extra,x.get('d'),'住所：'+x['a'] if x.get('a') else '','時間：'+x['h'] if x.get('h') else '','【駐車場】'+PF.get(x.get('pf'),'要確認')+'　'+(x.get('p') or '')]))
    return f'<Placemark><name>{e(name)}</name><description>{e(desc)}</description><styleUrl>#s-{k}</styleUrl><Point><coordinates>{x["lng"]},{x["lat"]},0</coordinates></Point></Placemark>'
for k,n,c in CATS:
    if only and k not in only: continue
    out.append(f'<Folder><name>{n}</name>')
    if k=='plan':
        for p in plans:
            if p['spot'] in ALL: out.append(pm(p['title'],ALL[p['spot']],k,'場所：'+ALL[p['spot']]['n']+'\nメモ：'+p['memo']))
    else:
        out += [pm(x['n'],x,k) for x in sp+gs if x['c']==k]
    out.append('</Folder>')
out.append('</Document></kml>')
open(sys.argv[1] if len(sys.argv)>1 else 'sendai-trip.kml','w').write('\n'.join(out))
