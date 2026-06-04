#!/bin/bash
# Novel Creator - 小说项目初始化脚本
# 使用方法: ./scripts/init_novel.sh <书名>

set -e

BOOK_NAME="${1:-novel_project}"
TEMPLATE_DIR="skills/novel-creator-skill/templates"

echo "📚 正在初始化小说项目: $BOOK_NAME"
echo ""

# 创建项目目录结构
mkdir -p "$BOOK_NAME"
mkdir -p "$BOOK_NAME/00_memory/retrieval"
mkdir -p "$BOOK_NAME/02_knowledge_base"
mkdir -p "$BOOK_NAME/03_manuscript"
mkdir -p "$BOOK_NAME/04_editing/gate_artifacts"
mkdir -p "$BOOK_NAME/.flow/snapshots"

# 复制模板文件
echo "📋 创建模板文件..."
cp "$TEMPLATE_DIR/idea_seed.template.md" "$BOOK_NAME/00_memory/idea_seed.md"
cp "$TEMPLATE_DIR/novel_plan.template.md" "$BOOK_NAME/00_memory/novel_plan.md"
cp "$TEMPLATE_DIR/novel_state.template.md" "$BOOK_NAME/00_memory/novel_state.md"
cp "$TEMPLATE_DIR/character_tracker.template.md" "$BOOK_NAME/02_knowledge_base/character_tracker.md"
cp "$TEMPLATE_DIR/timeline.template.md" "$BOOK_NAME/02_knowledge_base/timeline.md"
cp "$TEMPLATE_DIR/foreshadowing_tracker.template.md" "$BOOK_NAME/02_knowledge_base/foreshadowing_tracker.md"
cp "$TEMPLATE_DIR/world_state.template.md" "$BOOK_NAME/02_knowledge_base/10_worldbuilding.md"
cp "$TEMPLATE_DIR/world_state.template.md" "$BOOK_NAME/00_memory/story_graph.json"

# 创建初始知识图谱
cat > "$BOOK_NAME/00_memory/story_graph.json" << 'EOF'
{
  "nodes": [],
  "edges": [],
  "timeline": [],
  "version": "1.0"
}
EOF

# 创建初始检索索引
cat > "$BOOK_NAME/00_memory/retrieval/story_index.json" << 'EOF'
{
  "chapters": [],
  "entities": {},
  "last_updated": null
}
EOF

# 创建事件冷却状态
cat > "$BOOK_NAME/00_memory/event_matrix_state.json" << 'EOF'
{
  "conflict_thrill": {"last_chapter": 0, "cooldown": 2},
  "bond_deepening": {"last_chapter": 0, "cooldown": 1},
  "faction_building": {"last_chapter": 0, "cooldown": 2},
  "world_painting": {"last_chapter": 0, "cooldown": 3},
  "tension_escalation": {"last_chapter": 0, "cooldown": 2}
}
EOF

# 创建大纲锚点
cat > "$BOOK_NAME/00_memory/outline_anchors.json" << 'EOF'
{
  "total_chapters": 100,
  "current_chapter": 0,
  "current_arc": "",
  "quota": {"min_progress": 0, "max_progress": 0.01}
}
EOF

# 创建初始化状态
cat > "$BOOK_NAME/.flow/continue_write_cache.json" << 'EOF'
{
  "last_session": null,
  "pending_tasks": [],
  "chapter_history": []
}
EOF

echo "✅ 项目初始化完成！"
echo ""
echo "📁 项目结构："
find "$BOOK_NAME" -type f | head -20
echo ""
echo "📝 下一步："
echo "1. 编辑 00_memory/idea_seed.md 填写你的想法"
echo "2. 使用 /一键开书 启动创作流程"
