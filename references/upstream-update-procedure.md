# 上游 Skill 更新流程

## 架构原则

三层分离，互不干扰：

| 层 | Skill | 维护方 | 更新策略 |
|---|---|---|---|
| 上游方法论 | `dbskill-content-workflow`, `khazix-writer` | 上游作者 | 直接覆盖 |
| 编排层 | `article-pipeline` | 你自己 | 自己维护 |
| 校准层 | `content-calibration` | 你自己 | 自己维护 |

上游更新时：覆盖上游 → 验证 → 如果核心流程步骤顺序变了，手动对齐 pipeline。

## 上游源

| Skill | GitHub 源 | 版本确认方式 |
|---|---|---|
| dbskill (复合) | `dontbesilent2025/dbskill` | 仓库根目录 `VERSION` 文件 |
| khazix-writer | `songxrui/khazix-writer` | SKILL.md 中的 `version:` 字段 |
| cheat-on-content (→ content-calibration 参考) | `XBuilderLAB/cheat-on-content` | `git log --oneline -3` |

## 更新步骤

### 1. Clone / Pull 上游

```bash
# 创建临时目录
VENDOR_DIR="{{YOUR_VENDOR_DIR}}"  # 例如 /tmp/skill-upstreams
mkdir -p "$VENDOR_DIR"

# dbskill
cd "$VENDOR_DIR"
git clone https://github.com/dontbesilent2025/dbskill.git dbskill-upstream

# cheat-on-content (已存在则 pull)
cd "$VENDOR_DIR/cheat-on-content" && git pull || git clone https://github.com/XBuilderLAB/cheat-on-content.git "$VENDOR_DIR/cheat-on-content"

# khazix-writer
cd "$VENDOR_DIR"
git clone https://github.com/songxrui/khazix-writer.git khazix-upstream
```

### 2. 对比版本

```bash
# 查上游版本号
cat "$VENDOR_DIR/dbskill-upstream/VERSION"
head -10 "$VENDOR_DIR/khazix-upstream/SKILL.md" | grep version
git -C "$VENDOR_DIR/cheat-on-content" log --oneline -3

# 查当前安装版本（检查文件修改时间）
stat {{YOUR_SKILLS_DIR}}/productivity/dbskill-content-workflow/SKILL.md
stat {{YOUR_SKILLS_DIR}}/productivity/khazix-writer/SKILL.md
```

### 3. 覆盖上游 Skill

```bash
SKILLS_DIR="{{YOUR_SKILLS_DIR}}"  # Hermes skills 目录
BACKUP_SUFFIX=".bak.$(date +%Y%m%d)"

# 备份
cp -r "$SKILLS_DIR/productivity/khazix-writer" "$SKILLS_DIR/productivity/khazix-writer$BACKUP_SUFFIX"

# 覆盖 SKILL.md
cp "$VENDOR_DIR/khazix-upstream/SKILL.md" "$SKILLS_DIR/productivity/khazix-writer/SKILL.md"

# 复制新增的 references 文件
cp "$VENDOR_DIR/khazix-upstream/references/"*.md "$SKILLS_DIR/productivity/khazix-writer/references/" 2>/dev/null

# 不要覆盖你自己的 references（如整合笔记等自定义文件）
```

### 4. 同步独立子技能

```bash
# 将 dbskill 上游独立 skill 复制到对应目录
for skill in dbs-good-question dbs-content dbs-xhs-title dbs-hook dbs-ai-check; do
  cp "$VENDOR_DIR/dbskill-upstream/skills/$skill/SKILL.md" "$SKILLS_DIR/research/$skill/SKILL.md"
done

# 也在 dbskill-content-workflow 的 references 里存一份
for skill in dbs-good-question dbs-content dbs-xhs-title dbs-hook dbs-ai-check dbs-content-system; do
  cp "$VENDOR_DIR/dbskill-upstream/skills/$skill/SKILL.md" "$SKILLS_DIR/productivity/dbskill-content-workflow/references/$skill.md"
done
```

### 5. 更新 content-calibration

cheat-on-content 的适配器更新不需要覆盖你的 SKILL.md（那是你定制的），但要：

- `git pull` 更新 vendor 源码
- 检查 `skills/cheat-retro/SKILL.md` diff 看是否有新的适配器或流程变化
- 将新适配器信息补入你的 `content-calibration` SKILL.md

### 6. 验证

- 检查覆盖后的 SKILL.md 行数和内容是否合理
- 确认你的自定义 references 没有被覆盖
- 确认 article-pipeline 仍然引用正确的上游路径

### 7. 清理

```bash
rm -rf "$VENDOR_DIR/dbskill-upstream"
rm -rf "$VENDOR_DIR/khazix-upstream"
rm -rf "$SKILLS_DIR/productivity/khazix-writer$BACKUP_SUFFIX"
```

## 踩坑记录

- **khazix-writer 仓库**：不在 dontbesilent 或 XBuilderLAB 下，而是 `songxrui/khazix-writer`。GitHub 搜索 "khazix writer" 可以找到。
- **GitHub clone 超时**：有时 git clone 对不存在仓库名会卡住，用 `timeout 60` 命令包裹。
- **dbskill 是复合 skill**：上游是多个独立 skill（dbs-good-question, dbs-content 等），你的 `dbskill-content-workflow` 是自己组装的复合方法论。更新时两者都要同步。
- **自定义 references 不属于上游**：你自己加的整合笔记等文件，覆盖上游时不要删。
