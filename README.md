# Article Pipeline Skill

多账号公众号文章创作编排层，用于 [Hermes Agent](https://hermes-agent.nousresearch.com/)。

串联三个上游 skill 形成完整创作流程：选题锁定 → 写稿打磨 → 交付校准，并支持多账号批量出稿。

## 架构

```
┌─────────────────────────────────────┐
│         article-pipeline            │  ← 编排层（本仓库）
│  流程定义、校准拼接、账号特化配置    │
├─────────────────────────────────────┤
│  content-calibration                │  ← 校准层（你自己维护）
│  打分、盲预测、复盘、rubric升级      │
├──────────┬──────────────────────────┤
│dbskill-  │ khazix-writer           │  ← 方法论底座（上游直接覆盖）
│content-  │ 风格底座、文章原型、     │
│workflow  │ 四层自检                 │
│选题方法、│                          │
│爆款扫描、│                          │
│去AI味、  │                          │
│写作自检  │                          │
└──────────┴──────────────────────────┘
```

三层分离：上游方法论更新时直接覆盖，编排层和校准层不受影响。

## 功能

- **16步完整流程**：从读定位到T+N复盘，覆盖创作全链路
- **3个校准拼接点**：写前打分闸门、盲预测、复盘反馈，形成预测-实绩闭环
- **多账号批量出稿**：跨号排重、自动配色、串行优先避免超时
- **账号特化**：每个号独立配置定位、调性、禁用句式、配色偏好
- **月度选题规划**：复盘验证支柱60%+，不押注未验证方向

## 安装

### 前置依赖

1. [Hermes Agent](https://hermes-agent.nousresearch.com/) 已安装并运行
2. 三个上游 skill 已安装：

```bash
# dbskill 体系（包含 dbskill-content-workflow + 独立子技能）
# 详见 https://github.com/dontbesilent2025/dbskill

# khazix-writer（写作风格底座）
# 详见 https://github.com/songxrui/khazix-writer

# content-calibration（内容校准，自行实现或参考）
# 详见 https://github.com/XBuilderLAB/cheat-on-content
```

### 安装本 Skill

**方式一：直接 clone**

```bash
cd ~/.hermes/skills/social-media/  # 或你的 Hermes skills 目录
git clone https://github.com/yanglaoshi-ai/article-pipeline-skill.git article-pipeline
```

**方式二：手动复制**

将 `SKILL.md` 和 `references/` 目录复制到你的 skills 目录下任意位置。

### 配置

1. 复制账号配置模板：

```bash
cp templates/accounts-template.yaml accounts.yaml
```

2. 编辑 `accounts.yaml`，填入你自己的账号信息：

```yaml
accounts:
  - name: "你的账号名"
    platform: "公众号"
    positioning: "面向谁，解决什么问题"
    tone: "调性关键词"
    positioning_doc: "/path/to/your/positioning-doc.md"
    color_preference: "主色调描述"
    banned_patterns:
      - "禁止使用的句式1"
      - "禁止使用的句式2"
```

3. 确认各账号的定位文档和日更规划文件存在于配置的路径

## 使用

在 Hermes 对话中说：

- **"今天发什么"** / **"帮我出一篇"** → 触发单篇完整创作流程
- **"来一批新文章"** / **"3个号各来一篇"** → 触发批量多号出稿
- **"重新规划本月选题"** → 触发月度选题规划
- **"已发布"** → 触发发布登记
- **"复盘"** → 触发T+N复盘

## 目录结构

```
article-pipeline-skill/
├── SKILL.md                          # 主技能文件
├── README.md                         # 本文件
├── LICENSE                           # MIT
├── templates/
│   └── accounts-template.yaml        # 账号配置模板
└── references/
    └── upstream-update-procedure.md  # 上游 skill 更新流程
```

## 上游更新

上游 skill 有新版本时，按 `references/upstream-update-procedure.md` 操作。核心原则：

- 上游直接覆盖，本 skill 不受影响
- 覆盖后验证，确认自定义文件未被覆盖
- 如果上游核心流程步骤顺序变了，手动对齐本 skill 的步骤编号

## 致谢

本 skill 站在以下项目的肩膀上：

- [dbskill](https://github.com/dontbesilent2025/dbskill) — 内容创作方法论体系
- [khazix-writer](https://github.com/songxrui/khazix-writer) — 写作风格底座
- [cheat-on-content](https://github.com/XBuilderLAB/cheat-on-content) — 内容校准思路

## License

MIT
