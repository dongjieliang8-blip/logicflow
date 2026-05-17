# LogicFlow -- Multi-Agent Formal Verification Pipeline

[English](#english) | [中文](#chinese)

---

<a name="english"></a>
## English

**LogicFlow** is a multi-agent AI pipeline that orchestrates 5 specialized agents to formally verify code correctness through structured long-chain reasoning and logical proof.

```
Parser -> SpecAgent -> Prover -> Checker -> Reporter
   |          |           |         |          |
   v          v           v         v          v
  Extract   Generate    Attempt   Verify    Generate
  AST &     Formal      Formal    Safety    Verification
  CFG       Specs       Proofs    Props     Report
```

### Architecture

| Agent | Role | Input | Output |
|-------|------|-------|--------|
| **Parser** | Extract AST, control flow, data flow, invariants from source code | Raw source files | Structured code analysis with verification candidates |
| **SpecAgent** | Generate formal specifications (pre/post conditions, loop invariants, assertions) | Parser analysis | Predicate-logic specifications for each function |
| **Prover** | Attempt formal proofs (induction, contradiction, symbolic execution), find counterexamples | Formal specifications | Proof results with proved/disproved/counterexample status |
| **Checker** | Verify type safety, null safety, resource safety, concurrency safety | Parser + Prover outputs | Safety assessment across 4 dimensions |
| **Reporter** | Synthesize all results into actionable verification report with fix suggestions | All upstream outputs | Final verdict, findings, proved properties, recommendations |

### Key Features

- **Formal methods for mainstream development**: Brings theorem-proving and model-checking concepts to everyday code review
- **5-agent pipeline**: Each agent specializes in one verification phase, building a reasoning chain across 5 stages
- **Structured inter-agent communication**: All agent outputs are JSON-serializable, enabling pipelining and audit trails
- **Multi-dimensional safety checking**: Type safety, null safety, resource safety, concurrency safety in one pass
- **Counterexample generation**: When properties fail, LogicFlow provides concrete inputs that trigger the failure
- **Actionable reports**: Every finding includes specific fix suggestions with code-level detail

### Quick Start

```bash
# Clone
git clone https://github.com/dongjieliang8-blip/logicflow.git
cd logicflow

# Install
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env: set MIMO_API_KEY=tp-xxx

# Run full verification pipeline on a project
python -m src.main run ./demo/sample_project

# Run parser only (dry run)
python -m src.main parse ./demo/sample_project

# Check config
python -m src.main config
```

### Demo Output

```
╭──────────────────────────────────────────╮
│ STAGE 1/5: Parser Agent -- analyzing     │
│ code structure                           │
╰──────────────────────────────────────────╯
┌──────────── Parser Analysis ─────────────┐
│ Total Functions   │ 7                     │
│ Total Branches    │ 12                    │
│ Total Loops       │ 4                     │
│ Max Nesting Depth │ 3                     │
│ Has Recursion     │ True                  │
│ Has Concurrency   │ False                 │
└──────────────────────────────────────────┘
Invariants identified: 5

╭──────────────────────────────────────────╮
│ STAGE 2/5: SpecAgent -- generating       │
│ formal specifications                    │
╰──────────────────────────────────────────╯
Functions specified: 7
Pre-conditions: 14
Post-conditions: 11
Loop invariants: 4

...

╭──────────────────────────────────────────╮
│ STAGE 5/5: Reporter Agent -- generating  │
│ verification report                      │
╰──────────────────────────────────────────╯
Verdict: PARTIALLY_VERIFIED
Confidence: high
Properties: 5 proved, 0 disproved, 2 inconclusive
Recommendations: 3

Pipeline Complete -- Time: 45.2s -- Verdict: PARTIALLY_VERIFIED
```

### Requirements

- Python 3.10+
- Mimo API key (provided via Xiaomi 100T token plan)
- OpenAI Python SDK (works with Mimo's compatible API)

### Token Consumption

A full pipeline run on a ~50-file codebase consumes approximately 300-600 million tokens across all 5 agents, depending on codebase complexity and verification depth.

---

<a name="chinese"></a>
## 中文

**LogicFlow** 是一个多 Agent 协作的 AI 形式化验证流水线，通过 5 个角色分工明确的 Agent 实现代码解析 -> 规范生成 -> 形式化证明 -> 安全检查 -> 验证报告的完整闭环。

### 架构

```
Parser（解析器） -> SpecAgent（规范生成器） -> Prover（证明器） -> Checker（检查器） -> Reporter（报告器）
     |                    |                       |                  |                   |
     v                    v                       v                  v                   v
  提取AST与           生成形式化              尝试形式化          验证四维              生成验证
  控制流图            前置/后置条件           证明/反例           安全属性              报告与修复
  识别不变量          循环不变量              归纳/反证           类型/空值             建议
                                          符号执行            资源/并发
```

### Agent 职责

| Agent | 核心能力 |
|-------|---------|
| **Parser** | 提取抽象语法树、控制流图、数据流，识别循环不变量和潜在验证目标 |
| **SpecAgent** | 生成谓词逻辑形式的前置条件、后置条件、循环不变量和断言 |
| **Prover** | 尝试归纳法、反证法、符号执行等形式化证明，构造反例 |
| **Checker** | 验证类型安全、空值安全、资源安全、并发安全四大维度 |
| **Reporter** | 综合所有结果生成验证报告，提供修复建议和优先级排序 |

### 核心亮点

- **形式化方法平民化**：将定理证明和模型检测概念引入日常代码审查
- **5-Agent 流水线**：每个 Agent 专攻一个验证阶段，形成跨 5 阶段的推理链路
- **结构化通信**：所有 Agent 间通信均为 JSON 格式，可追溯、可审计
- **四维安全检查**：一次通过完成类型安全、空值安全、资源安全、并发安全检查
- **反例生成**：当属性验证失败时，提供触发失败的具体输入
- **可操作报告**：每个发现都包含具体的代码级修复建议

### 快速开始

```bash
git clone https://github.com/dongjieliang8-blip/logicflow.git
cd logicflow
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入 MIMO_API_KEY=tp-xxx
python -m src.main run ./demo/sample_project
```

### 技术栈

- **LLM**: Mimo API（兼容 OpenAI SDK）
- **CLI**: Click + Rich
- **语言**: Python 3.10+
- **Token 消耗**: 完整流水线运行约消耗 3000-6000 万 Token（50 文件规模）

---

## License

MIT
