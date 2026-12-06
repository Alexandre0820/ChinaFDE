# -*- coding: utf-8 -*-
# 构建 v4：v3 全部功能 + subVertical + 公司详情静态页 + whats-new + feed.xml + sitemap/robots
# 用法: python3 build_site_v4.py
import json, os, email.utils, datetime
SITE_URL = os.environ.get('SITE_URL', 'https://alexandre0820.github.io/ChinaFDE').rstrip('/')
BASE='/Users/shengyun/.zcode/workspace/draft-c7be9f54-052d-4b3f-a841-f9be669f029f/china-ai-deployment-map'
fav=json.load(open(f'{BASE}/assets/favicons.json'))
geo=open(f'{BASE}/assets/china_simplified.json').read()
d3=open(f'{BASE}/assets/d3.min.js').read()
cur=json.load(open(f'{BASE}/data/companies_curation.json'))
SUBV=json.load(open(f'{BASE}/data/subverticals.json'))
NEWS=json.load(open(f'{BASE}/data/news.json'))
scans={}
import glob as _glob
for fp in sorted(_glob.glob(f'{BASE}/seed/_site_scans*.json')):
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
BADGE={'ok':'官网已验证','spam_domain':'域名异常·待人工','domain_check':'域名待核实','js_or_waf':'待人工核验'}
companies=[]
for i,c in enumerate(cur,1):
    name=c['name']; s=scans.get(name)
    if c.get('bverify')=='flag' or c.get('spam'):
        status='domain_check' if c.get('bverify')=='flag' else 'spam_domain'
        website=c.get('bverify_url') or ('https://'+c['domain']); icp=c.get('icp','')
    elif s and s.get('status')=='ok':
        website=s['website']; icp=s.get('icp_beian','') or c.get('icp','')
        title=(s.get('title') or ''); dbase=c['domain'].replace('www.','').split('.')[0].lower()
        hay=(title+' '+dbase).lower(); keys=[name]+c.get('alt',[])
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
    ev+=[{"type":"news_or_search","url":u} for u in EV.get(name,[])]
    if c.get('caictCert'): ev.append({"type":"caict_eval","url":c['caictCert']['url']})
    companies.append({"id":"cn-%03d"%i,"name":name,"website":website,"city":c['city'],
      "lng":CITYXY[c['city']][0],"lat":CITYXY[c['city']][1],"sector":c['sector'],
      "sectorName":SECNAME[c['sector']],"subVertical":SUBV.get(name,"综合 AI 服务"),
      "oneLiner":c['oneLiner'],"description":c['description'],"stage":c['stage'],"note":c.get('note',''),
      "siteStatus":status,"icp":icp,"caictCert":bool(c.get('caictCert')),"fdeHiring":bool(c.get('fdeHiring')),"hasFavicon":bool(fav.get(name,{}).get('ok')),"evidence":ev})
provs={}
for c in companies: provs[c['city']]=provs.get(c['city'],0)+1
data={"stats":{"companies":len(companies),"sectors":len(SEC),"cities":len(provs),
      "listed":sum(1 for c in companies if '上市' in c['stage']),
      "logoOk":sum(1 for c in companies if c['hasFavicon']),
      "verified":sum(1 for c in companies if c['siteStatus']=='ok')},
      "provinces":sorted(provs.items(),key=lambda kv:-kv[1]),"companies":companies,"news":NEWS}
st=data['stats']
# ---------- 首页 ----------
TPL=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'template.html')).read()
html=(TPL.replace('__DATA__',json.dumps(data,ensure_ascii=False))
         .replace('__GEO__',geo).replace('__D3__',d3)
         .replace('__FAVICONS__',json.dumps({n:v.get('uri','') for n,v in fav.items() if v.get('ok')},ensure_ascii=False)))
html=html.replace('<b id="b-listed">—</b>', f'<b id="b-listed">{st["listed"]}</b>')
html=html.replace('<b id="b-verified">—</b>', f'<b id="b-verified">{st["verified"]}</b>')
html=html.replace('<b id="b-fde">—</b>', f'<b id="b-fde">{sum(1 for c in companies if c["sector"]=="cons" and ("Agent" in c["oneLiner"] or "智能体" in c["oneLiner"] or "RPA" in c["oneLiner"]))}</b>')
html=html.replace('<b id="b-cities">—</b>', f'<b id="b-cities">{st["cities"]}</b>')
open(f'{BASE}/site/index.html','w',encoding='utf-8').write(html)
# ---------- 公司详情静态页 ----------
CCSS=""":root{--bg:#faf9f7;--fg:#1a1a1a;--mut:#6b6b6b;--line:#e5e2dd;--card:#fff;--acc:#1a5c3f}
body{background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,'PingFang SC','Noto Sans SC',sans-serif;margin:0}
a{color:var(--acc)}
.wrap{max-width:760px;margin:0 auto;padding:40px 24px}
.crumb{font-size:13px;margin-bottom:18px}
.top{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.logo{width:52px;height:52px;border-radius:12px;overflow:hidden;flex:0 0 52px}
.logo img{width:100%;height:100%;object-fit:cover}
.logo-fb{width:52px;height:52px;border-radius:12px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:600;font-size:22px}
h1{font-size:26px;margin:0;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.badge{font-size:12px;border-radius:4px;padding:2px 8px}
.badge.ok{background:#e8f1ec;color:var(--acc)}.badge.warn{background:#fdf3e3;color:#9a6d13}.badge.bad{background:#fbe9e7;color:#a33a2a}
.tag{background:#eef3ef;color:var(--acc);border-radius:5px;padding:2px 10px;font-size:13px;display:inline-block;margin:12px 6px 0 0}
.pol{font-size:16px;font-weight:500;margin:14px 0 0}
.pdesc{font-size:14.5px;color:#444;border-top:1px dashed var(--line);padding-top:14px;line-height:1.8;margin-top:14px}
.note{font-size:13px;color:#8a6d1f;margin-top:10px}
.pmeta{font-size:13px;color:var(--mut);margin-top:14px;line-height:2}
.pacts{margin-top:16px}
.btn{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:8px;padding:7px 16px;font-size:13px;margin-right:8px;display:inline-block;text-decoration:none}
.btn.primary{background:var(--acc);color:#fff;border-color:var(--acc)}
.updated{margin-top:28px;font-size:12px;color:var(--mut);border-top:1px solid var(--line);padding-top:14px}"""
CPAGE="""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} - 中国 AI 部署服务商地图</title>
<meta name="description" content="{DESC}">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<p class="crumb"><a href="../index.html">← 返回地图</a> · <a href="../whats-new.html">动态</a> · <a href="../llms-full.txt">全量索引</a></p>
<div class="top">{LOGO}<h1>{NAME} <span class="badge {BADGECLS}">{BADGE}</span></h1></div>
<div>{TAGS}</div>
<p class="pol">{ONELINER}</p>
<p class="pdesc">{DESCRIPTION}</p>
{NOTE}
<p class="pmeta">ICP 备案：{ICP} ｜ 城市：{CITY} ｜ 子类：{SUBV} ｜ 证据：{EVCOUNT} 条<br>阶段：{STAGE} ｜ 验证：{BADGE}（curl + 真浏览器双通道核验）</p>
<div class="pacts"><a class="btn primary" href="{WEBSITE}" target="_blank" rel="noopener">官网 ↗</a>{EVLINKS}</div>
<p class="updated">数据更新：2026-11（每周核验）· 本页由 <a href="../data/companies.json">companies.json</a> 自动生成 · 索引：<a href="../index.html">中国 AI 部署服务商地图</a></p>
</div>
</body>
</html>"""
os.makedirs(f'{BASE}/site/company',exist_ok=True)
for c in companies:
    fu=fav.get(c['name'],{}).get('ok')
    if fu:
        logo=f'<div class="logo"><img src="{fav[c["name"]]["uri"]}" alt="{c["name"]} logo"></div>'
    else:
        logo=f'<div class="logo-fb" style="background:hsl({(sum(ord(ch) for ch in c["name"])%360)},30%,52%)">{c["name"][0]}</div>'
    tags=f'<span class="tag">{c["sectorName"]}</span><span class="tag">{c["subVertical"]}</span><span class="tag" style="background:#f0efe9;color:var(--mut)">{c["city"]}</span>'+(f'<span class="tag" style="background:#f7efe0;color:#8a6d1f">{c["stage"]}</span>' if c['stage'] else '')
    if c["fdeHiring"]: tags+='<span class="tag" style="background:#f7efe0;color:#8a6d1f">在招 FDE</span>'
    note=f'<p class="note">※ {c["note"]}</p>' if c['note'] else ''
    evlinks=''.join(f'<a class="btn" href="{e["url"]}" target="_blank" rel="noopener">{"信通院评估 ↗" if e["type"]=="caict_eval" else "佐证 ↗"}</a>' for e in c['evidence'][1:])
    page=(CPAGE.replace('{CSS}',CCSS).replace('{TITLE}',c['name']).replace('{DESC}',c['oneLiner'])
      .replace('{LOGO}',logo).replace('{NAME}',c['name']).replace('{BADGECLS}',c['siteStatus'].replace('_',' '))
      .replace('{BADGE}',BADGE[c['siteStatus']]).replace('{TAGS}',tags).replace('{ONELINER}',c['oneLiner'])
      .replace('{DESCRIPTION}',c['description']).replace('{NOTE}',note)
      .replace('{ICP}',c['icp'] or '待复核').replace('{CITY}',c['city']).replace('{SUBV}',c['subVertical'])
      .replace('{EVCOUNT}',str(len(c['evidence']))).replace('{STAGE}',c['stage'] or '未披露')
      .replace('{WEBSITE}',c['website']).replace('{EVLINKS}',evlinks))
    open(f"{BASE}/site/company/{c['id']}.html",'w',encoding='utf-8').write(page)
# ---------- whats-new.html ----------
wn=["""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>动态 - 中国 AI 部署服务商地图</title>
<style>body{background:#faf9f7;color:#1a1a1a;font:15px/1.65 -apple-system,'PingFang SC',sans-serif;margin:0}
a{color:#1a5c3f}.wrap{max-width:720px;margin:0 auto;padding:40px 24px}h1{font-size:24px}
li{margin:10px 0;color:#333}b{color:#1a5c3f}.sub{color:#6b6b6b;font-size:13px}</style></head><body><div class="wrap">
<h1>动态（What's new）</h1><p class="sub">每周更新 · RSS：<a href="feed.xml">feed.xml</a> · <a href="index.html">← 返回地图</a></p><ul>"""]
for n in NEWS:
    link=f' <a href="{n["url"]}" target="_blank" rel="noopener">来源 ↗</a>' if n.get('url') else ''
    wn.append(f'<li><b>{n["date"]}</b>　{n["text"]}{link}</li>')
wn.append('</ul></body></html>')
open(f'{BASE}/site/whats-new.html','w',encoding='utf-8').write('\n'.join(wn))
# ---------- feed.xml ----------
items=[]
for n in NEWS:
    dt=datetime.datetime.fromisoformat(n['iso']).replace(tzinfo=datetime.timezone(datetime.timedelta(hours=8)))
    pub=email.utils.format_datetime(dt)
    items.append(f'<item><title>{n["date"]} {n["text"]}</title><pubDate>{pub}</pubDate><guid>{n["iso"]}-{n["date"]}</guid><description>{n["text"]}</description></item>')
feed=('<rss version="2.0"><channel><title>中国 AI 部署服务商地图 · 动态</title>'
 f'<link>{SITE_URL}/</link><description>中国 AI 部署服务商名录与市场动态，每周更新</description>'
 f'<lastBuildDate>{email.utils.format_datetime(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))))}</lastBuildDate>'
 + ''.join(items) + '</channel></rss>')
open(f'{BASE}/site/feed.xml','w',encoding='utf-8').write(feed)
# ---------- sitemap.xml + robots.txt ----------
today=datetime.date.today().isoformat()
urls=['/','/whats-new.html']+[f'/company/{c["id"]}.html' for c in companies]
sm=['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append(f'<url><loc>{SITE_URL}{u}</loc><lastmod>{today}</lastmod></url>')
sm.append('</urlset>')
open(f'{BASE}/site/sitemap.xml','w',encoding='utf-8').write('\n'.join(sm))
open(f'{BASE}/site/robots.txt','w',encoding='utf-8').write('User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n')
# ---------- llms.txt / llms-full.txt / companies.json ----------
os.makedirs(f'{BASE}/site/data',exist_ok=True)
sec_counts={}
for c in companies: sec_counts[c['sectorName']]=sec_counts.get(c['sectorName'],0)+1
sec_line='\n'.join(f'- {k}：{v} 家' for k,v in sec_counts.items())
prov_line='\n'.join(f'- {c}：{n} 家' for c,n in data['provinces'])
llms=f'''# 中国 AI 部署服务商地图

> 收录以 AI 部署为主业的中国服务商：AI 咨询实施、数据与 AI 工程、平台自带交付、IT 服务商转型、大模型厂部署、Agent 原生交付。{st['companies']} 家公司，覆盖 {st['cities']} 个城市，{st['listed']} 家已上市。每周更新，每条记录附证据链接与验证分级，每家公司有独立详情页。

## 收录标准（中国版）

1. AI 是主业，不是大机构里的一个部门。
2. 围绕客户交付（驻场/定制/托管），而非卖自助软件许可。
3. 独立实体且有公开证据：具名客户、中标公告、融资披露、官网可验证。

## Pages

- [首页](/):地图 + 名录 + 详情
- [companies.json](data/companies.json):全部结构化数据(开放下载,含 subVertical/验证分级/证据链接)
- [llms-full.txt](llms-full.txt):每家公司的完整索引(含子类)
- [whats-new.html](whats-new.html):周更动态
- [feed.xml](feed.xml):RSS 订阅
- 公司详情页:/company/cn-001.html 起,共 {st['companies']} 页

## 类型分布

{sec_line}

## 城市分布

{prov_line}

## 验证分级说明

官网已验证(curl 或真浏览器确认内容匹配)＞域名待核实(解析到无关内容)＞域名异常(在售/垃圾内容)＞待人工核验(真浏览器多协议尝试仍无法访问)。
'''
open(f'{BASE}/site/llms.txt','w',encoding='utf-8').write(llms)
full=['# 中国 AI 部署服务商地图 · 全量索引','']
for sec,_ in SEC:
    cs=[c for c in companies if c['sector']==sec]
    full.append(f"## {SECNAME[sec]}({len(cs)} 家)")
    for c in cs:
        full.append(f"- {c['name']}({c['city']},{c['subVertical']})｜{BADGE[c['siteStatus']]}｜{c['stage'] or '阶段未披露'}｜{c['oneLiner']}｜详情 company/{c['id']}.html｜官网 {c['website']}")
    full.append('')
open(f'{BASE}/site/llms-full.txt','w',encoding='utf-8').write('\n'.join(full))
json.dump(companies,open(f'{BASE}/site/data/companies.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

# ---------- FDE 观察榜 v1（评分公式公开，仅用现有可验证字段） ----------
def fde_score(c):
    # 交付证据力 (30)：证据条数 + 订单/中标关键词
    n=len(c['evidence'])
    d = 20 if n>=3 else 12 if n==2 else 6
    if any(k in c['description'] for k in ('订单','中标','千万级')): d+=10
    if c.get('caictCert'): d+=8
    d=min(d,30)
    # 规模与营收 (25)：阶段映射
    stg=c['stage'] or ''
    sc = 22 if '上市' in stg else 15 if '独角兽' in stg else 10 if ('轮' in stg or '融资' in stg) else 3
    # AI 原生度 (20)：自研平台/大模型 + 智能体定位 + 外部佐证
    ai=0
    if any(k in c['oneLiner']+c['description'] for k in ('大模型','算法商城','Agent 平台','AI 平台','平台')): ai+=10
    if any(k in c['oneLiner'] for k in ('智能体','Agent','数字员工')): ai+=5
    if n>=2: ai+=5
    ai=min(ai,20)
    # 可验证性 (15)：徽章映射
    vb = 15 if c['siteStatus']=='ok' else 5 if c['siteStatus']=='domain_check' else 0 if c['siteStatus']=='spam_domain' else 7
    # 动量 (10)：进入本周动态 + 多证据
    mo=0
    if any(c['name'] in it['text'] for it in NEWS): mo+=10
    elif n>=3: mo+=5
    total=d+sc+ai+vb+mo
    # 数据完备度
    fields=[bool(c['stage']),bool(c['icp']),n>=2,len(c['description'])>=40,c['hasFavicon']]
    comp=sum(fields)/5
    return {'d':d,'sc':sc,'ai':ai,'vb':vb,'mo':mo,'total':total,'comp':comp}
RCSS=""":root{--bg:#faf9f7;--fg:#1a1a1a;--mut:#6b6b6b;--line:#e5e2dd;--card:#fff;--acc:#1a5c3f}
body{background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,'PingFang SC','Noto Sans SC',sans-serif;margin:0}
a{color:var(--acc);text-decoration:none}
.wrap{max-width:1080px;margin:0 auto;padding:40px 24px}
h1{font-size:24px;margin:0 0 6px}
.sub{color:var(--mut);font-size:13px;margin-bottom:18px}
.rubric{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:8px;padding:14px 18px;font-size:13.5px;color:#444;margin-bottom:20px;line-height:1.9}
table{width:100%;border-collapse:collapse;font-size:13px;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th{background:#f0efe9;color:var(--mut);font-weight:400;text-align:left;padding:8px 10px}
td{padding:8px 10px;border-top:1px solid var(--line)}
td.num{text-align:right;font-variant-numeric:tabular-nums}
.total{font-weight:600;color:var(--acc)}
.comp-high{color:var(--acc)}.comp-mid{color:#9a6d13}.comp-low{color:#a33a2a}
.crumb{font-size:13px;margin-bottom:16px}
.updated{margin-top:18px;font-size:12px;color:var(--mut)}"""
RHEAD="""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FDE 交付商观察榜 v1（Beta）- 中国 AI 部署服务商地图</title>
<meta name="description" content="基于公开可验证证据的中国 AI 交付服务商评分榜：交付证据力/规模/AI 原生度/可验证性/动量五维，每个分数可溯源。">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<p class="crumb"><a href="index.html">← 返回地图</a> · <a href="whats-new.html">动态</a></p>
<h1>FDE 交付商观察榜 v1（Beta）</h1>
<p class="sub">覆盖"AI 咨询与实施"+"平台 + 自有工程师交付"两类共 {N} 家 · 大模型厂与边界案例不参与 · 数据截止 2026-11 · 每季度复核</p>
<div class="rubric">
<b>评分公式（全部基于公开可验证字段，满分 100）：</b><br>
① 交付证据力 30 分＝证据条数（≥3 条=20，2 条=12，1 条=6）＋描述含"订单/中标"加分（≤10）<br>＋信通院可信AI评估通过 +8
② 规模与营收 25 分＝已上市 22 / 独角兽 15 / 有融资 10 / 未披露 3<br>
③ AI 原生度 20 分＝自研平台或大模型关键词 10 ＋ 智能体定位 5 ＋ 外部佐证 5<br>
④ 可验证性 15 分＝官网已验证 15 / 域名待核实 5 / 域名异常 0 / 待人工核验 7<br>
⑤ 动量 10 分＝进入动态库 10 / 多证据 5<br>
数据完备度＝(阶段+ICP+外部佐证+描述+logo) 五项可得比例；&lt;50% 的公司进"观察"档，分数仅供参考。
</div>
<table>
<tr><th>#</th><th>公司</th><th>城市</th><th>子类</th><th>交付</th><th>规模</th><th>原生</th><th>验证</th><th>动量</th><th>总分</th><th>完备度</th></tr>
{ROWS}
</table>
<p class="updated">方法论与原始数据公开：<a href="data/companies.json">companies.json</a> · <a href="llms.txt">llms.txt</a> · 免责声明：本榜为公开证据自动评分，不构成商业推荐；公司可提交证据更正（数据更正通道见"关于本图"）。</p>
</div></body></html>"""
rank=[]
for c in companies:
    if c['sector'] not in ('cons','plat'): continue
    sc=fde_score(c)
    comp_pct=int(round(sc['comp']*100))
    cls='comp-high' if comp_pct>=80 else 'comp-mid' if comp_pct>=50 else 'comp-low'
    lab='完备' if comp_pct>=80 else '部分' if comp_pct>=50 else '观察'
    rank.append((c,sc,comp_pct,cls,lab))
rank.sort(key=lambda x:-x[1]['total'])
rows=[]
for i,(c,sc,comp_pct,cls,lab) in enumerate(rank,1):
    rows.append(f"<tr><td class='num'>{i}</td><td><a href='company/{c['id']}.html'>{c['name']}</a></td><td>{c['city']}</td><td>{c['subVertical']}</td><td class='num'>{sc['d']}</td><td class='num'>{sc['sc']}</td><td class='num'>{sc['ai']}</td><td class='num'>{sc['vb']}</td><td class='num'>{sc['mo']}</td><td class='num total'>{sc['total']}</td><td class='{cls}'>{comp_pct}% {lab}</td></tr>")
rpage=RHEAD.replace('{CSS}',RCSS).replace('{N}',str(len(rank))).replace('{ROWS}',chr(10).join(rows))
open(f'{BASE}/site/ranking.html','w',encoding='utf-8').write(rpage)
# sitemap/llms/footer 加榜单链接
sm=open(f'{BASE}/site/sitemap.xml').read().replace('</urlset>','<url><loc>{SITE_URL}/ranking.html</loc><lastmod>2026-11-16</lastmod></url></urlset>')
open(f'{BASE}/site/sitemap.xml','w',encoding='utf-8').write(sm)
ft=open(f'{BASE}/site/index.html').read()
ft=ft.replace('<a href="whats-new.html">动态</a>','<a href="ranking.html">观察榜</a> · <a href="whats-new.html">动态</a>')
open(f'{BASE}/site/index.html','w',encoding='utf-8').write(ft)
lf=open(f'{BASE}/site/llms.txt').read().replace('- [whats-new.html](whats-new.html):周更动态','- [ranking.html](ranking.html):FDE 交付商观察榜 v1(五维公开评分)'+chr(10)+'- [whats-new.html](whats-new.html):周更动态')
open(f'{BASE}/site/llms.txt','w',encoding='utf-8').write(lf)
print(f"ranking.html: {len(rank)} 家上榜, Top5:", [(c['name'],sc['total']) for c,sc,_,_,_ in rank[:5]])

print(f"index.html {len(html.encode()):,} B | {st['companies']} 家 | {st['cities']} 城市 | 上市 {st['listed']} | 已验证 {st['verified']} | logo {st['logoOk']} | 公司页 {st['companies']} 个")
