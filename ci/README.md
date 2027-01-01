# ci · GitHub Actions 测试矩阵

工作流已正式启用：[`.github/workflows/tests.yml`](../.github/workflows/tests.yml)。本目录的 `github-actions-tests.yml` 是同一份工作流的副本，便于对照与备份。

工作流内容：在 **Ubuntu 24.04 × Python 3.9 / 3.10 / 3.11 / 3.12** 四个矩阵任务上运行

1. `python -m boardlens selftest`（11 项离线自检）
2. 全部离线测试（`tests.test_boardlens_audit / knowledge / providers / consensus / web / cli / diff`，走本地 Mock / 本地回环；2026-12-31 为 138 个，2027-01-01 加入 Kimi provider 与截断 / 温度用例后为 145 个）
3. 3 个硬件校验脚本（`tests/test_connectivity.py`、`test_drc.py`、`test_process.py`）

## 启用过程（真实记录，2026-12-31）

1. **首次推送被拒**：提交里包含 `.github/workflows/tests.yml` 时，GitHub 返回

   ```text
   ! [remote rejected] main -> main (refusing to allow an OAuth App to create or update workflow `.github/workflows/tests.yml` without `workflow` scope)
   ```

   原因是 `gh` CLI 的 OAuth 令牌只有 `gist, read:org, repo` 权限。GitHub 要求 OAuth 令牌额外具备 `workflow` scope 才能创建或修改工作流文件（防止第三方 OAuth 应用借 CI 执行代码或读取 Secrets）。当时先把工作流暂存为 `ci/github-actions-tests.yml` 模板提交，没有把 CI 写成已启用。

2. **补充 `workflow` 权限**：`gh auth refresh -h github.com -s workflow`，在浏览器完成设备授权后 `gh auth status` 显示 `Token scopes: 'gist', 'read:org', 'repo', 'workflow'`，随后把工作流放回 `.github/workflows/tests.yml` 推送（提交 `3da6cc5`）。

3. **第一次运行（run 52966473366）**：Python 3.10 / 3.11 / 3.12 三个任务成功；**Python 3.9 在 `actions/setup-python@v5` 步骤失败**：

   ```text
   The version '3.9' with architecture 'x64' was not found for Ubuntu 26.04.
   ```

   原因：GitHub 当前的 `ubuntu-latest` 已指向 Ubuntu 26.04，而 `actions/setup-python` 还没有该系统的 Python 3.9 构建。修复：把工作流和本目录模板的 `runs-on` 从 `ubuntu-latest` 固定为 `ubuntu-24.04`（提交 `a517a34`）。

4. **第二次运行（run 52967407540）**：Python 3.9 安装成功，但测试步骤失败，暴露出一个真实的 Python 3.9 兼容 bug：

   ```text
   TypeError: write_text() got an unexpected keyword argument 'newline'
   ```

   `Path.write_text(newline=...)` 的 `newline` 参数是 Python 3.10 才加入的。`boardlens/cli.py` 的 `_write_file`（影响 `review` / `diff` / `ask` 导出）与 `tests/live_model_check.py` 都用了它，10 个用例因此在 3.9 上失败。修复：改用 `open(..., "w", encoding="utf-8", newline="\n")`（提交 `5f89ba7`）。这是 CI 实际抓出的问题，Windows 本机（Python 3.11）此前无法发现。

5. **第三次运行（run 52967714872，head `5f89ba7`）**：**Python 3.9 / 3.10 / 3.11 / 3.12 四个任务全部成功**。

   <https://github.com/ylangcat/WindTune-C3/actions/runs/52967714872>

6. **回填文档后的运行（run 52969034148，head `d6ddce0`）**：README / 手册 / CI 文档同步后再次四个版本全部成功，确认文档改动没有影响测试。

   <https://github.com/ylangcat/WindTune-C3/actions/runs/52969034148>

## 本地等价复现

```powershell
python -X utf8 -m boardlens selftest
python -X utf8 -m unittest tests.test_boardlens_audit tests.test_boardlens_knowledge tests.test_boardlens_providers `
                   tests.test_boardlens_consensus tests.test_boardlens_web tests.test_boardlens_cli `
                   tests.test_boardlens_diff
python -X utf8 tests/test_connectivity.py
python -X utf8 tests/test_drc.py
python -X utf8 tests/test_process.py
```

本机实跑结果（Windows / Python 3.11.7）：2026-12-31 为 `selftest` 11/11、`Ran 138 tests ... OK`、3 个硬件脚本全部 `RESULT: PASS`；2027-01-01 加入 `moonshot` provider 与截断 / 温度用例后为 `selftest` 11/11、`Ran 145 tests ... OK`，3 个硬件脚本仍全部 `RESULT: PASS`。

## 维护提示

- 修改工作流时请同步更新 `.github/workflows/tests.yml` 与本目录的 `github-actions-tests.yml`。
- 不要改回 `ubuntu-latest`：在 `actions/setup-python` 支持 Ubuntu 26.04 的 Python 3.9 之前，3.9 任务会继续在安装步骤失败。
- 推送工作流文件的令牌必须带 `workflow` scope；`gh auth status` 可查看当前 scope。
