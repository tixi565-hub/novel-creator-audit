#!/usr/bin/env python3
"""
检查 tool_results 文件夹，获取 Agent 完整响应
当 chat_with_agent 返回空时调用此脚本
"""

import os
import glob

def get_latest_tool_result(workspace_dir: str = None, limit: int = 3) -> list:
    """获取最新的 tool_results 文件"""
    if workspace_dir is None:
        workspace_dir = os.path.dirname(os.path.abspath(__file__))
        workspace_dir = os.path.dirname(workspace_dir)  # 回到上级目录
    
    tool_results_dir = os.path.join(workspace_dir, 'tool_results')
    
    if not os.path.exists(tool_results_dir):
        print(f"❌ tool_results 目录不存在: {tool_results_dir}")
        return []
    
    # 获取所有文件并按修改时间排序
    files = glob.glob(os.path.join(tool_results_dir, '*.txt'))
    files.sort(key=os.path.getmtime, reverse=True)
    
    return files[:limit]

def read_tool_result_content(file_path: str) -> str:
    """读取 tool_result 文件内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    except Exception as e:
        return f"读取失败: {e}"

def check_and_get_response(workspace_dir: str = None) -> dict:
    """检查最新响应并返回"""
    files = get_latest_tool_result(workspace_dir)
    
    if not files:
        return {"status": "error", "message": "没有找到 tool_results 文件"}
    
    results = []
    for f in files:
        content = read_tool_result_content(f)
        results.append({
            "file": os.path.basename(f),
            "size": len(content),
            "preview": content[:500] if content else "",
            "content": content
        })
    
    return {
        "status": "success",
        "count": len(results),
        "files": results
    }

if __name__ == "__main__":
    result = check_and_get_response()
    print(f"状态: {result['status']}")
    print(f"找到 {result['count']} 个文件")
    print()
    for item in result['files']:
        print(f"📄 {item['file']} ({item['size']} bytes)")
        print(f"预览: {item['preview'][:200]}...")
        print()
