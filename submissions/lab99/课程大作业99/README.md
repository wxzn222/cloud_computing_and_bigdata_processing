# 课程大作业 99：知识库更新后的缓存策略对照

- 姓名：何嘉欣
- 学号：2410311411
- 项目号：99
- 题目：规则查询服务在知识库更新后，为什么还会返回旧答案？
- 正式证据运行号：`80619caaf58e4d9f8abb3cb9171d09ef`
- 证据截图：`evidence/comparison.png`

## 1. 项目要解决的问题

规则查询服务通常会给回答加缓存。如果缓存键只包含问题和角色，而不包含数据版本和索引版本，那么知识库更新后，同一个问题仍会命中更新前的旧答案。

本项目实现并对照两种缓存键：

1. **naive 策略**：只缓存“规范化问题 + 角色 + 生成器”。
2. **versioned 策略**：在 naive 基础上再加入 `source_sha256` 和 `index_version`。

两组使用同一个本地 HTTP 查询服务、同一批问题和同一个检索回答逻辑；唯一改变的是缓存键是否包含数据版本和索引版本。

## 2. 输入、处理流程和输出

**输入**

- 课程规则文档：`data/raw/documents.jsonl`
- 5 个查询问题，覆盖用户配额、日志保留天数和回答缓存规则
- v1 语料：直接复制课程当前文档
- v2 语料：在临时副本中追加 `quota` 第 3 版（120 → 240 分钟）和 `retention` 第 2 版（7 → 14 天）

原始 `data/raw/documents.jsonl` 和 `data/indexes/` 不会被修改。v1、v2 语料和索引都位于临时目录，运行结束后自动清理。

**处理流程**

1. 为 v1 和 v2 分别构建课程 `coursekit.intelligence` 的词法索引，两个索引具有不同的 `source_sha256` 和 `index_version`。
2. 启动绑定 `127.0.0.1` 临时端口的本地 HTTP 服务，提供 `POST /query` 和 `POST /reindex`。
3. 在 v1 上让两种缓存策略各执行 5 个问题 × 8 次 = 40 次请求，先完成缓存预热，再记录重复查询。
4. 通过 `POST /reindex` 在不重启服务的情况下切换到 v2 索引。
5. 在 v2 上用相同问题、相同顺序、相同重复次数再执行 40 次请求。
6. 将每次 HTTP 响应与“绕过缓存、直接按当前索引计算”的答案逐字比较，统计旧内容复返次数、事实正确数和延迟。

**输出**

- `phase1`：知识库更新前的对照结果
- `reindex`：服务切换到 v2 索引后的版本信息
- `phase2`：知识库更新后的对照结果
- `verification`：源文档解析值、无缓存答案、HTTP 状态和权限隔离检查
- `evidence/`：项目 99 的原始运行 JSON、同名 HTML、截图和详细结果 JSON

## 3. 个人实现的关键功能

核心实现位于 `cache_policy.py`：

- `NaiveQuestionCache.build_key()`：返回 `(规范化问题, role, generator)`，故意不包含版本信息。
- `VersionedQuestionCache.build_key()`：返回 `(规范化问题, role, generator, source_sha256, index_version)`。
- `QueryEngine.query()`：只在缓存未命中时调用课程检索/摘录逻辑，命中时直接返回缓存答案，并在响应中保留 `served_index_version` 和 `current_index_version`。
- `QueryEngine.switch_index()`：切换当前索引但不主动清空缓存，用来真实暴露 naive 缓存跨版本命中旧内容的问题。
- `CacheHTTPServer` 和 `QueryRequestHandler`：用标准库实现可实际发起 HTTP 请求的本地查询服务。

`benchmark.py` 负责构建临时语料、启动服务、发送请求、与无缓存 oracle 比较并输出实测指标。`test_cache_policy.py` 包含 5 个单元测试，覆盖空白规范化、角色隔离、版本键变化和切换索引后的新旧答案行为。

## 4. 正确性验证

本项目的指标口径如下：

- `stale_content_returns`：HTTP 返回的答案与当前版本无缓存 oracle 答案不一致的次数，数值越小越好。
- `correct_fact_answers`：答案包含当前版本源文档事实的次数。
- `old_version_responses`：响应中携带的 `source_sha256` 不是当前版本哈希的次数。
- `server_p95_ms`：服务端 `QueryEngine.query()` 内部耗时（包含缓存查找和未命中时的检索/摘录）。
- `client_p95_ms`：客户端一次 HTTP 往返耗时，包含本机连接建立开销，只作辅助参考。

验证结果：

- 直接解析最新源文档：v1 为配额 120 分钟、日志保留 7 天；v2 为配额 240 分钟、日志保留 14 天。
- v1 与 v2 的 `source_sha256`、`index_version` 均不同。
- 5 个无缓存 oracle 答案在 v1、v2 中都包含预期事实。
- 所有业务请求、`/reindex` 和角色隔离检查的 HTTP 状态均为 200。
- `public` 查询内部维护窗口被拒答，`internal` 查询能返回“周日03:00”，说明角色也是缓存键的一部分。
- 版本化策略更新后旧内容复返 0 次；naive 策略复返 24 次，证明对照确实发生了。

## 5. 实测结果

以下是正式证据运行 `80619caaf58e4d9f8abb3cb9171d09ef` 的真实结果。每组请求数为 40（5 个问题 × 8 次）。

| 阶段 | 策略 | 命中/未命中 | 旧内容复返 | 正确事实 | 旧版本响应 | 服务端 P95 | HTTP 客户端 P95 |
|---|---|---:|---:|---:|---:|---:|---:|
| v1 更新前 | naive | 35 / 5 | 0 | 40/40 | 0 | 1.5420 ms | 24.1209 ms |
| v1 更新前 | versioned | 35 / 5 | 0 | 40/40 | 0 | 1.7282 ms | 23.7465 ms |
| v2 更新后 | naive | 40 / 0 | **24** | **16/40** | **40** | 0.0147 ms | 20.4371 ms |
| v2 更新后 | versioned | 35 / 5 | **0** | **40/40** | **0** | 1.3172 ms | 26.6381 ms |

`POST /reindex` 返回 200，响应中的 `source_sha256` 为 `5d27e31d...ff49`，`index_version` 为 `1556f9ec...5441a`。服务没有重启，缓存也没有被手动清空，版本变化仅由请求键和索引状态触发。

## 6. 结果解释、代价和局限

**结果解释**

更新后，naive 策略的 40 次请求全部命中旧缓存。其中配额和日志保留相关的 3 个问题合计 24 次返回了旧内容；另外 2 个未变化的问题内容仍正确，但响应携带的仍是旧数据版本，因此 40 次都属于旧版本响应。版本化策略在索引切换后为 5 个问题各重新计算一次，后续 35 次命中新版本缓存，没有返回旧内容。

**代价**

版本化策略在知识库更新后需要为每个问题重新计算一次。本次小语料中，5 次未命中的服务端平均耗时约 1.35 ms；更新后的服务端 P95 从 naive 的 0.0147 ms 上升到 1.3172 ms。这是防止旧内容复返所付出的重新计算代价。对于 5 个问题的小型合成语料，这个代价仍远低于一次实际网络请求的波动；生产环境需要结合语料大小、查询量和缓存后端另行测量。

**局限**

- 结果是单机、单进程本地 HTTP 服务和合成规则文档，不代表真实云端延迟或高并发吞吐。
- 缓存是在进程内存中的字典，不是 Redis 等分布式缓存；正式部署时还应考虑共享缓存中的版本失效、原子切换和多实例一致性。
- 索引构建和回答摘要使用课程现有词法检索和确定式摘录，不加载本地模型权重；本实验比较的是缓存正确性，不是生成质量。
- 延迟结果受本机 CPU、Python 进程启动和 Chrome/系统负载影响，表内数字只对应本次运行。

## 7. 怎样复现

在课程仓库根目录打开 PowerShell，执行：

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -m coursekit identity --student-id 2410311411 --lab 99 --stage start
.\.venv\Scripts\python.exe .\submissions\lab99\课程大作业99\test_cache_policy.py
.\.venv\Scripts\python.exe -m coursekit capture --lab 99 --stage comparison -- .\.venv\Scripts\python.exe .\submissions\lab99\课程大作业99\benchmark.py
```

如果只解压了提交包，将项目目录放在课程根目录下，并把上面的脚本路径改成实际解压路径即可；`benchmark.py` 会自动向上寻找同时包含 `coursekit/` 和 `data/raw/documents.jsonl` 的课程根目录。

## 8. 文件说明

- `cache_policy.py`：两种缓存策略、查询引擎和本地 HTTP 服务
- `benchmark.py`：完整对照、独立校验和结果输出
- `test_cache_policy.py`：缓存键与版本切换的单元测试
- `requirements.txt`：依赖说明；不需要额外安装第三方包
- `evidence/80619caaf58e4d9f8abb3cb9171d09ef-comparison.json`：项目 99 原始运行记录
- `evidence/80619caaf58e4d9f8abb3cb9171d09ef-comparison.html`：带原生学号、项目号和 run_id 的证据页面
- `evidence/comparison.png`：Chrome 打开的正式证据截图
- `evidence/comparison_details.json`：包含完整指标、哈希和校验结果的详细 JSON
- `evidence/comparison_details.json.identity.json`：详细 JSON 的身份与哈希旁证
