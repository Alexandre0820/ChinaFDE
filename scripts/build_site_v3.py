# -*- coding: utf-8 -*-
# 构建：curation + 增量扫描 + favicon + 地图/d3 → site/index.html（单文件自包含）
# 用法: python3 build_site_v3.py
import json, os
BASE='/Users/shengyun/.zcode/workspace/draft-c7be9f54-052d-4b3f-a841-f9be669f029f/china-ai-deployment-map'
fav=json.load(open(f'{BASE}/assets/favicons.json'))
geo=open(f'{BASE}/assets/china_simplified.json').read()
d3=open(f'{BASE}/assets/d3.min.js').read()
cur=json.load(open(f'{BASE}/data/companies_curation.json'))
scans={}
for fn in ('_site_scans.json','_site_scans2.json','_site_scans3.json','_site_scans4.json'):
    fp=f'{BASE}/seed/{fn}'
    if os.path.exists(fp):
        for r in json.load(open(fp)): scans[r['name']]=r
SEC=[("cons","AI 咨询与实施"),("dataeng","数据与 AI 工程"),("plat","平台 + 自有工程师交付"),
     ("itsv","IT 服务商 AI 转型"),("lab","大模型厂部署"),("edge","边界案例")]
SECNAME=dict(SEC)
CITYXY={"北京":[116.4074,39.9042],"上海":[121.4737,31.2304],"杭州":[120.1551,30.2741],
        "深圳":[114.0579,22.5431],"成都":[104.0668,30.5728],"青岛":[120.3826,36.0671],
        "广州":[113.2644,23.1291],"沈阳":[123.4315,41.8057],"南京":[118.7969,32.0603],
        "苏州":[120.5853,31.2989],"合肥":[117.2857,31.8639],"珠海":[113.5767,22.2707]}
EV={"澜舟科技":["https://www.langboat.com/about/news/2023031401","https://finance.sina.com.cn/stock/vcpe/rzdt/2023-03-14/doc-imykveix6482212.shtml"],
    "第四范式":["https://xueqiu.com/4329405163/354206466","https://xueqiu.com/2055266173/395009391"],
    "明略科技":["https://xueqiu.com/2055266173/395009391"]}
AGENTLIST="https://www.tmtpost.com/7637978.html"
companies=[]
for i,c in enumerate(cur,1):
    name=c['name']; s=scans.get(name)
    if c.get('bverify')=='flag' or c.get('spam'):
        status='domain_check' if c.get('bverify')=='flag' else 'spam_domain'
        website=c.get('bverify_url') or ('https://'+c['domain']); icp=c.get('icp','')
    elif s and s.get('status')=='ok':
        website=s['website']; icp=s.get('icp_beian','') or c.get('icp','')
        title=(s.get('title') or '')
        dbase=c['domain'].replace('www.','').split('.')[0].lower()
        hay=(title+' '+dbase).lower()
        keys=[name]+c.get('alt',[])
        if not any(str(k).lower() in hay for k in keys):
            status='js_or_waf'
            if not c.get('note'): c['note']='域名疑似不符（自动检测：标题与名称不匹配），待人工核实'
        else: status='ok'
    elif c.get('bverify')=='ok':
        website=c.get('bverify_url') or ('https://'+c['domain']); icp=c.get('icp',''); status='ok'
    elif c.get('verified'):
        website='https://'+c['domain']; icp=c.get('icp',''); status='ok'
    else:
        website='https://'+c['domain']; icp=c.get('icp',''); status='js_or_waf'
    ev=[{"type":"official_site","url":website}]
    if name in AGENTLIST and c['sector'] in ('cons','plat','itsv'):
        ev.append({"type":"news_or_search","url":AGENTLIST})
    ev+= [{"type":"news_or_search","url":u} for u in EV.get(name,[])]
    companies.append({"id":"cn-%03d"%i,"name":name,"website":website,"city":c['city'],
      "lng":CITYXY[c['city']][0],"lat":CITYXY[c['city']][1],"sector":c['sector'],
      "sectorName":SECNAME[c['sector']],"oneLiner":c['oneLiner'],"description":c['description'],
      "stage":c['stage'],"note":c.get('note',''),"siteStatus":status,"icp":icp,
      "hasFavicon":bool(fav.get(name,{}).get('ok')),"evidence":ev})
provs={}
for c in companies: provs[c['city']]=provs.get(c['city'],0)+1
data={"stats":{"companies":len(companies),"sectors":len(SEC),"cities":len(provs),
      "listed":sum(1 for c in companies if '上市' in c['stage']),
      "logoOk":sum(1 for c in companies if c['hasFavicon'])},
      "provinces":sorted(provs.items(),key=lambda kv:-kv[1]),"companies":companies}
TPL=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'template.html')).read()
html=(TPL.replace('__DATA__',json.dumps(data,ensure_ascii=False))
         .replace('__GEO__',geo).replace('__D3__',d3)
         .replace('__FAVICONS__',json.dumps({n:v.get('uri','') for n,v in fav.items() if v.get('ok')},ensure_ascii=False)))
open(f'{BASE}/site/index.html','w',encoding='utf-8').write(html)

# ---- llms.txt / llms-full.txt / 开放数据（学习 Eilla 的 LLM 原生引用设计）----
st=data['stats']
os.makedirs(f'{BASE}/site/data',exist_ok=True)
BADGE={'ok':'官网已验证','spam_domain':'域名异常·待人工','domain_check':'域名待核实','js_or_waf':'待人工核验'}
prov_line='\n'.join(f"- {c}：{n} 家" for c,n in data['provinces'])
sec_counts={}
for c in companies: sec_counts[c['sectorName']]=sec_counts.get(c['sectorName'],0)+1
sec_line='\n'.join(f"- {k}：{v} 家" for k,v in sec_counts.items())
llms=f'''# 中国 AI 部署服务商地图

> 收录以 AI 部署为主业的中国服务商：AI 咨询实施、数据与 AI 工程、平台自带交付、IT 服务商转型、大模型厂部署、Agent 原生交付。{st['companies']} 家公司，覆盖 {st['cities']} 个城市，{st['listed']} 家已上市。每周更新，每条记录附证据链接与验证分级。参照 aideploymentfirms.com 方法论本地化。

## 收录标准（中国版）

1. AI 是主业，不是大机构里的一个部门。
2. 围绕客户交付（驻场/定制/托管），而非卖自助软件许可。
3. 独立实体且有公开证据：具名客户、中标公告、融资披露、官网可验证。

## Pages

- [首页](https://127.0.0.1:8934/)：地图 + 名录 + 详情
- [companies.json](data/companies.json)：全部结构化数据（开放下载）
- [llms-full.txt](llms-full.txt)：每家公司的完整索引

## 类型分布

{sec_line}

## 城市分布

{prov_line}

## 验证分级说明

官网已验证（curl 或真浏览器确认内容匹配）＞ 域名待核实（解析到无关内容）＞ 域名异常（在售/垃圾内容）＞ 待人工核验（真浏览器多协议尝试仍无法访问）。
'''
open(f'{BASE}/site/llms.txt','w',encoding='utf-8').write(llms)
full=['# 中国 AI 部署服务商地图 · 全量索引', '']
for sec,_ in SEC:
    cs=[c for c in companies if c['sector']==sec]
    full.append(f"## {SECNAME[sec]}（{len(cs)} 家）")
    for c in cs:
        full.append(f"- {c['name']}（{c['city']}）｜{BADGE[c['siteStatus']]}｜{c['stage'] or '阶段未披露'}｜{c['oneLiner']}｜官网 {c['website']}")
    full.append('')
open(f'{BASE}/site/llms-full.txt','w',encoding='utf-8').write('\n'.join(full))
json.dump(companies,open(f'{BASE}/site/data/companies.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
# 基准数字注入
def repl(x):
    return html
html=html.replace('<b id="b-listed">—</b>', f'<b id="b-listed">{st["listed"]}</b>')
html=html.replace('<b id="b-verified">—</b>', f'<b id="b-verified">{sum(1 for c in companies if c["siteStatus"]=="ok")}</b>')
html=html.replace('<b id="b-fde">—</b>', f'<b id="b-fde">{sum(1 for c in companies if c["sector"]=="cons" and ("Agent" in c["oneLiner"] or "智能体" in c["oneLiner"] or "RPA" in c["oneLiner"]))}</b>')
html=html.replace('<b id="b-cities">—</b>', f'<b id="b-cities">{st["cities"]}</b>')
open(f'{BASE}/site/index.html','w',encoding='utf-8').write(html)
st=data['stats']
print(f"index.html {len(html.encode()):,} B | {st['companies']} 家 | {st['cities']} 城市 | 上市 {st['listed']} | logo {st['logoOk']}")
print("分布:", data['provinces'])
