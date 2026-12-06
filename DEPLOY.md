# 部署到 GitHub Pages

本仓库已按 GitHub Pages 的要求组织好：`docs/` 目录包含完整静态站点（123 个文件，包括首页、113 个公司详情页、榜单、数据 JSON、RSS、llms.txt）。

## 一次性设置（2 分钟）

1. **把仓库改为 Public**（Free 账号的 Pages 不支持私有仓库）：
   - https://github.com/Alexandre0820/ChinaFDE/settings
   - 拉到最下面 Danger Zone → Change visibility → Public
2. **启用 Pages**：
   - 左侧菜单 Pages → Build and deployment
   - Source 选 **Deploy from a branch**
   - Branch 选 `main`，目录选 **`/docs`** → Save
3. 等 1-2 分钟，访问：**https://alexandre0820.github.io/ChinaFDE/**

## 日常更新流程

站点内容由 `scripts/build_site_v4.py` 生成。改动数据后：

```bash
# 1. 改数据：data/companies_curation.json（公司）/ data/news.json（动态）
# 2. 如果有新公司，先增量扫描：
python3 scripts/fetch_batch.py
# 3. 重建站点（同时更新 site/ 和 docs/）：
SITE_URL='https://alexandre0820.github.io/ChinaFDE' python3 scripts/build_site_v4.py
cp -R site/* docs/
# 4. 提交推送：
git add -A && git commit -m "Update data" && git push
```

`SITE_URL` 只影响 sitemap.xml / robots.txt / feed.xml 里的绝对 URL；本地开发可以设成 `http://127.0.0.1:8934`。

## 自定义域名（可选）

在 Pages 设置里填 CNAME，并在 DNS 加 CNAME 记录指向 `alexandre0820.github.io`，然后重新构建时把 `SITE_URL` 设为你的域名即可。
