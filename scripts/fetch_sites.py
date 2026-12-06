# 管线A：官网扫描器 —— 抓取 title / meta description / keywords / ICP备案号 / 公安备案
# 用途：从公开官网自动提取 oneLiner 的候选 + 备案地（中国特有证据信号）
import subprocess, re, json, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

SITES = [
    # (name, domain, vertical_hint)
    ("明略科技", "mininglamp.com", "AI consultancy"),
    ("中科闻歌", "wenge.com", "AI consultancy"),
    ("达观数据", "datagrand.com", "AI consultancy"),
    ("竹间智能", "emotibot.com", "AI consultancy"),
    ("追一科技", "zhuiyi.ai", "AI consultancy"),
    ("循环智能", "rcrai.com", "AI consultancy"),
    ("实在智能", "aiare.ai", "AI consultancy"),
    ("来也科技", "laiye.com", "AI consultancy"),
    ("九章云极", "datacanvas.com", "Data & AI engineering"),
    ("星环科技", "transwarp.cn", "Platform + delivery"),
    ("第四范式", "4paradigm.com", "Platform + delivery"),
    ("神策数据", "sensorsdata.cn", "Data & AI engineering"),
    ("数之联", "shuzhilian.com", "Data & AI engineering"),
    ("软通动力", "isoftstone.com", "IT services → AI"),
    ("神州数码", "digitalchina.com", "IT services → AI"),
    ("中软国际", "chinasofti.com", "IT services → AI"),
    ("汉得信息", "hand-china.com", "IT services → AI"),
    ("赛意信息", "chinasie.com", "IT services → AI"),
    ("能科科技", "nkkj.com", "IT services → AI"),
    ("智谱", "zhipuai.cn", "Lab deployment"),
    ("思谋科技", "smartmore.com", "Platform + delivery"),
    ("创新奇智", "ainnovation.com", "Platform + delivery"),
    ("澜舟科技", "langboat.com", "AI consultancy"),
    ("壹沓科技", "yiqitech.com", "AI consultancy"),
    ("澜码科技", "lanmatech.com", "AI consultancy"),
    ("心识宇宙", "mindverse.ai", "AI consultancy"),
]

ICP = re.compile(r'[京津沪渝冀晋辽吉黑苏浙皖闽赣鲁豫鄂湘粤桂琼川黔云陕甘青蒙藏新宁]ICP[备证]\s*\d+号(?:-\d+)?')
PSB = re.compile(r'[\u4e00-\u9fa5]{2,6}公网安备\s*\d+')

def scan(item):
    name, dom, vert = item
    url = f"https://{dom}"
    try:
        raw = subprocess.run(["curl", "-sL", "--max-time", "14", "-A", UA, url],
                             capture_output=True, timeout=18).stdout
        for enc in ("utf-8", "gbk", "gb18030"):
            try:
                html = raw.decode(enc); break
            except UnicodeDecodeError:
                html = raw.decode("utf-8", "ignore")
        title = (re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I) or [None, ""])[1].strip()[:120]
        desc = (re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', html, re.S | re.I) or
                re.search(r'<meta\s+content=["\'](.*?)["\']\s+name=["\']description["\']', html, re.S | re.I) or [None, ""])[1].strip()[:200]
        kw = (re.search(r'<meta\s+name=["\']keywords["\']\s+content=["\'](.*?)["\']', html, re.S | re.I) or [None, ""])[1].strip()[:150]
        icp = "; ".join(sorted(set(ICP.findall(html))))[:80]
        psb = "; ".join(sorted(set(PSB.findall(html))))[:80]
        status = "ok" if title else "no-title"
    except Exception as e:
        title, desc, kw, icp, psb, status = "", "", "", "", "", f"error: {type(e).__name__}"
    return {"name": name, "website": url, "vertical_hint": vert, "status": status,
            "title": title, "meta_description": desc, "meta_keywords": kw,
            "icp_beian": icp, "psb_beian": psb}

out = []
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(scan, s): s[0] for s in SITES}
    for f in as_completed(futs):
        out.append(f.result())
out.sort(key=lambda r: (r["vertical_hint"], r["name"]))
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ok = sum(1 for r in out if r["status"] == "ok")
print(f"scanned {len(out)}: ok={ok}, fail={len(out)-ok}")
for r in out:
    if r["status"] != "ok":
        print("  FAIL", r["name"], r["status"])
