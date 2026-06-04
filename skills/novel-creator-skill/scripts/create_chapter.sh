#!/bin/bash
# 创建新章节模板
# 使用方法: ./scripts/create_chapter.sh <章节号> <章节标题>

CHAPTER_NUM="${1:-1}"
CHAPTER_TITLE="${2:-新章节}"

# 补零到3位
CHAPTER_NUM_PADDED=$(printf "%03d" "$CHAPTER_NUM")

cat << EOF
# 第${CHAPTER_NUM}章 ${CHAPTER_TITLE}

（本章字数：约3500字）

---

## 本章摘要

> 本章核心事件：

## Beat Sheet

| Beat | 内容 | 事件类型 |
|------|------|----------|
| 开场 | | |
| 发展 | | |
| 高潮 | | |
| 结尾 | | |

---

## 正文

（正文从这里开始...）


EOF
