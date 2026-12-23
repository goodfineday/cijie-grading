# v1.31.0 Git 历史与旧资产清理记录（HISTORY_PURGE）

## 做了什么

1. **备份**：清理前用 `git bundle create ... --all` 保存完整旧仓库到工作区（约 11 MB），**不放入仓库、不推送**；如需完全丢弃旧副本，请删除该备份文件。
2. **重写历史**：用 `git filter-branch --index-filter` 从全部 42 个提交中移除以下路径的 blob：
   - `data/cijie_lexicon.tsv`（旧 wordfreq 派生默认词库）
   - `src/cijie/data/cijie_lexicon.tsv`（随包副本）
   - `data/cijie_lexicon_mit.tsv`（v1.28 MIT FrequencyWords 派生词库）
   - `data/external/frequencywords_en_zipf.tsv`（MIT FrequencyWords 原始频率表）
   清空 `refs/original`、过期 reflog 并 `git gc --prune=now --aggressive` 后，本地对象库只剩 **1 个** `data/cijie_lexicon.tsv` blob（当前 15,753 词干净版，57 列含 `zipf_source`），`.git` 体积由 29.6 MB 降到 5.5 MB。
3. **恢复干净数据**：在重写后的末尾补一个提交，只加入当前干净词库 `data/cijie_lexicon.tsv` 与 `src/cijie/data/cijie_lexicon.tsv`（SHA-256 相同）。因此 v1.31.0 及以后提交包含干净词库，v1.30 及更早 tag 只保留代码与文档、**不含任何词库数据 blob**。
4. **推送与远端重写**：本地 `git push --force` 被网络重置，改用 GitHub Git Data API 逐提交上传树对象（blob 按内容 SHA 复用）。
   - 远端 `main` 重写后干净树 tip：`a5c7736890c596025a65cde26082210f5b939486`（42 个提交；文件树 532 个文件，与本地一致）；文档收尾提交后最终 tip 为 `c1f696c131b13cd1e1228ea38a4d4452dea1449a`。
   - 本地 HEAD：`fdb8100239e8d89b27562bd437548f407f9b7925`（与远端 tip 内容树相同，提交 SHA 因 API 重建而不同；本地 `origin/main` 与远端不同步时以 GitHub 为准）。
   - 29 个本地 tag + v1.31.0 tag 共 **30 个标签**已重建并指向重写后的提交；v1.30.0 及更早 tag 的树不含词库 blob。
5. **旧 Release 资产**：删除 **< v1.30.0 的 20 个 Release 的 40 个资产**（v1.27–v1.29 旧 wheel/tar.gz 均含旧词库；更早版本同理），保留 Release 记录；仅保留：
   - v1.30.0：`cijie_grading-1.30.0-py3-none-any.whl`（1,651,558 B）、`cijie_grading-1.30.0.tar.gz`（1,636,971 B）——已是自有词频干净数据。
   - v1.31.0：`cijie_grading-1.31.0-py3-none-any.whl`（1,671,092 B）、`cijie_grading-1.31.0.tar.gz`（1,653,396 B），Release ID `494709835`。

## 尚未清零的边界（必须如实说明）

- **GitHub 旧对象缓存**：清理后实测旧提交 `e03c2fa453a4585d4739cf28c57a5a66c13a5916` 仍可通过 GitHub API 按 SHA 读取（GitHub 不会立即物理删除不可达对象，也无法由用户直接 purge）。因此本仓库做到的是“引用层面与资产层面全部切换为干净数据”，**不能承诺 GitHub 服务器上旧对象已即刻物理消失**。
- 如需绝对清零，可选：① 联系 GitHub Support 清理缓存/GC；② 新建一个空白仓库，只推送当前干净历史（本仓库 v1.31.0 的 `git archive`/bundle 或 API 树都可直接推送），随后归档/删除旧仓库。两种都涉及账号层操作，未在本轮擅自执行。
- 旧 tag（v1.4–v1.30）指向重写后的提交，仅作版本历史标记；这些提交不再含 `cijie_lexicon*.tsv` 数据文件，复现旧版需从 v1.30+ 或干净词库重新构建。
- 本地备份 bundle 仍保留旧历史，仅在工作区；如确认不需要回滚，请删除。

## 校验命令（只读）

```powershell
git rev-list --objects --all | Select-String 'cijie_lexicon_mit|frequencywords_en_zipf'   # 应为空
git rev-list --objects --all | Select-String 'cijie_lexicon\.tsv'                          # 仅当前干净 blob
git ls-tree -r v1.30.0 | Select-String 'cijie_lexicon.tsv'                                # 应为空
git ls-tree -r v1.31.0 | Select-String 'cijie_lexicon.tsv'                                # 2 个干净词库文件
```