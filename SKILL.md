---
name: article-pipeline
description: |
  多账号公众号文章创作编排层。串联上游 skill（dbskill-content-workflow、khazix-writer、content-calibration），加入账号特化配置、校准拼接点和实战踩坑经验。
  触发方式：用户说"今天发什么""帮我出一篇""出今天的文章""来一批新文章""X个号各来一篇"时触发。
  上游 skill 只管方法论，本 skill 管流程编排和账号特化。上游更新时直接覆盖上游，本文件不受影响。
---

# 文章创作 Pipeline

本 skill 是编排层，不重复上游方法论，只做三件事：

1. **定义完整流程**：从读定位到复盘反馈，串联上游 skill 的步骤
2. **校准拼接**：把 `content-calibration` 的打分/预测/复盘嵌入创作流程
3. **账号特化**：每个号的配置、踩坑经验、排重规则

## 快速配置

首次使用前，必须完成以下配置：

1. 复制 `templates/accounts-template.yaml` 为 `accounts.yaml`，填入你自己的账号信息
2. 将 `{{CONTENT_DOCS_DIR}}` 替换为你存放定位文档和日更规划的目录路径
3. 确认三个上游 skill 已安装（见下方依赖说明）

### 依赖 Skill

| 上游 skill | 负责什么 | 安装来源 | 更新策略 |
|---|---|---|---|
| `dbskill-content-workflow` | 选题方法论、标题/开头/AI味检测的 dbskill 思路、爆款扫描方法、去AI味实操清单、写作自检、HTML排版原则 | `github:dontbesilent2025/dbskill` | 上游更新直接覆盖 |
| `khazix-writer` | 正文起草风格底座、文章原型、四层自检 | `github:songxrui/khazix-writer` | 上游更新直接覆盖 |
| `content-calibration` | 内容打分、盲预测、复盘、rubric升级、数据复盘 | 自行实现或参考 `github:XBuilderLAB/cheat-on-content` | 自己维护 |

上游 skill 职责划分：

| 上游 skill | 负责什么 | 更新策略 |
|---|---|---|
| `dbskill-content-workflow` | 选题方法论、标题/开头/AI味检测、爆款扫描、去AI味实操、写作自检、HTML排版 | 上游更新直接覆盖 |
| `khazix-writer` | 正文起草风格底座、文章原型、四层自检 | 上游更新直接覆盖 |
| `content-calibration` | 内容打分、盲预测、复盘、rubric升级、数据复盘 | 自己维护 |

## 账号配置

读取路径：本 skill → `accounts.yaml`

配置格式见 `templates/accounts-template.yaml`。每个账号需要指定：

- **名称**：账号名
- **平台**：公众号 / 小红书 / 抖音 / B站等
- **定位**：面向谁、解决什么问题
- **调性**：内容风格关键词
- **定位文档路径**：该账号的详细定位和日更规划文件路径
- **配色偏好**：HTML 排版时的色系倾向

## 完整创作流程（16步）

当用户说"今天发什么""帮我出一篇"时：

### Phase 1: 选题锁定（步骤1-5）

**1. 读定位文档** — 读该账号的定位文档+日更规划（路径在 `accounts.yaml` 中配置），确认客群、内容支柱。不能跳过。

**2. 已发排重** — 必须同时查两个来源：
- ① 选题库发布追踪的状态（从文件开头读，不要只读 offset）
- ② 稿件目录里的 HTML/md 文件名
- 语义排重：情绪类账号按"行为动作+底层恐惧+关系位置"三层搜索
- 📤 发完回写（铁律）：立刻更新选题库状态和下篇应发

**3. 爆款扫描** — 走 `dbskill-content-workflow` 的爆款扫描方法（搜狗 curl / 本地爆款模式库）

**4. 选题锁定** — 走 `dbs-xhs-title` 思路打磨标题，输出 2-3 个备选

**5. 写前闸门** — 五题判断 + 选题双维度（可复制性+思考触发），不够就降级短内容

### Phase 2: 写稿+打磨（步骤6-10）

**6. 起草正文** — 走 `khazix-writer` 风格底座 + `dbs-content` 判断内容形式 + `dbs-hook` 打磨开头。结构按内容类型选，不是每篇都套四段式。

**7. 去 AI 味** — 走 `dbskill-content-workflow` 的去AI味实操清单 + `humanizer` 29项扫描。MD和HTML同步修改。

**8. 写作自检 5 条** — 走 `dbskill-content-workflow` → `references/写作自检原则.md`，去AI味之后、排版之前。

**9. 内容打分（校准拼接点①）** — 走 `content-calibration` 的"内容打分"流程。低分选题直接换掉，不白写。打分在排版之前——如果评分发现选题有问题，不用浪费排版时间。

**10. 排版 HTML** — 走 `dbskill-content-workflow` 的排版原则 + 配色规则，根据文章情绪自定义，不套模板。

**11. 生成封面图** — 用图片生成 API 生成文章封面图。脚本：`scripts/generate-cover.py`。
- 默认使用硅基流动 API（`baidu/ERNIE-Image-Turbo`）
- Prompt 构造：从文章标题和核心情绪提炼，加风格后缀（如"扁平插画风格"/"温暖手绘风格"），中英文混合提示词效果更好
- API Key：环境变量 `SILICONFLOW_API_KEY`（在 `.env` 或系统环境变量中配置）
- 输出：保存为 PNG 到稿件同目录，文件名 `{标题}-cover.png`
- 嵌入 HTML：在文章开头 `<img>` 标签引用本地图片，发布时替换为上传后的图片地址
- 如果生成失败或风格不满意，可重试（加 `--seed` 控制随机性），不影响后续流程
- 跳过条件：用户明确说不需要封面图时可跳过

### Phase 3: 交付+校准（步骤12-17）

**12. 预览** — 发 HTML 文件 + 封面图给用户确认

**13. 反馈调整** — 用户反馈后改

**14. 定稿交付** — 保存最终 HTML + MD + 封面图

**15. 启动预测（校准拼接点②）** — 定稿确认后、发布前，走 `content-calibration` 的"启动预测"流程，写盲预测日志。预测必须在看到实绩数据之前完成。

**16. 发布登记** — 用户说"已发布"后，走 `content-calibration` 的"已发布"流程，登记链接和发布时间，加入待复盘队列。

**17. T+N 复盘（校准拼接点③）** — 复盘窗口到期时提醒用户，走 `content-calibration` 的"复盘"流程。复盘结论影响下一步选题方向，并回写到内容系统。

## 校准拼接说明

| 拼接点 | 在流程中的位置 | 触发条件 | 目的 |
|---|---|---|---|
| ① 写前打分闸门 | 排版前（步骤9） | 每篇定稿都走 | 低分选题提前换掉 |
| ② 启动盲预测 | 定稿后、发布前（步骤14） | 每篇定稿都走 | 建立预测基准 |
| ③ T+N 复盘 | 发布后窗口到期（步骤16） | 用户说"已发布"或窗口到期 | 闭环：预测vs实绩→更新rubric→影响选题 |

### 复盘反馈回到选题的路径

复盘产出的关键信号：
- 方向有效 → 选题库标记"可系列化"，增加该支柱占比
- 方向天花板明显 → 控制发文比例
- 标题类型有效 → 写入 `rubric-memo.md`，下次选题优先
- 方向无效 → 标记"暂停"，减少该支柱占比

这些信号在步骤1"读定位文档"和步骤5"写前闸门"时被读取和使用。

## 批量多号出稿

当用户说"来一批新文章""X个号各来一篇"时：

1. **先确认覆盖哪些号** — 听到"X篇"先确认是多号各1篇还是单号X篇
2. **每个号先读定位文档和日更规划**
3. **跨号排重** — 同一主题只出现在一个号上，不同号切入角度和语感必须不同
4. **串行逐篇比并行更稳** — 完整流程单篇3-5分钟，并行超时风险高。如果并行，子代理只负责 MD 初稿+去AI味，HTML排版和质量检查由父代理统一做
5. **HTML逐号配不同色系** — 查 `accounts.yaml` 中各号配色偏好

## 月度选题规划

当用户说"重新规划本月选题"时，走 `dbskill-content-workflow` → `references/月度选题规划流程.md`。

核心原则：复盘验证的支柱压到60%+，不押注数据未验证的方向。规划前先走 `content-calibration` 的数据复盘。

## 实战踩坑记录

以下是社群贡献的经验，上游 skill 不会包含：

### 并行超时
- 完整11步单篇3-5分钟，子代理600s限制，并行2篇极易超时
- 应对：2篇以上串行逐篇；或子代理只写 MD 初稿，父代理统一排版和质检
- 超时后父代理直接接手，不必重新委派

### 语义排重
- 情绪号标题常换皮，不能只按文件名/标题精确匹配
- 按"行为动作+底层恐惧+关系位置"三层搜索
- 用户指出撞题后立刻删除重复草稿并换不同切口

### 禁用句式
- 各账号可自定义禁用句式列表，配置在 `accounts.yaml` 的 `banned_patterns` 字段
- MD和HTML同步修改，HTML文本可能被标签包裹，需匹配完整上下文

### 选题库状态管理
- 选题库≠未发清单，里面有已发内容
- 从选题库挑题必须先看发布追踪表状态，再扫稿件目录二次确认
- 发完必须回写选题库（铁律）

### 单号连续否定
- 用户连续否定一个方向时停止论证，切到不同支柱
- 优先从已有标题池挑，不现场硬造

## 上游更新策略

1. `dbskill-content-workflow` 更新 → 直接覆盖上游 skill 目录，本文件不受影响
2. `khazix-writer` 更新 → 直接覆盖上游 skill 目录，本文件不受影响
3. `content-calibration` → 自己维护，更新时注意与本文件的拼接点一致性
4. 如果上游核心流程变了（步骤顺序改了），需要手动对齐本文件的步骤编号

## 上游更新流程

详见 `references/upstream-update-procedure.md`。核心：三层分离，上游直接覆盖，pipeline 和 calibration 不受影响。

## 文件引用索引

本 skill 引用但不存在于自身目录下的文件：

| 文件 | 所属 skill | 用途 |
|---|---|---|
| `dbskill-content-workflow → references/账号配置速查.md` | dbskill-content-workflow | 各号配色、调性、标题公式 |
| `dbskill-content-workflow → references/爆款扫描实操.md` | dbskill-content-workflow | 爆款扫描方法 |
| `dbskill-content-workflow → references/写作自检原则.md` | dbskill-content-workflow | 写作自检5条 |
| `dbskill-content-workflow → references/月度选题规划流程.md` | dbskill-content-workflow | 月度选题规划 |
| `dbskill-content-workflow → references/公众号HTML排版原则.md` | dbskill-content-workflow | HTML排版5原则 |
| `dbskill-content-workflow → references/禁用句式改法指南.md` | dbskill-content-workflow | 禁用句式改法 |
| `dbskill-content-workflow → scripts/quality-check.py` | dbskill-content-workflow | 稿件质量检查脚本 |
| `dbskill-content-workflow → references/数据复盘流程.md` | dbskill-content-workflow | 数据复盘分析流程 |
