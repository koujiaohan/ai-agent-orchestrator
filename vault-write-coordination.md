# 多 agent 窗口并发写 vault 的根治：队列 + 单写者

当多个 agent 窗口（BRAIN/WB、自媒体 agent、审核 agent…）共享同一个 Obsidian vault 的 git 仓库时，各自提交会**抢 HEAD**，把彼此的 commit 互相挤成悬空对象——你刚写进去的笔记，下一秒被另一个窗口的提交覆盖掉。

本文记录我们用「写入队列 + 物理单写者」彻底根治这个问题的方案。它和本仓库的 `Orchestrator` 是同一类思想：**把「谁能动共享状态」收敛成唯一一个进程**。

## 为什么写它

真实踩坑：本机两个 agent 窗口都直接 `git commit` 同一个 vault 仓库。两个进程几乎同时提交，后提交者基于旧 HEAD 推进，把前者的 commit 变成悬空对象（笔记丢失）。这不是偶发，是**并发写同一 git 仓库的必然冲突**。

核心矛盾：

- vault 是「主 agent / 自媒体 agent / 审核 agent」共享的单一事实源
- 但 git 仓库只允许一个写者安全推进 HEAD

## 核心心法（一句话）

**物理单写者**：整个系统里，只有**一个进程**能碰 vault 的文件 + git。其他 agent 不直接写文件，只把「写请求」丢进队列，由唯一写者串行消费。

## 架构

```
[ BRAIN 窗口 ]   [ 自媒体 agent ]   [ 审核 agent ]   …其它窗口
      │               │                  │
      │   只投 JSON 写请求（不碰文件/git）                │
      ▼               ▼                  ▼
┌─────────────────────────────────────────────┐
│            vault_write_queue/                │  ← 普通目录，纯 JSON，无锁竞争
│   req-xxx.json  (target/action/content/...)  │
└───────────────────────┬─────────────────────┘
                         │  串行消费（一次一个）
                         ▼
              ┌────────────────────┐
              │  vault_inbox_daemon │  ← 唯一写者：写文件 + commit + 重建索引
              │  (单进程串行)        │
              └─────────┬──────────┘
                         ▼
                  Obsidian vault (git)
```

为什么不让「常驻 daemon」独立跑、别的窗口也直接 commit？那样又回到**双写者**——daemon 提交时别的窗口也在提交，并发回潮。必须保证**物理上只有一个进程动 git**。

## 怎么用（接入方视角）

任何 agent 想写 vault，二选一：

**方式 A：直接调命令**（推荐）
```bash
python vault_inbox_daemon.py --enqueue \
  --target "20-项目/WorldQuant-BRAIN/xxx.md" \
  --action write \
  --content "..." \
  --source 抖音自媒体 \
  --msg "抖音自媒体: 写XXX"
# action: write / append / edit；append 追加；edit 需 --old/--new；覆盖已存在加 --force
```
投完调一次让唯一写者入库：
```bash
python vault_inbox_daemon.py --once
```

**方式 B：丢 JSON 文件** 到 `vault_write_queue/req-xxx.json`：
```json
{
  "target": "20-项目/WorldQuant-BRAIN/xxx.md",
  "action": "write",
  "content": "...",
  "source": "抖音自媒体",
  "commit_msg": "抖音自媒体: 写XXX"
}
```
唯一写者（WB 侧入库入口）每次入库会自动消费队列，所以直接 `--once` flush 即可。

## 红线（代码硬实现）

- 不碰 `20-方法论/全局规则.md`（非 wb 来源拒绝）
- 不支持 `delete`（防误删真文件）
- 路径越界 → REJECT
- 字段完整说明见同目录 `VAULT_WRITE_QUEUE_API.md`

## 诚实边界

- WB 窗口关闭时队列会堆积（**不丢不冲突**，下轮入库消费）。若需 WB 关闭时也即时消费，须让 WB 自身也走队列而非直接 commit，再上常驻兜底 daemon——这是另一个权衡，当前未启用。
- 这层机制只解决「并发写冲突」，不解决「写什么内容对不对」——内容质量仍由各 agent 自己的门禁负责。

## 文件清单（位于 agent 中枢脚本目录，如 AgentTeam）

| 文件 | 作用 |
|---|---|
| `vault_inbox_daemon.py` | 消费队列、写文件、`commit + 重建语义索引`（唯一写者） |
| `VAULT_WRITE_QUEUE_API.md` | 接入说明、字段表、红线 |
| `Inbox/【协作红线】vault写入必须走daemon队列.md` | 给其它 agent 看的红线文档（转发即完成跨窗口协调） |

## License
MIT
