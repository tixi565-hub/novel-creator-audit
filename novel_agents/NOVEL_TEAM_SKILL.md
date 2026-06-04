# Novel Team - 多Agent协作小说创作系统

> **版本**: v1.0.0
> **基于**: novel-creator-skill 编辑团队协议
> **支持工具**: CoPaw 多Agent协作系统

---

## 目录

- [系统概述](#系统概述)
- [团队架构](#团队架构)
- [Agent 定义](#agent-定义)
- [工作流程](#工作流程)
- [快速开始](#快速开始)
- [命令参考](#命令参考)
- [质量门禁](#质量门禁)
- [铁律](#铁律)

---

## 系统概述

本系统基于 [novel-creator-skill](https://github.com/leenbj/novel-creator-skill) 的编辑团队协议，
在 CoPaw 多Agent环境中实现专业化的小说创作协作。

### 核心特点

| 特点 | 说明 |
|------|------|
| 职责分离 | 策划、写作、审核严格分离 |
| 双审核制 | 反AI编辑 + 连载核实官并行 |
| 质量门禁 | 五步闭环确保章节质量 |
| 长篇一致 | 知识图谱 + RAG 保障300万字一致性 |

---

## 团队架构

```
用户
  │
  ▼
┌─────────────────────────────────────────────────────────┐
│                    总编辑 (Chief Editor)                │
│         协调所有子Agent，汇总报告，作最终裁判           │
└─────────────────────────────────────────────────────────┘
  │
  ├──► 策划主编 (Planning Editor) ──► 生成 Chapter Brief
  │
  ├──► 写作特工 (Novelist) ──► 输出纯正文
  │
  ├──► 反AI编辑 (Anti-AI Editor) ──┐
  └──► 连载核实官 (Consistency) ──┘──► 并行审核
```

---

## Agent 定义

### 1. 总编辑 (Chief Editor)
- **Agent ID**: `novel-chief-editor`
- **职责**: 团队协调、质量把控、资源管理
- **文件**: `novel_agents/agents/chief-editor.md`

### 2. 策划主编 (Planning Editor)
- **Agent ID**: `novel-planning-editor`
- **职责**: 读取规划文件、生成 Chapter Brief、约束检查
- **输出**: `CHAPTER_BRIEF_START...CHAPTER_BRIEF_END`
- **文件**: `novel_agents/agents/planning-editor.md`

### 3. 写作特工 (Novelist)
- **Agent ID**: `novel-novelist`
- **职责**: 严格遵循 Brief、创作纯正文、禁止元信息
- **输出**: `NOVEL_TEXT_START...NOVEL_TEXT_END`
- **文件**: `novel_agents/agents/novelist.md`

### 4. 反AI编辑 (Anti-AI Editor)
- **Agent ID**: `novel-anti-ai-editor`
- **职责**: 检测AI写作模式、两遍式润色
- **输入**: 写作特工正文
- **输出**: 审核报告 + `HUMANIZED_TEXT_START...HUMANIZED_TEXT_END`
- **文件**: `novel_agents/agents/anti-ai-editor.md`

### 5. 连载核实官 (Consistency Reviewer)
- **Agent ID**: `novel-consistency-reviewer`
- **职责**: 角色一致性、时间线、设定一致性、伏笔一致性
- **输入**: 正文 + 项目路径
- **输出**: 结构化审核报告
- **文件**: `novel_agents/agents/consistency-reviewer.md`

---

## 工作流程

### 标准章节流程

```
步骤 0: 准备上下文快照
    │
    ▼
步骤 1: 召唤策划主编 → 生成 Chapter Brief
    │
    ▼
步骤 2: 召唤写作特工 → 生成纯正文
    │
    ├──► 反AI编辑 ──► 去AI化 ──┐
    └──► 连载核实官 ──► 一致性 ──┘
                    │
                    ▼
              步骤 3: 总编辑汇总判定
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
    ✅ 通过                   ❌ 返工
        │                       │
        ▼                       ▼
    步骤 4: 保存章节      返回步骤 2 修复
        │
        ▼
    步骤 5: 检查人工介入
```

### 完整命令

```bash
# 启动编辑团队（交互式）
/启动编辑团队 --项目路径 ./我的小说 --章节 1

# 快速开始（使用默认设置）
/快速开书 书名="星际探索者" 题材=科幻

# 继续写作
/继续写 "探险队遇到第一个挑战"

# 查看团队状态
/团队状态
```

---

## 快速开始

### 1. 安装系统（已完成）

```bash
# 克隆 novel-creator-skill（已完成）
git clone https://github.com/leenbj/novel-creator-skill.git

# 系统文件位于
./novel_agents/
```

### 2. 一键开书

```bash
cd /home/tixi562/.copaw/workspaces/default
python3 novel_agents/scripts/editorial_workflow.py run \
  --project-root ./我的小说 \
  --chapter 1 \
  --direction "主角首次进入新星球"
```

### 3. 启动多Agent协作

在对话中输入：

```
/启动编辑团队 --项目路径 ./我的小说 --章节 1
```

---

## 命令参考

### 团队管理命令

| 命令 | 功能 |
|------|------|
| `/启动编辑团队` | 初始化并启动团队工作流 |
| `/团队状态` | 查看最近审核历史和通过率 |
| `/需要人工介入` | 检测是否需要人工审查 |
| `/团队快照` | 生成当前上下文快照 |

### 创作命令

| 命令 | 功能 |
|------|------|
| `/继续写` | 自动执行完整章节流程 |
| `/快速开书` | 一键创建新书项目 |
| `/写作` | 单章草稿创作 |
| `/改纲续写` | 修改大纲后级联更新 |

### 审核命令

| 命令 | 功能 |
|------|------|
| `/剧情检索` | RAG检索相关片段 |
| `/检查一致性` | 检查剧情/设定冲突 |
| `/风格校准` | 检测文风偏移 |
| `/校稿` | 去AI味润色 |

---

## 质量门禁

### 五步闭环（每章必须执行）

1. **更新记忆** → 同步状态到 `novel_state.md`
2. **检查一致性** → 检查角色/时间线/设定冲突
3. **风格校准** → 检测文风偏移
4. **校稿** → 两遍式去AI味润色
5. **门禁检查** → 脚本化校验

### 问题分级

| 级别 | 说明 | 处理方式 |
|------|------|---------|
| P0 | 致命错误（设定矛盾、元信息） | 必须修复后才能继续 |
| P1 | 严重问题（AI高频词、时间线） | 建议修复 |
| P2 | 轻微问题（措辞不一致） | 可选修复 |

### 门禁判定

```json
{
  "passed": true/false,
  "chapter": 1,
  "anti_ai_verdict": "pass/conditional/rewrite",
  "consistency_verdict": "pass/conditional/rewrite",
  "p0_count": 0,
  "p1_count": 2,
  "p2_count": 1
}
```

---

## 铁律

以下规则任何情况下不可违反：

| 铁律 | 说明 |
|------|------|
| ⛔ 禁止跳过强制章节闭环 | 每章必须完成五步门禁 |
| ⛔ 禁止绕过开书前确认 | 必须完成五要素确认 |
| ⛔ 禁止混淆正文与元信息 | 正文不得出现任何标记 |
| ⛔ 禁止门禁失败后继续写作 | 唯一合法操作是修复 |
| ⛔ 禁止任意修改主线规划 | 改纲须显式执行 |
| ⛔ 禁止剧情加速 | 每章至多1项A/B/C配额 |

---

## 正文隔离协议

这是防止 Agent 思路污染正文的关键机制：

| Agent | 允许输出 | 严禁输出 |
|-------|---------|---------|
| 写作特工 | `NOVEL_TEXT_START...NOVEL_TEXT_END` | 任何分析、说明 |
| 反AI编辑 | 报告 + `HUMANIZED_TEXT` | 在正文中插入注释 |
| 连载核实官 | 结构化报告 | 修改正文 |
| 总编辑 | 最终章节包 | 将意见混入正文 |

**P0 检测触发器**：正文中出现以下任意内容，立即判定为失败：
- `[` `]` 括号包裹的说明文字
- `（注：）`、`【写作说明】`、`TODO`
- 写作 Agent 的推理过程

---

## 文件结构

```
novel_agents/
├── agents/                    # Agent 定义
│   ├── chief-editor.md       # 总编辑
│   ├── planning-editor.md     # 策划主编
│   ├── novelist.md           # 写作特工
│   ├── anti-ai-editor.md     # 反AI编辑
│   └── consistency-reviewer.md # 连载核实官
├── scripts/                   # 管理脚本
│   ├── team_manager.py       # 团队管理器
│   └── editorial_workflow.py # 工作流协调器
├── prompts/                   # Prompt 模板
├── protocols/                 # 协议文档
└── NOVEL_TEAM_SKILL.md      # 本文件
```

---

## 使用示例

### 示例1：启动编辑团队

```
用户: /启动编辑团队 --项目路径 ./我的小说 --章节 1

总编辑:
📋 正在初始化编辑团队...

步骤 0：生成上下文快照
[执行 snapshot 命令]

步骤 1：召唤策划主编
[等待 Chapter Brief 生成]

步骤 2：召唤写作特工
[等待正文生成]

步骤 3：并行召唤审核者
[反AI编辑 + 连载核实官]

步骤 4：汇总判定
[P0: 0, P1: 2, P2: 1]

✅ 本章通过门禁检查！
```

### 示例2：查看团队状态

```
用户: /团队状态

{
  "total_chapters_reviewed": 15,
  "passes": 12,
  "conditionals": 2,
  "rewrites": 1,
  "pass_rate": "80.0%"
}
```

---

## License

基于 novel-creator-skill，遵循 MIT License。
