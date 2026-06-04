#!/usr/bin/env python3
"""
小说编辑团队工作流协调器
Novel Editorial Workflow Orchestrator

基于 novel-creator-skill 的编辑团队协议，
协调多个 Agent 完成章节创作-审核全流程。

用法：
    python3 editorial_workflow.py run --project-root <路径> --chapter <N>
    python3 editorial_workflow.py continue --project-root <路径>
"""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# 添加 scripts 目录到路径
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    from common import ensure_dir, read_text, write_text, load_json, save_json, slugify
except ImportError:
    # 基本函数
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
    def slugify(text: str) -> str:
        return re.sub(r'[^\w\s-]', '', text).strip().lower().replace(' ', '-')


class EditorialWorkflowOrchestrator:
    """编辑团队工作流协调器"""
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.memory_dir = self.project_root / "00_memory"
        self.manuscript_dir = self.project_root / "03_manuscript"
        self.editing_dir = self.project_root / "04_editing"
        
        ensure_dir(self.memory_dir)
        ensure_dir(self.manuscript_dir)
        ensure_dir(self.editing_dir)
        
        # Agent 定义文件路径
        self.agents_dir = SKILL_ROOT / "novel_agents" / "agents"
    
    def get_current_chapter(self) -> int:
        """获取当前章节号"""
        chapters = sorted(self.manuscript_dir.glob("第*章*.md"))
        if not chapters:
            return 1
        
        for chapter in reversed(chapters):
            match = re.search(r'第(\d+)章', chapter.name)
            if match:
                return int(match.group(1)) + 1
        return 1
    
    def read_novel_state(self) -> Dict[str, Any]:
        """读取小说状态"""
        state_file = self.memory_dir / "novel_state.md"
        if state_file.exists():
            content = read_text(state_file)
            return {"content": content, "exists": True}
        return {"content": "", "exists": False}
    
    def read_novel_plan(self) -> Dict[str, Any]:
        """读取小说计划"""
        plan_file = self.memory_dir / "novel_plan.md"
        if plan_file.exists():
            content = read_text(plan_file)
            return {"content": content, "exists": True}
        return {"content": "", "exists": False}
    
    def read_character_tracker(self) -> Dict[str, Any]:
        """读取角色追踪"""
        tracker_file = self.memory_dir / "character_tracker.md"
        if tracker_file.exists():
            content = read_text(tracker_file)
            return {"content": content, "exists": True}
        return {"content": "", "exists": False}
    
    def read_outline_anchors(self) -> Dict[str, Any]:
        """读取大纲锚点"""
        anchors_file = self.memory_dir / "outline_anchors.json"
        if anchors_file.exists():
            return {"data": load_json(anchors_file), "exists": True}
        return {"data": None, "exists": False}
    
    def generate_chapter_brief(self, chapter_no: int, user_direction: str = "") -> str:
        """生成 Chapter Brief"""
        novel_state = self.read_novel_state()
        novel_plan = self.read_novel_plan()
        character_tracker = self.read_character_tracker()
        outline_anchors = self.read_outline_anchors()
        
        # 读取书名
        book_title = "未命名小说"
        plan_content = novel_plan.get("content", "")
        title_match = re.search(r'#\s*(.+)', plan_content)
        if title_match:
            book_title = title_match.group(1).strip()
        
        # 构建 Brief
        brief = f"""# Chapter Brief - 第{chapter_no}章

## 基本信息
- 章节编号：{chapter_no}
- 书名：{book_title}
- 生成时间：{dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 用户指定方向
{user_direction if user_direction else "（无特殊方向，按大纲自动推进）"}

## 当前剧情状态
{novel_state.get('content', '（暂无状态信息）')[:1500]}

## 主线计划摘要
{novel_plan.get('content', '（暂无计划）')[:1500]}

## 角色动态摘要
{character_tracker.get('content', '（暂无角色信息）')[:1000]}

## 大纲锚点
{json.dumps(outline_anchors.get('data', {}), ensure_ascii=False, indent=2) if outline_anchors.get('exists') else '（暂无锚点信息）'}

## 本章任务
根据以上信息，生成第{chapter_no}章的完整 Chapter Brief，包括：
1. 本章核心任务（1-2句话）
2. 节奏档位（慢档/中档/快档）及依据
3. 角色动态（谁出场、状态如何）
4. 剧情走向（2-3句话）
5. 必须埋设/回收的伏笔
6. 章末悬念要求
7. 禁止事项（红线）

请用以下格式输出：
CHAPTER_BRIEF_START
[完整的 Chapter Brief]
CHAPTER_BRIEF_END
"""
        return brief
    
    def extract_novel_text(self, text: str) -> str:
        """从输出中提取小说正文"""
        # 尝试匹配 NOVEL_TEXT_START...NOVEL_TEXT_END
        match = re.search(r'NOVE

L_TEXT_START\s*\n(.*?)\n\s*NOVEL_TEXT_END', text, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # 如果没有标记，尝试直接返回（假设整个文本都是正文）
        return text.strip()
    
    def check_novel_text_quality(self, text: str) -> Tuple[bool, List[str]]:
        """检查小说正文质量"""
        errors = []
        
        # 检查是否有 P0 违规内容
        p0_patterns = [
            (r'\[.*?\]', '发现括号内容，可能是元信息'),
            (r'（注：.*?）', '发现（注：）标记'),
            (r'【.*?】', '发现【】标记'),
            (r'TODO', '发现 TODO 标记'),
            (r'写作说明', '发现写作说明'),
        ]
        
        for pattern, msg in p0_patterns:
            if re.search(pattern, text):
                errors.append(f"P0: {msg}")
        
        # 检查弱化副词
        weak_adverbs = ['微微', '淡淡', '缓缓', '轻轻', '悄然', '默默', '隐隐']
        for adverb in weak_adverbs:
            if adverb in text:
                count = text.count(adverb)
                if count > 3:
                    errors.append(f"P1: 弱化副词「{adverb}」出现{count}次，建议精简")
        
        return len([e for e in errors if e.startswith('P0')]) == 0, errors
    
    def anti_ai_review(self, text: str) -> Tuple[str, List[str], str]:
        """执行反AI审核"""
        issues = []
        
        # AI高频词检查
        ai_phrases = [
            ('不禁', '改为角色的直接行动'),
            ('仿佛', '用具体描写替代'),
            ('宛如', '用具体描写替代'),
            ('映入眼帘', '直接描写看到的内容'),
            ('心中暗道', '删除或改为行动'),
            ('暗自思忖', '删除或改为行动'),
            ('沉声道', '统一用「说」'),
            ('淡淡地说', '统一用「说」'),
            ('脸色一变', '写具体的生理反应'),
            ('身形一顿', '写具体的动作'),
            ('嘴角微扬', '「他笑了」或删掉'),
            ('勾起一抹弧度', '「他笑了」或删掉'),
        ]
        
        for phrase, suggestion in ai_phrases:
            if phrase in text:
                count = text.count(phrase)
                issues.append(f"P1: 「{phrase}」出现{count}次 - {suggestion}")
        
        # 弱化副词检查
        weak_adverbs = ['微微', '淡淡', '缓缓', '轻轻', '悄然', '默默', '隐隐']
        for adverb in weak_adverbs:
            if adverb in text:
                count = text.count(adverb)
                issues.append(f"P1: 弱化副词「{adverb}」出现{count}次")
        
        # 两遍式润色（这里只是简化版本）
        humanized_text = text
        
        # 第一遍：清除明显的AI模式
        replacements = [
            ('不禁', ''),
            ('映入眼帘', ''),
            ('此时此刻', ''),
            ('只见', ''),
        ]
        for old, new in replacements:
            humanized_text = humanized_text.replace(old, new)
        
        # 判断结果
        p0_count = 0
        p1_count = len([i for i in issues if i.startswith('P1')])
        p2_count = len([i for i in issues if i.startswith('P2')])
        
        if p0_count > 0:
            verdict = "rewrite"
        elif p1_count > 5:
            verdict = "conditional"
        else:
            verdict = "pass"
        
        return humanized_text, issues, verdict
    
    def consistency_review(self, text: str) -> Tuple[List[str], str]:
        """执行一致性审核"""
        issues = []
        
        # 检查正文中是否有规划外的重要设定
        # 这是一个简化版本，完整版本需要读取更多文件
        
        # 检查角色位置（这里只做基本检查）
        if '出现在' in text or '来到' in text or '前往' in text:
            # 需要与 character_tracker 比对，这里简化处理
            pass
        
        # 检查时间线（基本检查）
        time_markers = ['昨天', '今天', '明天', '昨晚', '今早', '次日']
        if any(marker in text for marker in time_markers):
            # 需要与 timeline 比对
            pass
        
        # 判断结果
        if len(issues) > 0:
            verdict = "conditional"
        else:
            verdict = "pass"
        
        return issues, verdict
    
    def save_chapter(self, chapter_no: int, title: str, content: str) -> Path:
        """保存章节到文件"""
        filename = f"第{chapter_no}章-{slugify(title)}.md"
        chapter_file = self.manuscript_dir / filename
        write_text(chapter_file, content)
        return chapter_file
    
    def create_gate_report(self, chapter_no: int, title: str, 
                          anti_ai_result: Tuple[str, List[str], str],
                          consistency_result: Tuple[List[str], str]) -> Path:
        """创建门禁报告"""
        gate_dir = self.editing_dir / f"gate_artifacts/第{chapter_no}章-{slugify(title)}"
        ensure_dir(gate_dir)
        
        humanized_text, ai_issues, ai_verdict = anti_ai_result
        consistency_issues, consistency_verdict = consistency_result
        
        p0_ai = sum(1 for i in ai_issues if i.startswith('P0'))
        p1_ai = sum(1 for i in ai_issues if i.startswith('P1'))
        p2_ai = sum(1 for i in ai_issues if i.startswith('P2'))
        
        report = f"""# 门禁检查报告 - 第{chapter_no}章

生成时间：{dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 反AI编辑审核

### 问题清单
{chr(10).join(f"- {issue}" for issue in ai_issues) if ai_issues else "- 无问题"}

### 判定
- P0: {p0_ai}
- P1: {p1_ai}
- P2: {p2_ai}
- 判定结果: {ai_verdict}

## 连

载核实官审核

### 问题清单
{chr(10).join(f"- {issue}" for issue in consistency_issues) if consistency_issues else "- 无问题"}

### 判定
- 判定结果: {consistency_verdict}

## 综合判定

### 最终判定
{"✅ 通过" if ai_verdict == "pass" and consistency_verdict == "pass" else "⚠️ 需要修复"}

### 门禁结果
```
{{
  "passed": {str(ai_verdict == "pass" and consistency_verdict == "pass").lower()},
  "chapter": {chapter_no},
  "chapter_title": "{title}",
  "anti_ai_verdict": "{ai_verdict}",
  "consistency_verdict": "{consistency_verdict}",
  "p0_count": {p0_ai},
  "p1_count": {p1_ai},
  "p2_count": {p2_ai},
  "timestamp": "{dt.datetime.now().isoformat()}"
}}
```
"""
        
        report_file = gate_dir / "gate_result.md"
        write_text(report_file, report)
        
        # 也保存 JSON 格式
        gate_json = {
            "passed": ai_verdict == "pass" and consistency_verdict == "pass",
            "chapter": chapter_no,
            "chapter_title": title,
            "anti_ai_verdict": ai_verdict,
            "consistency_verdict": consistency_verdict,
            "p0_count": p0_ai,
            "p1_count": p1_ai,
            "p2_count": p2_ai,
            "timestamp": dt.datetime.now().isoformat()
        }
        gate_json_file = gate_dir / "gate_result.json"
        save_json(gate_json_file, gate_json)
        
        return gate_dir
    
    def run_workflow(self, chapter_no: Optional[int] = None, 
                     user_direction: str = "", interactive: bool = True) -> Dict[str, Any]:
        """
        运行完整的编辑团队工作流
        
        步骤：
        1. 生成上下文快照
        2. 生成 Chapter Brief
        3. 创作正文
        4. 反AI编辑审核
        5. 连

载核实官审核
        6. 综合判定
        7. 保存章节和门禁报告
        """
        if chapter_no is None:
            chapter_no = self.get_current_chapter()
        
        print(f"\n{'='*60}")
        print(f"📚 小说编辑团队工作流 - 第{chapter_no}章")
        print(f"{'='*60}\n")
        
        results = {
            "chapter_no": chapter_no,
            "chapter_title": "",
            "passed": False,
            "steps": []
        }
        
        # 步骤 1: 生成上下文快照
        print("📋 步骤 1/6：生成上下文快照...")
        novel_state = self.read_novel_state()
        novel_plan = self.read_novel_plan()
        character_tracker = self.read_character_tracker()
        outline_anchors = self.read_outline_anchors()
        print("✅ 快照生成完成\n")
        results["steps"].append({"step": "snapshot", "status": "completed"})
        
        # 步骤 2: 生成 Chapter Brief
        print("📝 步骤 2/6：生成 Chapter Brief...")
        brief = self.generate_chapter_brief(chapter_no, user_direction)
        
        if interactive:
            print("\n" + "="*60)
            print("📄 Chapter Brief 内容：")
            print("="*60)
            print(brief)
            print("="*60 + "\n")
            
            # 让用户确认或修改
            confirm = input("Chapter Brief 生成完成。是否继续？ (y/n): ").strip().lower()
            if confirm != 'y':
                print("工作流已取消。")
                return results
        
        results["steps"].append({"step": "brief", "status": "completed", "brief": brief})
        
        # 步骤 3: 创作正文（这里需要调用实际的 Agent）
        print("✍️ 步骤 3/6：等待创作正文...")
        print("\n" + "="*60)
        print("⚠️ 请在此处输入小说正文（使用 NOVEL_TEXT_START 和 NOVEL_TEXT_END 包围）")
        print("示例：")
        print("NOVEL_TEXT_START")
        print("这里是小说正文...")
        print("NOVEL_TEXT_END")
        print("="*60 + "\n")
        
        novel_text = ""
        if interactive:
            print("请输入正文（输入 END 表示结束）：")
            lines = []
            while True:
                line = input()
                if line.strip().upper() == "END":
                    break
                lines.append(line)
            novel_text = "\n".join(lines)
        else:
            # 非交互模式，需要外部提供正文
            print("非交互模式，需要外部 Agent 提供正文")
            results["steps"].append({"step": "writing", "status": "pending"})
            return results
        
        # 提取正文
        extracted_text = self.extract_novel_text(novel_text)
        
        # 检查正文质量
        is_valid, quality_issues = self.check_novel_text_quality(extracted_text)
        if not is_valid:
            print("\n⚠️ 正文质量问题：")
            for issue in quality_issues:
                print(f"  - {issue}")
            print("\n请修复后重新提交。")
            results["steps"].append({"step": "writing", "status": "failed", "issues": quality_issues})
            return results
        
        results["steps"].append({"step": "writing", "status": "completed", "text_length": len(extracted_text)})
        
        # 步骤 4: 反AI编辑审核
        print("\n🔍 步骤 4/6：执行反AI编辑审核...")
        anti_ai_result = self.anti_ai_review(extracted_text)
        humanized_text, ai_issues, ai_verdict = anti_ai_result
        print(f"  发现 {len(ai_issues)} 个问题")
        print(f"  判定结果: {ai_verdict}")
        results["steps"].append({"step": "anti_ai_review", "status": "completed", "verdict": ai_verdict, "issues": ai_issues})
        
        # 步骤 5: 连

载核实官审核
        print("\n🔍 步骤 5/6：执行连载核实官审核...")
        consistency_result = self.consistency_review(extracted_text)
        consistency_issues, consistency_verdict = consistency_result
        print(f"  发现 {len(consistency_issues)} 个问题")
        print(f"  判定结果: {consistency_verdict}")
        results["steps"].append({"step": "consistency_review", "status": "completed", "verdict": consistency_verdict, "issues": consistency_issues})
        
        # 步骤 6: 综合判定和保存
        print("\n💾 步骤 6/6：保存章节和门禁报告...")
        
        # 确定章节标题
        chapter_title = f"第{chapter_no}章正文"  # 默认标题
        
        # 保存章节
        final_text = humanized_text if ai_verdict != "rewrite" else extracted_text
        chapter_file = self.save_chapter(chapter_no, chapter_title, final_text)
        print(f"  章节已保存: {chapter_file}")
        
        # 创建门禁报告
        gate_dir = self.create_gate_report(chapter_no, chapter_title, anti_ai_result, consistency_result)
        print(f"  门禁报告已生成: {gate_dir}")
        
        # 最终判定
        passed = ai_verdict == "pass" and consistency_verdict == "pass"
        results["passed"] = passed
        results["chapter_title"] = chapter_title
        results["chapter_file"] = str(chapter_file)
        results["gate_dir"] = str(gate_dir)
        
        print("\n" + "="*60)
        if passed:
            print("✅ 章节通过门禁检查！")
        else:
            print("⚠️ 章节需要修复，请根据门禁报告进行修改。")
        print("="*60 + "\n")
        
        return results


def main():
    parser = argparse.ArgumentParser(description="小说编辑团队工作流协调器")
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # run 命令
    run_parser = subparsers.add_parser("run", help="运行工作流")
    run_parser.add_argument("--project-root", required=True, help="项目根目录")
    run_parser.add_argument("--chapter", type=int, help="章节号（可选，自动获取）")
    run_parser.add_argument("--direction", default="", help="用户指定的剧情方向")
    run_parser.add_argument("--no-interactive", action="store_true", help="非交互模式")
    
    # continue 命令
    continue_parser = subparsers.add_parser("continue", help="继续上次的工作流")
    continue_parser.add_argument("--project-root", required=True, help="项目根目录")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    project_root = Path(args.project_root)
    orchestrator = EditorialWorkflowOrchestrator(project_root)
    
    if args.command == "run":
        interactive = not args.no_interactive
        result = orchestrator.run_workflow(
            chapter_no=args.chapter,
            user_direction=args.direction,
            interactive=interactive
        )
        print("\n" + json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.command == "continue":
        print("继续功能开发中...")


if __name__ == "__main__":
    main()
