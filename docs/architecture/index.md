---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-root"
title: "harness-plugin 架构文档与安装边界 系统架构"
project: "HARNESSPLUGIN"
architecture_path: "index"
parent: ""
page_kind: "overview"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# harness-plugin 系统架构

> 本页是 harness-plugin 仓库的系统总览。三个子域继续拆分：插件包、Omni 安装管线、独立 Skill 仓库。

## 当前状态

本仓库是个人 harness 插件的源仓库，产物通过 Omni 安装到本机 Claude Code 与 Codex 两端：

- **插件包**（`packages/plugin-english-improver`、`packages/plugin-noesis`）以 `file:` 源经 Omni native 模式安装，english-improver 的 UserPromptSubmit hook 已在本机 Claude Code 实际运行（日志证据：`check-english.log` 的 `check-english-done` 条目）。
- **独立 Skill**（仓库根 `skills/`，8 个）经 Skills CLI direct 安装，由 `skills-lock.json` v2 锁定来源与哈希。
- `packages/plugin-monthly-report` 是空目录：仅有 `.codex-plugin/` 与空的 `skills/write-rd-monthly-report/`，未被 git 跟踪，也未出现在 `omni.global.toml` 的 `[plugins]` 中；对应能力由根 `skills/write-rd-monthly-report` 承担。
- 规格基线（`.spec/`、`docs/architecture/`）于 2026-11-30 由存量接入建立，当前没有已发布的 ADR/Contract/Spec。

使用者是仓库所有者本人；无多团队协作，无 CI。

## 边界与上下文

**包含**：两个插件包的源码与测试、Omni 安装清单（`omni.global.toml`）、全局 Skill 锁（`skills-lock.json`）、独立 Skill 源、架构文档。

**不包含**：
- Omni 本体（`~/Work/code/omni`）——安装器的实现与行为归该仓库所有，本仓库只声明期望的安装输入；
- 各 harness 的插件加载器（Claude Code 的 plugin loader、Codex 的 `.agents` 加载）；
- 第三方 Skill 的上游仓库（本仓库只锁 commit/hash）。

关键外部依赖：MiniMax chat API（english-improver hook 的模型后端）、`~/.claude` 与 `~/.agents` 两个安装目标、用户 shell rc（`~/.bash_profile`，hook 兜底读取 `MINI_AUTH_TOKEN`）。

## 设计地图

按阅读顺序：

1. [插件包](packages/index.md) — 仓库里有哪些插件，每个插件由什么构成（hook、command、skill、agents）。
2. [english-improver 插件](packages/english-improver.md) — 一条 UserPromptSubmit 从 stdin JSON 到终端建议框的完整链路，含环境变量兜底。
3. [noesis 插件](packages/noesis.md) — 三个纯 Skill 工作流（collect / digest / retrieval-reflex），无代码。
4. [Omni 安装管线](install/index.md) — `omni.global.toml` 声明如何变成两端磁盘上的安装产物。
5. [english-improver 安装产物](install/english-improver-install.md) — 安装后各目录里实际有什么、多副本如何分布。
6. [独立 Skill 仓库](skills/index.md) — 根 `skills/` 的 8 个独立 Skill 与锁文件。
7. [插件自带 Skill 与独立 Skill](skills/plugin-skills.md) — 两种 Skill 分发通道的区别与现状交叠。

## 横切关注点

- **密钥卫生**：hook 需要的 `MINI_AUTH_TOKEN` 不进入任何本仓库文件；脚本从进程环境读取，缺失时在子 shell 里 source 用户 rc 兜底（见 [english-improver 插件](packages/english-improver.md)）。日志 `check-english.log` 不记录 token。
- **多副本一致性**：源仓库 → Omni marketplace 副本 → Claude Code cache 共三层物理拷贝，修改源码后必须经 Omni 重装才生效（见 [安装产物](install/english-improver-install.md)）。
- **测试**：`npm run --workspaces test` 覆盖包内断言（manifest 存在性、hook 命令形态、skill frontmatter）；无 CI。

## 关联规格

本页通过 frontmatter 的 `associated_specs` 关联支撑当前设计的 ADR、Contract 或 Spec，不复制其中的规范条款。当前项目尚无已登记的规格单元。

## 演进与风险

- **安装产物的文档边界是隐式的**：`docs/` 与 `.spec/` 目前不会进入任何安装渠道（npm `files` 白名单、Omni 目录约定、Skills CLI 单目录复制三套机制均不含它们，2026-12-04 实测），但该保证没有规格或检查守护；未来往 `files` 加目录或挪动 `.spec` 位置都不会报警。是否立契约见 [插件自带 Skill 与独立 Skill](skills/plugin-skills.md)。
- **`commands/` 未被 Omni 打包**：Omni 的 `writeClaudePluginTree` 只复制 skills/agents/hooks/scripts/assets，`commands/` 目录不进入安装产物（marketplace 副本实测无该目录）。slash command `en-improver` 仅存在于源仓库，未随安装分发——这是现状，不是已确认的设计。
- **`src/utils.ts` 为遗留代码**：与 `hooks/scripts/check-english.ts` 内的 `shouldImprove`/`getSkillPrompt` 重复，且路径基准不同（`../skills` vs `../../skills`）；当前无人引用它（`check-english.ts` 只 `import` prompt-policy.mjs）。
- **空包 `plugin-monthly-report`**：未跟踪、未声明，属于待清理或待补全的遗留。
- `check-english.log` 与 `.DS_Store`（部分）被 git 跟踪，属仓库卫生问题。
