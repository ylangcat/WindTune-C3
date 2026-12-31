# ci · GitHub Actions 工作流模板

`github-actions-tests.yml` 是已经写好的 CI 工作流：在 Ubuntu × Python 3.9 / 3.10 / 3.11 / 3.12 上运行 `python -m boardlens selftest`（11 项）、7 组 138 个离线测试和 3 个硬件校验脚本。

## 为什么放在 `ci/` 而不是 `.github/workflows/`

2026-12-31 首次推送时，GitHub 拒绝了包含 `.github/workflows/tests.yml` 的提交：

```text
! [remote rejected] main -> main (refusing to allow an OAuth App to create or update workflow `.github/workflows/tests.yml` without `workflow` scope)
```

当前 `gh` 登录令牌的权限是 `gist, read:org, repo`，不含 `workflow`。本仓库没有也不应该在仓库里存放带 `workflow` 权限的令牌，所以先以模板形式提交，等维护者用有 `workflow` 权限的令牌启用。

## 启用方法（任选其一）

1. **命令行**（令牌需带 `workflow` 权限）：

   ```powershell
   gh auth refresh -h github.com -s workflow
   mkdir .github\workflows -Force
   Copy-Item ci\github-actions-tests.yml .github\workflows\tests.yml
   git add .github\workflows\tests.yml
   git commit -m "ci: 启用 GitHub Actions 测试矩阵"
   git push origin main
   gh run list --limit 5        # 预期出现 tests 运行；gh run watch 查看结果
   ```

2. **网页**：在 GitHub 仓库页面新建 `.github/workflows/tests.yml`，粘贴 `github-actions-tests.yml` 的内容并提交。

启用后工作流会自动在 push / PR 时运行；也可以删掉模板文件，只保留 `.github/workflows/tests.yml`。

## 在本地等价复现

```powershell
python -X utf8 -m boardlens selftest
python -X utf8 -m unittest tests.test_boardlens_audit tests.test_boardlens_knowledge tests.test_boardlens_providers `
                   tests.test_boardlens_consensus tests.test_boardlens_web tests.test_boardlens_cli `
                   tests.test_boardlens_diff
python -X utf8 tests/test_connectivity.py
python -X utf8 tests/test_drc.py
python -X utf8 tests/test_process.py
```

2026-12-31 在 Windows（Python 3.11.7）本机实跑结果：`selftest` 11/11 通过；`Ran 138 tests ... OK`；3 个硬件脚本全部 `RESULT: PASS`。
