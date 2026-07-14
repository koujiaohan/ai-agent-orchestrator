"""主 agent（Orchestrator）：负责任务拆解、路由、汇总。

演示一个最小可跑的多 agent 协作闭环：
    用户请求 → 主 agent 规划 → 派发给对应子 agent → 汇总结果
不依赖任何外部服务，纯标准库即可运行。
"""
from agents import Task, Result, ResearcherAgent, WriterAgent, CriticAgent


class Orchestrator:
    def __init__(self) -> None:
        # 注册子 agent 池（角色 → 实例）
        self.workers = {
            "research": ResearcherAgent(),
            "write": WriterAgent(),
            "critique": CriticAgent(),
        }

    def plan(self, request: str) -> list[Task]:
        """把用户请求拆成有序子任务。

        真实环境可由 LLM 动态生成这一步，这里用固定流水线做演示。
        """
        return [
            Task("research", request),
            Task("write", request),
            Task("critique", request),
        ]

    def route(self, task: Task) -> Result:
        """按任务名路由到对应 specialist 子 agent。"""
        worker = self.workers.get(task.name)
        if worker is None:
            raise ValueError(f"没有能处理「{task.name}」的子 agent")
        return worker.handle(task)

    def run(self, request: str) -> dict:
        print(f"🧠 主 agent 收到请求：{request}\n")
        plan = self.plan(request)
        results: dict[str, str] = {}
        for task in plan:
            # 质检阶段检查的是「写稿产物」而非原始请求，体现门禁/防幻觉价值
            payload = results["write"] if task.name == "critique" else task.payload
            print(f"→ 派发给子 agent [{task.name}] ...")
            res = self.route(Task(task.name, payload))
            results[task.name] = res.output
            print(f"  {res.output.splitlines()[0]}\n")
        return results
