# ai-agent-orchestrator

一个**最小可运行**的多 agent 协作演示：一个「主 agent」负责把任务拆开、派发给多个「子 agent」、再汇总结果。零配置、`python example.py` 直接看效果，**不依赖任何大模型 API 或外部服务**。

## 为什么写它

真实的 AI Agent 系统核心不是"调一次模型"，而是**编排**：谁来做规划、谁来干具体活、谁来把关质量。本项目把这条链路抽成最干净的骨架，方便你：

- 理解「主 agent + 子 agent 协作」到底长什么样
- 在自己的项目里直接套用这套调度结构
- 把演示用的"假回复"换成真实 LLM 调用（只需改 `_respond`）

## 架构

```
用户请求
   │
   ▼
┌─────────────┐
│ Orchestrator│  ← 主 agent：plan() 拆解、route() 派发、汇总
└──────┬──────┘
       │ 按任务类型路由
   ┌───┼────────┐
   ▼   ▼        ▼
[researcher] [writer] [critic]   ← 子 agent：各管一摊
```

| 角色 | 职责 |
|---|---|
| `Orchestrator` | 任务规划、路由、结果汇总 |
| `ResearcherAgent` | 调研 / 信息结构化 |
| `WriterAgent` | 生成可读草稿 |
| `CriticAgent` | 质检门禁（模拟防幻觉） |

## 运行

```bash
python example.py
```

输出示例：

```
🧠 主 agent 收到请求：如何用本地模型搭建自动化知识库

→ 派发给子 agent [research] ...
  调研结论（关于「如何用本地模型搭建自动化知识库」）：

→ 派发给子 agent [write] ...
  草稿：本文围绕「如何用本地模型搭建自动化知识库」展开...

→ 派发给子 agent [critique] ...
  质检通过 ✅
```

## 接入真实大模型

演示里的 `BaseAgent._respond` 是规则化假数据。接入真实 LLM 只需把各子 agent 的 `_respond` 换成 API 调用，例如：

```python
import openai  # 或任意 SDK

class ResearcherAgent(BaseAgent):
    role = "researcher"
    def _respond(self, text: str) -> str:
        resp = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": f"调研：{text}"}],
        )
        return resp.choices[0].message.content
```

调度、路由、汇总逻辑完全不用改——这就是编排层与执行层解耦的价值。

## License

MIT
