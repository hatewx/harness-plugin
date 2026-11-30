# Harness Plugin

Omni-based plugin collection for reusable agent capabilities across harnesses.

## Packages

- `@in404/plugin-noesis` — Noesis knowledge workflows, including `collect`, `digest`, and `retrieval-reflex`.
- `@in404/plugin-english-improver` — English writing improvement skill and related hook/command assets adapted from `english-improver`.

## Standalone Skills

- `engineering-atlas` — 为任意项目选择架构与机制图型，复用个人博客／PineField 视觉语法，提供可编辑 SVG 和论文白底／灰度适配。

- `pinerouter-approval-fulfillment` — 按已通过的飞书预算审批登记记录、复用或创建 PineRouter 项目并生成 Key，完整预演并确认后执行。
- `pinerouter-budget-application` — 准备 PineRouter Token 预算和 Key 申请：查重相似项目、按模型目录估算成本，确认后提交飞书审批。
- `patent-disclosure-cn` — Evidence-traceable Chinese invention and utility-model disclosure drafting for inventor–AI–patent-agent collaboration.
- `employee-offboarding` — Verify and clean up employee access in PineRouter and Cursor, with identity checks and safe handling of missing accounts.
- `write-rd-monthly-report` — Evidence-based R&D operating monthly reports organized by technical tracks and product mappings.
- `pf-writing` — PineField 专题文章写作风格：文首 meta 表与摘要、绿／黄／红关键字色标、交付前 no-slop 检查。

Install the standalone skill through Omni:

```bash
omni skills add . --skill write-rd-monthly-report
```

From a consuming project, reference this repository as the skill source:

```bash
omni skills add ../code/harness-plugin --skill patent-disclosure-cn
```

## Omni Layout

Each package is an Omni plugin package:

```text
packages/plugin-*/
├── package.json
├── skills/
├── agents/
├── hooks/
├── commands/
└── scripts/
```

Omni discovers skills from `skills/<skill-name>/SKILL.md` and plugin metadata from `package.json#omni`.

## Local Install Example

```bash
omni install \
  --source file:./packages/plugin-noesis \
  --harness claude,codex \
  --scope project
```

```bash
omni install \
  --source file:./packages/plugin-english-improver \
  --harness claude,codex \
  --scope project
```

## 全局 Skill 安装与更新

```sh
omni skills add /path/to/harness-plugin --skill engineering-atlas --global --agent codex --agent claude-code --yes
```

本机此命令把选中的 Skill 复制到 `~/.agents/skills/engineering-atlas`；Codex 从该全局目录发现，Claude Code 的 `~/.claude/skills/engineering-atlas` 是指向它的软链接。仓库源码与全局副本之间不是软链接，修改源码后需重跑安装同步。该说明记录此安装方式，不代表仓库内所有 Skill 都已安装，也不改变其他安装方式的行为。
