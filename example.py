"""演示入口：主 agent 编排三个子 agent 完成一次「调研 → 写稿 → 质检」闭环。

运行：
    python example.py
"""
from orchestrator import Orchestrator


def demo() -> None:
    orch = Orchestrator()
    request = "如何用本地模型搭建自动化知识库"
    out = orch.run(request)

    print("=== 最终汇总 ===")
    print("调研 :", out["research"].splitlines()[0])
    print("写稿 :", out["write"])
    print("质检 :", out["critique"])


if __name__ == "__main__":
    demo()
