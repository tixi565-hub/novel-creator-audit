#!/usr/bin/env python3
"""
小说创作团队管理器
Novel Editorial Team Manager

功能：
1. 生成上下文快照
2. 记录审核结果
3. 查看团队状态
4. 检测人工介入需求
5. 启动编辑团队工作流

用法：
    python3 team_manager.py snapshot --project-root <路径>
    python3 team_manager.py record --project-root <路径> --chapter N --verdict pass --p0 0 --p1 2 --p2 3
    python3 team_manager.py status --project-root <路径>
    python3 team_manager.py need-human --project-root <路径>
"""

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# 添加 scripts 目录到路径
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    from common import ensure_dir, read_text, write_text, load_json, save_json
except ImportError:
    # 如果 common.py 不在路径中，定义基本函数
    def ensure_dir(path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)
    
    def read_text(path: Path) -> str:
        return path.read_text(encoding='utf-8')
    
    def write_text(path: Path, content: str) -> None:
        path.write_text(content, encoding='utf-8')
    
    def load_json(path: Path) -> Dict:
        return json.loads(path.read_text(encoding='utf-8'))
    
    def save_json(path: Path, data: Dict) -> None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


class EditorialTeamManager:
    """编辑团队管理器"""
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.memory_dir = self.project_root / "00_memory"
        self.editing_dir = self.project_root / "04_editing"
        self.team_dir = self.project_root / ".team"
        
        ensure_dir(self.memory_dir)
        ensure_dir(self.editing_dir)
        ensure_dir(self.team_dir)
    
    def snapshot(self) -> Dict[str, Any]:
        """生成上下文快照"""
        snapshot_file = self.team_dir / f"snapshot_{dt.datetime.now():%Y%m%d_%H%M%S}.json"
        
        # 读取核心文件
        novel_plan = None
        novel_state = None
        character_tracker = None
        outline_anchors = None
        current_chapter = 1
        
        try:
            novel_plan_path = self.memory_dir / "novel_plan.md"
            if novel_plan_path.exists():
                novel_plan = read_text(novel_plan_path)[:500]  # 只取前500字符
            
            novel_state_path = self.memory_dir / "novel_state.md"
            if novel_state_path.exists():
                novel_state = read_text(novel_state_path)[:500]
            
            character_tracker_path = self.memory_dir / "character_tracker.md"
            if character_tracker_path.exists():
                character_tracker = read_text(character_tracker_path)[:500]
            
            outline_anchors_path = self.memory_dir / "outline_anchors.json"
            if outline_anchors_path.exists():
                outline_anchors = load_json(outline_anchors_path)
                current_chapter = outline_anchors.get("current_chapter", 1)
        except Exception as e:
            print(f"警告：读取文件时出错: {e}")
        
        # 查找最新的章节
        manuscript_dir = self.project_root / "03_manuscript"
        if manuscript_dir.exists():
            chapters = sorted(manuscript_dir.glob("第*章*.md"))
            if chapters:
                last_chapter = chapters[-1].name
                import re
                match = re.search(r'第(\d+)章', last_chapter)
                if match:
                    current_chapter = int(match.group(1)) + 1
        
        snapshot_data = {
            "snapshot_file": str(snapshot_file),
            "project_root": str(self.project_root),
            "current_chapter_no": current_chapter,
            "snapshot_time": dt.datetime.now().isoformat(),
            "files": {
                "novel_plan": novel_plan[:200] + "..." if novel_plan and len(novel_plan) > 200 else novel_plan,
                "novel_state": novel_state[:200] + "..." if novel_state and len(novel_state) > 200 else novel_state,
                "character_tracker": character_tracker[:200] + "..." if character_tracker and len(character_tracker) > 200 else character_tracker,
            }
        }
        
        # 保存快照
        snapshot_file.write_text(json.dumps(snapshot_data, ensure_ascii=False, indent=2), encoding='utf-8')
        
        # 也保存最新快照为 latest.json
        latest_file = self.team_dir / "latest_snapshot.json"
        latest_file.write_text(json.dumps(snapshot_data, ensure_ascii=False, indent=2), encoding='utf-8')
        
        return snapshot_data
    
    def record_review(self, chapter: int, stage: str, verdict: str, p0: int, p1: int, p2: int, notes: str = "") -> Dict[str, Any]:
        """记录审核结果"""
        review_file = self.team_dir / "review_history.json"
        
        history = []
        if review_file.exists():
            try:
                history = json.loads(review_file.read_text(encoding='utf-8'))
            except:
                history = []
        
        record = {
            "chapter": chapter,
            "stage": stage,
            "verdict": verdict,
            "p0": p0,
            "p1": p1,
            "p2": p2,
            "timestamp": dt.datetime.now().isoformat(),
            "notes": notes
        }
        
        history.append(record)
        
        # 只保留最近50条记录
        if len(history) > 50:
            history = history[-50:]
        
        review_file.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding='utf-8')
        
        return record
    
    def get_status(self, limit: int = 10) -> Dict[str, Any]:
        """获取团队状态"""
        review_file = self.team_dir / "review_history.json"
        
        history = []
        if review_file.exists():
            try:
                history = json.loads(review_file.read_text(encoding='utf-8'))
            except:
                history = []
        
        # 统计
        total = len(history)
        passes = sum(1 for r in history if r.get("verdict") == "pass")
        conditionals = sum(1 for r in history if r.get("verdict") == "conditional")
        rewrites = sum(1 for r in history if r.get("verdict") == "rewrite")
        
        # 最近 N 条
        recent = history[-limit:] if len(history) > limit else history
        
        return {
            "total_chapters_reviewed": total,
            "passes": passes,
            "conditionals": conditionals,
            "rewrites": rewrites,
            "pass_rate": f"{passes/total*100:.1f}%" if total > 0 else "N/A",
            "recent_reviews": recent
        }
    
    def need_human(self) -> Dict[str, Any]:
        """检测是否需要人工介入"""
        review_file = self.team_dir / "review_history.json"
        
        history = []
        if review_file.exists():
            try:
                history = json.loads(review_file.read_text(encoding='utf-8'))
            except:
                history = []
        
        # 检查最近3章是否都是 conditional
        recent_3 = history[-3:] if len(history) >= 3 else history
        all_conditionals = all(r.get("verdict") == "conditional" for r in recent_3)
        
        # 检查是否有连续P0问题
        recent_p0 = sum(r.get("p0", 0) for r in recent_3)
        
        need_human = all_conditionals and len(recent_3) >= 3
        
        return {
            "need_human": need_human,
            "reason": "连续3章都是conditional，需要人工介入审查" if need_human else "无需人工介入",
            "recent_3_conditionals": all_conditionals,
            "recent_3_p0_count": recent_p0,
            "recent_reviews": recent_3
        }
    
    def create_gate_artifacts(self, chapter_no: int, chapter_title: str) -> Path:
        """创建门禁产物目录"""
        chapter_dir = self.editing_dir / f"gate_artifacts/第{chapter_no}章-{chapter_title}"
        ensure_dir(chapter_dir)
        return chapter_dir


def main():
    parser = argparse.ArgumentParser(description="小说创作团队管理器")
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # snapshot 命令
    subparsers.add_parser("snapshot", help="生成上下文快照").add_argument(
        "--project-root", required=True, help="项目根目录"
    )
    
    # record 命令
    record_parser = subparsers.add_parser("record", help="记录审核结果")
    record_parser.add_argument("--project-root", required=True, help="项目根目录")
    record_parser.add_argument("--chapter", type=int, required=True, help="章节号")
    record_parser.add_argument("--stage", required=True, help="审核阶段")
    record_parser.add_argument("--verdict", required=True, help="判定结果")
    record_parser.add_argument("--p0", type=int, required=True, help="P0问题数量")
    record_parser.add_argument("--p1", type=int, required=True, help="P1问题数量")
    record_parser.add_argument("--p2", type=int, required=True, help="P2问题数量")
    record_parser.add_argument("--notes", default="", help="备注")
    
    # status 命令
    subparsers.add_parser("status", help="查看团队状态").add_argument(
        "--project-root", required=True, help="项目根目录"
    )
    
    # need-human 命令
    subparsers.add_parser("need-human", help="检测人工介入需求").add_argument(
        "--project-root", required=True, help="项目根目录"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    project_root = Path(args.project_root)
    manager = EditorialTeamManager(project_root)
    
    if args.command == "snapshot":
        result = manager.snapshot()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.command == "record":
        result = manager.record_review(
            args.chapter, args.stage, args.verdict,
            args.p0, args.p1, args.p2, args.notes
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.command == "status":
        result = manager.get_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.command == "need-human":
        result = manager.need_human()
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
