#!/bin/bash
# 多Agent协作小说创作系统 - 快速启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NOVEL_AGENTS_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
WORKSPACE_DIR="$(cd "$NOVEL_AGENTS_DIR/.." && pwd)"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo_step() {
    echo -e "${BLUE}[步骤]${NC} $1"
}

echo_success() {
    echo -e "${GREEN}[成功]${NC} $1"
}

echo_error() {
    echo -e "${RED}[错误]${NC} $1"
}

echo_info() {
    echo -e "${YELLOW}[信息]${NC} $1"
}

# 检查依赖
check_dependencies() {
    echo_step "检查依赖..."
    
    if ! command -v python3 &> /dev/null; then
        echo_error "Python3 未安装"
        exit 1
    fi
    
    python3 --version
    
    # 检查必要的脚本
    if [ ! -f "$SCRIPT_DIR/team_manager.py" ]; then
        echo_error "team_manager.py 不存在"
        exit 1
    fi
    
    if [ ! -f "$SCRIPT_DIR/editorial_workflow.py" ]; then
        echo_error "editorial_workflow.py 不存在"
        exit 1
    fi
    
    echo_success "依赖检查完成"
}

# 检查项目
check_project() {
    PROJECT_ROOT="$1"
    
    if [ -z "$PROJECT_ROOT" ]; then
        echo_error "未指定项目路径"
        echo "用法: $0 start <项目路径> [章节号]"
        exit 1
    fi
    
    if [ ! -d "$PROJECT_ROOT" ]; then
        echo_error "项目目录不存在: $PROJECT_ROOT"
        exit 1
    fi
    
    echo_success "项目检查完成: $PROJECT_ROOT"
}

# 启动团队工作流
start_team_workflow() {
    PROJECT_ROOT="$1"
    CHAPTER="$2"
    
    if [ -z "$CHAPTER" ]; then
        CHAPTER=$(python3 -c "
import json
import os
import re
from pathlib import Path

manuscript_dir = Path('$PROJECT_ROOT/03_manuscript')
if manuscript_dir.exists():
    chapters = sorted(manuscript_dir.glob('第*章*.md'))
    if chapters:
        last_chapter = chapters[-1].name
        match = re.search(r'第(\d+)章', last_chapter)
        if match:
            print(int(match.group(1)) + 1)
            exit(0)
print(1)
")
    fi
    
    echo_step "启动编辑团队工作流..."
    echo "  项目: $PROJECT_ROOT"
    echo "  章节: $CHAPTER"
    echo ""
    
    python3 "$SCRIPT_DIR/editorial_workflow.py" run \
        --project-root "$PROJECT_ROOT" \
        --chapter "$CHAPTER"
}

# 创建新书
create_new_book() {
    TITLE="$1"
    GENRE="$2"
    IDEA="$3"
    PROJECT_NAME="${4:-我的小说}"
    
    if [ -z "$TITLE" ] || [ -z "$GENRE" ] || [ -z "$IDEA" ]; then
        echo_error "缺少必要参数"
        echo "用法: $0 create <书名> <题材> <剧情种子> [项目名]"
        exit 1
    fi
    
    PROJECT_ROOT="$WORKSPACE_DIR/$PROJECT_NAME"
    
    echo_step "创建新书项目..."
    echo "  书名: $TITLE"
    echo "  题材: $GENRE"
    echo "  项目路径: $PROJECT_ROOT"
    echo ""
    
    python3 "$NOVEL_AGENTS_DIR/../scripts/novel_flow_executor.py" one-click \
        --project-root "$PROJECT_ROOT" \
        --title "$TITLE" \
        --genre "$GENRE" \
        --idea "$IDEA" \
        --target-words 500000 \
        --emit-json true
    
    echo_success "新书项目创建完成: $PROJECT_ROOT"
    echo ""
    echo_info "下一步：运行 '$0 start $PROJECT_ROOT' 开始写作"
}

# 查看团队状态
show_team_status() {
    PROJECT_ROOT="$1"
    
    if [ -z "$PROJECT_ROOT" ]; then
        PROJECT_ROOT="$WORKSPACE_DIR/我的小说"
    fi
    
    echo_step "获取团队状态..."
    echo ""
    
    python3 "$SCRIPT_DIR/team_manager.py" status --project-root "$PROJECT_ROOT"
    
    echo ""
    echo_step "检查人工介入需求..."
    echo ""
    
    python3 "$SCRIPT_DIR/team_manager.py" need-human --project-root "$PROJECT_ROOT"
}

# 显示帮助
show_help() {
    cat << EOF
多Agent协作小说创作系统 - 快速启动脚本

用法:
    $0 <命令> [参数]

命令:
    start <项目路径> [章节号]
        启动编辑团队工作流
        
    create <书名> <题材> <剧情种子> [项目名]
        创建新书项目
        
    status [项目路径]
        查看团队状态
        
    help
        显示本帮助信息

示例:
    # 创建新书
    $0 create "星际探索者" "科幻" "人类发现新星球..." "我的小说"
    
    # 启动编辑团队
    $0 start ./我的小说
    
    # 从第5章开始
    $0 start ./我的小说 5
    
    # 查看状态
    $0 status ./我的小说

更多信息:
    - 核心 SKILL: novel_agents/NOVEL_TEAM_SKILL.md
    - Agent 定义: novel_agents/agents/
    - 管理脚本: novel_agents/scripts/

EOF
}

# 主逻辑
COMMAND="${1:-help}"
shift 2>/dev/null || true

case "$COMMAND" in
    start)
        check_dependencies
        PROJECT_ROOT="$1"
        CHAPTER="$2"
        check_project "$PROJECT_ROOT"
        start_team_workflow "$PROJECT_ROOT" "$CHAPTER"
        ;;
    create)
        check_dependencies
        create_new_book "$1" "$2" "$3" "$4"
        ;;
    status)
        show_team_status "$1"
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo_error "未知命令: $COMMAND"
        echo ""
        show_help
        exit 1
        ;;
esac
