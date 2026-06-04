#!/usr/bin/env python3
"""
多Agent协作工作流引擎
Multi-Agent Collaboration Workflow Engine

基于 novel-creator-skill 编辑团队协议，
在当前Agent中协调多个子任务来模拟多Agent协作。

功能：
1. 策划主编 - 生成 Chapter Brief
2. 写作特工 - 创作正文
3. 反AI编辑 - 去AI化
4. 连载核实官 - 一致性检查
5. 总编辑 - 汇总判定

用法：
    python3 multi_agent_workflow.py run --project-root <路径> --chapter <N>
"""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# 添加scripts目录到路径
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    from common import ensure_dir, read_text, write_text, load_json, save_json, slugify
except ImportError:
    def ensure_dir(path):
        path.mkdir(parents=True, exist_ok=True)
    def read_text(path):
        return path.read_text(encoding='utf-8')
    def write_text(path, content):
        path.write_text(content, encoding='utf-8')
    def load_json(path):
        return json.loads(path.read_text(encoding='utf-8'))
    def save_json(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    def slugify(text):
        return re.sub(r'[^\w\s-]', '', text).strip().lower().replace(' ', '-')


class MultiAgentWorkflow:
    """多Agent协作工作流"""
    
    # Agent IDs
    CHIEF_EDITOR = "novel-chief-editor"
    PLANNING_EDITOR = "novel-planning-editor"
    NOVELIST = "novel-novelist"
    ANTI_AI_EDITOR = "novel-anti-ai-editor"
    CONSISTENCY_REVIEWER = "novel-consistency-reviewer"
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.memory_dir = self.project_root / "00_memory"
        self.manuscript_dir = self.project_root / "03_manuscript"
        self.editing_dir = self.project_root / "04_editing"
        
        ensure_dir(self.memory_dir)
        ensure_dir(self.manuscript_dir)
        ensure_dir(self.editing_dir)
    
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
    
    # ============ Agent 1: 策划主编 ============
    
    def planning_editor_generate_brief(self, chapter_no: int, user_direction: str = "") -> str:
        """
        策划主编：生成 Chapter Brief
        """
        print("\n" + "="*60)
        print("📝 Agent 1: 策划主编 - 生成 Chapter Brief")
        print("="*60)
        
        # 读取必要的文件
        novel_plan = ""
        novel_state = ""
        character_tracker = ""
        outline_anchors = {}
        
        try:
            plan_file = self.memory_dir / "novel_plan.md"
            if plan_file.exists():
                novel_plan = read_text(plan_file)
            
            state_file = self.memory_dir / "novel_state.md"
            if state_file.exists():
                novel_state = read_text(state_file)
            
            tracker_file = self.memory_dir / "character_tracker.md"
            if tracker_file.exists():
                character_tracker = read_text(tracker_file)
            
            anchors_file = self.memory_dir / "outline_anchors.json"
            if anchors_file.exists():
                outline_anchors = load_json(anchors_file)
        except Exception as e:
            print(f"⚠️ 读取文件时出错: {e}")
        
        # 提取书名
        book_title = "未命名小说"
        title_match = re.search(r'书名[：:]\s*(.+)', novel_plan)
        if title_match:
            book_title = title_match.group(1).strip()
        
        # 生成 Brief
        brief = f"""# Chapter Brief - 第{chapter_no}章

## 基本信息
- 章节编号：{chapter_no}
- 书名：{book_title}
- 生成时间：{dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 用户指定方向
{user_direction if user_direction else "（无特殊方向，按大纲自动推进）"}

## 当前剧情状态
{novel_state[:2000] if novel_state else '（暂无状态信息）'}

## 主线计划摘要
{novel_plan[:2000] if novel_plan else '（暂无计划）'}

## 角色动态
{character_tracker[:1000] if character_tracker else '（暂无角色信息）'}

## 大纲锚点
{json.dumps(outline_anchors, ensure_ascii=False, indent=2) if outline_anchors else '（暂无锚点信息）'}

---

## 本章任务书

请根据以上信息，生成第{chapter_no}章的完整章节任务书，包含：

### 1. 本章核心任务（1-2句话）
描述本章必须完成的核心剧情任务。

### 2. 节奏档位
- [ ] 慢档（铺垫/羁绊，主线零推进）
- [ ] 中档（次要矛盾升温未爆发）
- [ ] 快档（主线突破，每卷≤2-3次）

### 3. 角色动态
列出本章出场的角色及其状态变化。

### 4. 剧情走向（2-3句话）
描述本章的主要剧情发展。

### 5. 必须埋设/回收的伏笔
列出本章需要处理伏笔。

### 6. 章末悬念要求
描述章末必须留下的钩子。

### 7. 禁止事项（红线）
- ❌ 禁止解决主线核心冲突
- ❌ 禁止角色越界行动
- ❌ 禁止发明新重要设定
"""
        
        print("\n📄 Chapter Brief 已生成")
        return brief
    
    # ============ Agent 2: 写作特工 ============
    
    def novelist_write(self, brief: str) -> str:
        """
        写作特工：根据 Brief 创作正文
        """
        print("\n" + "="*60)
        print("✍️ Agent 2: 写作特工 - 创作正文")
        print("="*60)
        
        # 这里需要AI实际创作，返回占位符表示需要人工输入
        print("\n⚠️ 需要AI根据Brief实际创作正文...")
        print("Brief内容已准备好，请创作纯正文。")
        print("\n提示：正文必须使用以下格式包围：")
        print("NOVEL_TEXT_START")
        print("[纯正文内容]")
        print("NOVEL_TEXT_END")
        
        # 保存Brief供后续使用
        brief_file = self.editing_dir / "current_brief.md"
        write_text(brief_file, brief)
        
        return ""
    
    # ============ Agent 3: 反AI编辑 ============
    
    def anti_ai_review(self, text: str) -> Tuple[str, List[str], str]:
        """
        反AI编辑：检测并去除AI写作痕迹
        """
        print("\n" + "="*60)
        print("🔍 Agent 3: 反AI编辑 - 去AI化审核")
        print("="*60)
        
        issues = []
        humanized_text = text
        
        # AI高频词检查和替换
        ai_phrases = [
            ('不禁', '直接写角色行动'),
            ('仿佛', '用具体描写替代'),
            ('宛如', '用具体描写替代'),
            ('映入眼帘', '直接描写'),
            ('心中暗道', '删除或改为行动'),
            ('暗自思忖', '删除或改为行动'),
            ('沉声道', '说'),
            ('淡淡地说', '说'),
            ('脸色一变', '具体反应'),
            ('身形一顿', '具体动作'),
            ('嘴角微扬', '笑了'),
            ('勾起一抹弧度', '笑了'),
            ('此时此刻', ''),
            ('只见', ''),
        ]
        
        for phrase, suggestion in ai_phrases:
            count = text.count(phrase)
            if count > 0:
                issues.append(f"P1: 「{phrase}」出现{count}次 → 建议：{suggestion}")
        
        # 弱化副词检查
        weak_adverbs = ['微微', '淡淡', '缓缓', '轻轻', '悄然', '默默', '隐隐']
        for adverb in weak_adverbs:
            count = text.count(adverb)
            if count > 0:
                issues.append(f"P1: 弱化副词「{adverb}」出现{count}次")
        
        # 元信息检查（P0）
        meta_patterns = [
            (r'\[.*?\]', '括号内容（可能是元信息）'),
            (r'（注：.*?）', '（注：）标记'),
            (r'【.*?】', '【】标记'),
            (r'TODO', 'TODO标记'),
        ]
        
        for pattern, desc in meta_patterns:
            if re.search(pattern, text):
                issues.append(f"P0: {desc}")
        
        # 第一遍润色
        replacements = [
            ('不禁', ''),
            ('映入眼帘', ''),
            ('此时此刻', ''),
            ('只见', ''),
        ]
        for old, new in replacements:
            humanized_text = humanized_text.replace(old, new)
        
        # 统计问题
        p0_count = sum(1 for i in issues if i.startswith('P0'))
        p1_count = sum(1 for i in issues if i.startswith('P1'))
        p2_count = sum(1 for i in issues if i.startswith('P2'))
        
        # 判定
        if p0_count > 0:
            verdict = "rewrite"
        elif p1_count > 5:
            verdict = "conditional"
        else:
            verdict = "pass"
        
        print(f"\n📊 审核结果:")
        print(f"  - P0: {p0_count}")
        print(f"  - P1: {p1_count}")
        print(f"  - P2: {p2_count}")
        print(f"  - 判定: {verdict}")
        
        if issues:
            print("\n📝 问题清单:")
            for issue in issues[:10]:
                print(f"  - {issue}")
        
        return humanized_text, issues, verdict
    
    # ============ Agent 4: 连载核实官 ============
    
    def consistency_review(self, text: str) -> Tuple[List[str], str]:
        """
        连载核实官：一致性审核
        """
        print("\n" + "="*60)
        print("🔍 Agent 4: 连载核实官 - 一致性检查")
        print("="*60)
        
        issues = []
        
        # 读取追踪文件
        character_tracker = ""
        timeline = ""
        foreshadowing = ""
        
        try:
            tracker_file = self.memory_dir / "character_tracker.md"
            if tracker_file.exists():
                character_tracker = read_text(tracker_file)
            
            timeline_file = self.memory_dir / "timeline.md"
            if timeline_file.exists():
                timeline = read_text(timeline_file)
            
            foreshadowing_file = self.memory_dir / "foreshadowing_tracker.md"
            if foreshadowing_file.exists():
                foreshadowing = read_text(foreshadowing_file)
        except Exception as e:
            print(f"⚠️ 读取追踪文件时出错: {e}")
        
        # 基础一致性检查
        # 检查是否有明显的设定冲突（这里做简化检查）
        
        # 检查角色死亡状态
        death_patterns = ['已经死了', '已经死亡', '死透了']
        for pattern in death_patterns:
            if pattern in text and '但' in text:
                issues.append(f"P1: 可能存在角色死亡后复活的矛盾")
        
        # 检查时间跳跃
        time_jumps = ['三年前', '五年前', '十年前', '三天后', '一周后']
        if any(t in text for t in time_jumps):
            if not timeline:
                issues.append("P1: 存在时间跳跃但缺少时间线追踪")
        
        # 检查新地名/人物
        # 这需要更复杂的NLP处理，这里做简化
        
        # 判定
        if issues:
            verdict = "conditional"
        else:
            verdict = "pass"
        
        print(f"\n📊 审核结果:")
        print(f"  - 发现问题: {len(issues)}")
        print(f"  - 判定: {verdict}")
        
        if issues:
            print("\n📝 问题清单:")
            for issue in issues:
                print(f"  - {issue}")
        
        return issues, verdict
    
    # ============ Agent 5: 总编辑 ============
    
    def chief_editor_judge(self, chapter_no: int, title: str,
                          anti_ai_result: Tuple[str, List[str], str],
                          consistency_result: Tuple[List[str], str]) -> Dict[str, Any]:
        """
        总编辑：汇总判定
        """
        print("\n" + "="*60)
        print("📋 Agent 5: 总编辑 - 汇总判定")
        print("="*60)
        
        humanized_text, ai_issues, ai_verdict = anti_ai_result
        consistency_issues, consistency_verdict = consistency_result
        
        p0_ai = sum(1 for i in ai_issues if i.startswith('P0'))
        p1_ai = sum(1 for i in ai_issues if i.startswith('P1'))
        p2_ai = sum(1 for i in ai_issues if i.startswith('P2'))
        
        # 最终判定
        if ai_verdict == "rewrite" or p0_ai > 0:
            final_verdict = "rewrite"
        elif ai_verdict == "conditional" or consistency_verdict == "conditional":
            final_verdict = "conditional"
        else:
            final_verdict = "pass"
        
        result = {
            "chapter_no": chapter_no,
            "chapter_title": title,
            "anti_ai": {
                "verdict": ai_verdict,
                "p0": p0_ai,
                "p1": p1_ai,
                "p2": p2_ai,
                "issues": ai_issues
            },
            "consistency": {
                "verdict": consistency_verdict,
                "issues": consistency_issues
            },
            "final_verdict": final_verdict,
            "passed": final_verdict == "pass",
            "timestamp": dt.datetime.now().isoformat()
        }
        
        # 保存判定结果
        gate_dir = self.editing_dir / f"gate_artifacts/第{chapter_no}章-{slugify(title)}"
        ensure_dir(gate_dir)
        
        result_file = gate_dir / "gate_result.json"
        save_json(result_file, result)
        
        # 生成报告
        report = f"""# 门禁检查报告 - 第{chapter_no}章

生成时间：{dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 反AI编辑审核
- 判定: {ai_verdict}
- P0: {p0_ai}
- P1: {p1_ai}
- P2: {p2_ai}

## 连载核实官审核
- 判定: {consistency_verdict}
- 问题: {len(consistency_issues)}

## 最终判定
{final_verdict.upper()}

{"✅ 通过门禁检查" if final_verdict == "pass" else "⚠️ 需要修复后重试"}
"""
        
        report_file = gate_dir / "gate_result.md"
        write_text(report_file, report)
        
        print(f"\n📊 最终判定: {final_verdict.upper()}")
        print(f"📁 报告已保存: {gate_dir}")
        
        return result
    
    # ============ 主工作流 ============
    
    def run_workflow(self, chapter_no: Optional[int] = None, 
                    user_direction: str = "") -> Dict[str, Any]:
        """
        运行完整的多Agent工作流
        """
        if chapter_no is None:
            chapter_no = self.get_current_chapter()
        
        print("\n" + "="*60)
        print(f"📚 多Agent协作工作流 - 第{chapter_no}章")
        print("="*60)
        
        results = {
            "chapter_no": chapter_no,
            "passed": False,
            "steps": []
        }
        
        # 步骤1: 策划主编生成Brief
        print("\n[步骤 1/4] 策划主编生成 Chapter Brief...")
        brief = self.planning_editor_generate_brief(chapter_no, user_direction)
        results["steps"].append({"agent": "planning-editor", "status": "completed"})
        
        # 步骤2: 写作特工创作正文
        print("\n[步骤 2/4] 等待写作特工创作正文...")
        # 这里需要实际调用AI创作
        print("\n⚠️ 提示：请在对话中提供正文内容")
        print("格式：NOVEL_TEXT_START ... NOVEL_TEXT_END")
        
        results["steps"].append({"agent": "novelist", "status": "pending"})
        
        # 步骤3: 双审核（反AI编辑 + 连载核实官）
        print("\n[步骤 3/4] 执行双审核...")
        # 这里需要正文内容才能执行
        
        results["steps"].append({"agent": "reviewers", "status": "pending"})
        
        # 步骤4: 总编辑判定
        print("\n[步骤 4/4] 总编辑汇总判定...")
        
        results["steps"].append({"agent": "chief-editor", "status": "pending"})
        
        print("\n" + "="*60)
        print("📝 工作流准备完成")
        print("请提供正文内容以继续执行审核流程")
        print("="*60)
        
        return results
    
    def execute_review(self, text: str, chapter_no: Optional[int] = None, 
                      title: str = "待定") -> Dict[str, Any]:
        """
        执行审核流程（需要先有正文）
        """
        if chapter_no is None:
            chapter_no = self.get_current_chapter()
        
        print("\n" + "="*60)
        print(f"🔍 执行审核流程 - 第{chapter_no}章")
        print("="*60)
        
        # 反AI编辑审核
        anti_ai_result = self.anti_ai_review(text)
        
        # 连载核实官审核
        consistency_result = self.consistency_review(text)
        
        # 总编辑判定
        result = self.chief_editor_judge(chapter_no, title, anti_ai_result, consistency_result)
        
        return result


def main():
    parser = argparse.ArgumentParser(description="多Agent协作工作流引擎")
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # run 命令
    run_parser = subparsers.add_parser("run", help="运行工作流")
    run_parser.add_argument("--project-root", required=True, help="项目根目录")
    run_parser.add_argument("--chapter", type=int, help="章节号")
    run_parser.add_argument("--direction", default="", help="用户方向")
    
    # review 命令
    review_parser = subparsers.add_parser("review", help="执行审核")
    review_parser.add_argument("--project-root", required=True, help="项目根目录")
    review_parser.add_argument("--chapter", type=int, help="章节号")
    review_parser.add_argument("--text", required=True, help="待审核正文")
    review_parser.add_argument("--title", default="待定", help="章节标题")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    project_root = Path(args.project_root)
    workflow = MultiAgentWorkflow(project_root)
    
    if args.command == "run":
        result = workflow.run_workflow(chapter_no=args.chapter, user_direction=args.direction)
        print("\n" + json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.command == "review":
        result = workflow.execute_review(text=args.text, chapter_no=args.chapter, title=args.title)
        print("\n" + json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
