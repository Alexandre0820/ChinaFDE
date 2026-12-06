# -*- coding: utf-8 -*-
# 增量扫描：只处理 curation 中尚无扫描记录的公司；同时增量抓 favicon
# 用法: python3 fetch_batch.py
import subprocess, re, json, base64, os
from concurrent.futures import ThreadPoolExecutor
BASE='/Users/shengyun/.zcode/workspace/draft-c7be9f54-052d-4b3f-a841-f9be669f029f/china-ai-deployment-map'
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"
cur=json.load(open(f'{BASE}/data/companies_curation.json'))
done=set()
for fn in ('_site_scans.json','_site_scans2.json','_site_scans3.json','_site_scans4.json'):
    fp=f'{BASE}/seed/{fn}'
    if os.path.exists(fp):
        for r in json.load(open(fp)): done.add(r['name'])
todo=[c for c in cur if c['name'] not in done]
print(f"to scan: {len(todo)}")
if todo:
    ICP=re.compile(r'[京津沪渝冀晋辽吉黑苏浙皖闽赣鲁豫鄂湘粤桂琼川黔云陕甘青蒙藏新宁]ICP[备证]\s*\d+号(?:-\d+)?')
    def scan(c):
        name,dom=c['name'],c['domain']
        try:
            raw=subprocess.run(["curl","-sL","--max-time","14","-A",UA,f"https://{dom}"],capture_output=True,timeout=18).stdout
            html=raw.decode('utf-8','ignore')
            title=(re.search(r'<title[^>]*>(.*?)</title>',html,re.S|re.I) or [None,""])[1].strip()[:120]
            icp="; ".join(sorted(set(ICP.findall(html))))[:80]
            status="ok" if title else "no-title"
        except Exception as e:
            title,icp,status="","",f"error:{type(e).__name__}"
        return {"name":name,"website":f"https://{dom}","vertical_hint":c['sector'],"status":status,
                "title":title,"meta_description":"","meta_keywords":"","icp_beian":icp,"psb_beian":""}
    out=[]
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(scan,todo): out.append(r)
    import re as _re
    nums=[int(_re.search(r'(\d+)',f).group(1)) for f in os.listdir(f'{BASE}/seed') if _re.search(r'_site_scans(\d+)\.json',f)]
    n=max(nums)+1 if nums else 1
    json.dump(out,open(f'{BASE}/seed/_site_scans{n}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(f"saved _site_scans{n}.json")
    print(f"scanned ok={sum(1 for r in out if r['status']=='ok')}/{len(out)}")
fav=json.load(open(f'{BASE}/assets/favicons.json'))
def kind_of(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return 'image/png'
    if b[:3]==b'\xff\xd8\xff': return 'image/jpeg'
    if b[:5]==b'<svg' or b'<?xml' in b[:120]: return 'image/svg+xml'
    if len(b)>4 and (b[:2]==b'\x00\x00' or b[:4]==b'\x10\x00\x00\x00'): return 'image/x-icon'
    return None
def fetch(u,t=9): return subprocess.run(["curl","-sL","--max-time",str(t),"-A",UA,u],capture_output=True,timeout=t+4).stdout
def grab(c):
    name,dom=c['name'],c['domain']
    if fav.get(name,{}).get('ok'): return name,fav[name]
    try: html=fetch(f"https://{dom}/",9).decode('utf-8','ignore')
    except Exception: html=""
    cands=[]
    for m in re.finditer(r'<link[^>]+rel=["\']([^"\']*(?:apple-touch-icon|icon|shortcut)[^"\']*)["\'][^>]*>',html,re.I):
        href=re.search(r'href=["\']([^"\']+)["\']',m.group(0),re.I)
        if href:
            sizes=re.search(r'sizes=["\'](\d+)x',m.group(0),re.I)
            cands.append((1 if 'apple-touch' in m.group(1).lower() else 0,int(sizes.group(1)) if sizes else 0,href.group(1)))
    cands=sorted(cands,key=lambda x:(-x[0],-x[1]))
    for _,_,u in cands[:4]:
        if not u.startswith(('http://','https://')): continue
        try:
            b=fetch(u,9); k=kind_of(b)
            if k and 200<=len(b)<=48000:
                return name,{"ok":True,"bytes":len(b),"uri":f"data:{k};base64,"+base64.b64encode(b).decode()}
        except Exception: pass
    for scheme in ("https","http"):
        try:
            b=fetch(f"{scheme}://{dom}/favicon.ico",8); k=kind_of(b)
            if k and 200<=len(b)<=48000:
                return name,{"ok":True,"bytes":len(b),"uri":f"data:{k};base64,"+base64.b64encode(b).decode()}
        except Exception: pass
    return name,{"ok":False,"why":"unresolved"}
res=dict(fav)
with ThreadPoolExecutor(max_workers=6) as ex:
    for name,info in ex.map(grab,todo): res[name]=info
json.dump(res,open(f'{BASE}/assets/favicons.json','w'),ensure_ascii=False)
print(f"favicons ok: {sum(1 for v in res.values() if v.get('ok'))}/{len(res)}")
