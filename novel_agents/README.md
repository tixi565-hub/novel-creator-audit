# 多Agent协作小说创作系统 - 快速开始指南

> 本系统基于 novel-creator-skill 编辑团队协议，在 CoPaw 环境中实现多Agent协作。

---

## 🚀 快速开始

### 第一步：确保系统已安装

```bash
cd /home/tixi562/.copaw/workspaces/default
ls novel_agents/
```

应该看到以下目录结构：
```
novel_agents/
├── agents/              # Agent 定义文件
├── scripts/             # 管理脚本
├── NOVEL_TEAM_SKILL.md # 核心 SKILL
└── README.md           # 本文件
```

---

### 第二步：创建或选择一个小说项目

```bash
# 方式1：使用 novel-creator-skill 一键开书
python3 scripts/novel_flow_executor.py one-click \
  --project-root ./我的小说 \
  --title "星际探索者" \
  --genre "科幻" \
  --idea "人类在22世纪发现了一颗适宜居住的星球..."

# 方式2：查看已有项目
ls -la 我的小说/
```

---

### 第三步：启动多Agent协作

#### 方式1：使用命令行

```bash
# 运行完整工作流
python3 novel_agents/scripts/editorial_workflow.py run \
  --project-root ./我的小说 \
  --chapter 1 \
  --direction "主角首次进入新星球"
```

#### 方式2：在对话中直接命令

在对话中输入以下命令：

```
/启动编辑团队 --项目路径 ./我的小说 --章节 1
```

系统会自动执行：
1. 生成上下文快照
2. 召唤策划主编 → 生成 Chapter Brief
3. 召唤写作特工 → 生成正文
4. 并行召唤审核者 × 2
5. 汇总判定
6. 保存章节

---

## 📋 命令参考

### 团队管理

| 命令 | 功能 | 用法 |
|------|------|------|
| `/启动编辑团队` | 启动团队工作流 | `/启动编辑团队 --项目路径 ./我的小说 --章节 1` |
| `/团队状态` | 查看审核历史 | `/团队状态` |
| `/团队快照` | 生成上下文快照 | `/团队快照 --项目路径 ./我的小说` |
| `/需要人工介入` | 检测人工审查需求 | `/需要人工介入 --项目路径 ./我的小说` |

### 创作命令

| 命令 | 功能 |
|------|------|
| `/继续写` | 执行完整章节流程（检索→写作→门禁→索引更新） |
| `/一键开书` | 初始化新小说项目 |
| `/写作` | 单章草稿创作 |
| `/改纲续写` | 修改大纲后级联更新 |

### 审核命令

| 命令 | 功能 |
|------|------|
| `/剧情检索` | RAG检索相关剧情片段 |
| `/检查一致性` | 检查设定/角色/时间线冲突 |
| `/风格校准` | 检测文风偏移 |
| `/校稿` | 两遍式去AI味润色 |

---

## 🎯 使用示例

### 示例1：创建新书并开始写作

```bash
# 1. 一键开书
python3 scripts/novel_flow_executor.py one-click \
  --project-root ./我的第一本小说 \
  --title "星际探索者" \
  --genre "科幻" \
  --idea "人类发现新星球..." \
  --target-words 500000

# 2. 查看生成的文件
ls 我的第一本小说/00_memory/

# 3. 启动编辑团队
python3 novel_agents/scripts/editorial_workflow.py run \
  --project-root ./我的第一本小说 \
  --chapter 1
```

### 示例2：继续写作

```bash
# 1. 查看当前状态
cat 我的第一本小说/00_memory/novel_state.md

# 2. 继续写下一章
python3 scripts/novel_flow_executor.py continue-write \
  --project-root ./我的第一本小说 \
  --query "探险队遇到第一个挑战"

# 3. 查看团队状态
python3 novel_agents/scripts/team_manager.py status \
  --project-root ./我的第一本小说
```

---

## 📁 项目结构

```
我的小说/
├── 00_memory/                    # 记忆系统
│   ├── novel_plan.md            # 主线计划
│   ├── novel_state.md           # 当前状态
│   ├── story_graph.json         # 知识图谱
│   ├── outline_anchors.json     # 大纲锚点
│   ├── character_tracker.md     # 角色追踪
│   ├── timeline.md              # 时间线
│   ├── foreshadowing_tracker.md # 伏笔追踪
│   └── retrieval/               # RAG检索索引
├── 02_knowledge_base/            # 知识库
│   └── *.md                     # 各类设定文件
├── 03_manuscript/               # 章节正文
│   └── 第N章-标题.md
├── 04_editing/                  # 编辑与门禁
│   └── gate_artifacts/
│       └── 第N章-标题/
│           ├── gate_result.md
│           └── gate_result.json
└── .team/                       # 团队工作状态
    ├── latest_snapshot.json
    └── review_history.json
```

---

## 🔧 故障排除

### Q: 命令不生效？
A: 确保在正确的目录下执行：
```bash
cd /home/tixi562/.copaw/workspaces/default
```

### Q: 门禁一直不通过？
A: 查看门禁报告了解具体原因：
```bash
cat 我的小说/04_editing/gate_artifacts/第1章-标题/gate_result.md
```

### Q: 如何修改大纲？
A: 必须使用 `/改纲续写` 命令，否则索引不会同步更新：
```bash
python3 scripts/novel_flow_executor.py revise-outline \
  --project-root ./我的小说 \
  --from-chapter 5 \
  --change-description "调整主线走向"
```

---

## 📚 更多信息

- **核心 SKILL**: `novel_agents/NOVEL_TEAM_SKILL.md`
- **Agent 定义**: `novel_agents/agents/`
- **管理脚本**: `novel_agents/scripts/`
- **原版 novel-creator-skill**: `novel-creator-skill/`

---

## 🎉 下一步

1. 查看 `NOVEL_TEAM_SKILL.md` 了解完整系统
2. 查看 `agents/` 目录了解各 Agent 定义
3. 查看 `scripts/` 目录了解管理工具
4. 运行一个示例开始创作！

---

**祝创作愉快！** 📝✨
