# BoardLens 改板差异：dump10.json → dump10-demo-broken-mono.json

- 结论：**REGRESSED**（出现回归）
- 摘要：出现 1 项新增 error/warning 问题（conn.open.MONO）；评分 97 → 82。
- 评分：97 → 82（-15）；审计判定：PASS_WITH_WARNINGS → FAIL
- 旧版 sha256：`2024ae6e39ef1409`；新版 sha256：`0e8b9a6891117542`

## 规模变化

| 项目 | 旧版 | 新版 | 变化 |
|---|---:|---:|---:|
| 走线 | 262 | 261 | -1 |

## 元件变化

- 无

## 网络连通性变化

- 新增 OPEN：MONO

## DRC 变化

- 无变化（合计 1）

## 工艺指标变化

- 无变化

## 问题清单变化

### 新增问题（1）

- `[error/connectivity]` **网络 MONO 未连通（2 个岛）**（conn.open.MONO）

## 回归判断

- 回归（新增 error/warning）：`conn.open.MONO`
