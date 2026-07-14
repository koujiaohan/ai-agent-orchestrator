"""子 agent 定义：每个 specialist 负责一类子任务。

这里的 _respond 用规则/假数据模拟 LLM 输出，保证 clone 下来零配置即可运行。
真实生产环境：把 _respond 换成对大模型 API 的调用即可，调度逻辑完全不用动。
"""
from dataclasses import dataclass


@dataclass
class Task:
    name: str
    payload: str


@dataclass
class Result:
    agent: str
    task: str
    output: str


class BaseAgent:
    role = "base"

    def handle(self, task: Task) -> Result:
        return Result(self.role, task.name, self._respond(task.payload))

    def _respond(self, text: str) -> str:
        return f"[{self.role}] 已处理：{text[:40]}..."


class ResearcherAgent(BaseAgent):
    """调研型子 agent：负责搜集/结构化信息。"""
    role = "researcher"

    def _respond(self, text: str) -> str:
        return (
            f"调研结论（关于「{text}」）：\n"
            "  1. 该方向主流方案是基于检索增强（RAG）\n"
            "  2. 关键痛点是内容去重与断链\n"
            "  3. 可复用的开源组件有 Obsidian + faster-whisper"
        )


class WriterAgent(BaseAgent):
    """写作型子 agent：负责生成可读草稿。"""
    role = "writer"

    def _respond(self, text: str) -> str:
        return f"草稿：本文围绕「{text}」展开，先讲背景与痛点，再给落地方案，最后总结收益。"


class CriticAgent(BaseAgent):
    """质检型子 agent：负责纠错/门禁，模拟「防幻觉」关卡。"""
    role = "critic"

    def _respond(self, text: str) -> str:
        issues = []
        if len(text) < 20:
            issues.append("内容过短，信息量不足")
        if "方案" not in text:
            issues.append("缺少明确方案描述")
        return "质检通过 ✅" if not issues else "需修改：" + "；".join(issues)
