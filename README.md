# 🐳 热点雷达（hot-radar）

一个从零手写的小型「热门追踪」看板：每天定时抓 B 站热榜，存进 SQLite，生成静态网页，自动发布到 GitHub Pages。

**线上地址：** https://ninettt.github.io/hot-radar/

## 抓什么

| 频道 | 来源 | 数量 |
|---|---|---|
| B站热门 | 综合热门榜 `x/web-interface/popular` | 30 |
| 二次元 | 动画区排行榜 `ranking/v2?rid=1` | 30 |
| AI | 搜索「AI」（热门排序，标题含 AI 关键词） | 30 |

## 怎么跑

- 依赖：Python 3.11+（实测 3.13）、`requests`（AI 搜索会用到 `~/.dsh/bili-duty/bili_credential.json` 里的登录 cookie，没有也能跑，只是结果可能不稳）
- 抓一次：`python main.py`
- 看本地看板：`python web.py` → http://127.0.0.1:8770
- 导出静态站：`python publish.py` → `docs/`
- 定时自动跑（每天 20:00）：Windows 计划任务「铃铛-热点雷达」→ `daily.py`（抓取 → 存库 → 发布到 GitHub Pages）
- 分区接口小工具：`python zones.py`（用法见文件顶部）

## 结构

| 文件 | 作用 |
|---|---|
| `hot.py` | 抓取（B站热门 / 动画区排行 / AI 搜索） |
| `store.py` | SQLite 存取（`hot_items`：platform、key、title、author、rank、heat、tname、snapshot_at…） |
| `main.py` | 抓一次并存库 |
| `web.py` | 本地看板服务（`/` 页面 + `/api/board` JSON） |
| `index.html` | 看板页面（纯 HTML/CSS/JS，无框架） |
| `topics.py` / `topics.json` / `common.py` | 话题词表 & jieba 共词（页面已关闭，留着可开） |
| `publish.py` | 导出静态站到 `docs/` |
| `daily.py` | 定时任务入口：抓取 → 存库 → 导出 → push 到 GitHub Pages |
| `zones.py` | B 站分区接口小工具 |
| `docs/` | GitHub Pages 静态站（`index.html` + `data.json`） |

## 说明

- 数据来自 B 站公开榜单，仅供学习/个人使用。
- 登录凭据（cookie）不进仓库，也不随静态站发布。
