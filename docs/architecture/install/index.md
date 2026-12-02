---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-install"
title: "Omni 安装管线"
project: "HARNESSPLUGIN"
architecture_path: "install/index"
parent: "ARCH-HARNESSPLUGIN-root"
page_kind: "overview"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# Omni 安装管线

> 从 `omni.global.toml` 声明到两端磁盘安装产物的过程。Omni 本体属另一仓库（`~/Work/code/omni`），本页只描述输入、输出与本仓库侧的观察。

## 当前状态

安装入口是仓库根的 `omni.global.toml`：`[install] harness = ["claude","codex"]`、`scope = "user"`、`mode = "native"`。`[plugins]` 声明两个本地 `file:` 包与三个 registry 包（`@pinefield/plugin-omni` 0.2.1、`spec-compilation` 0.6.2、`lark-workbench` 0.1.4）。`[skills]` 声明独立 Skill 来源。

执行方式（文件头注释）：PATH 上的 Omni 0.2.3 会把安装固定为 project scope，因此实际用本地源码构建后运行 `node ../omni/packages/omni-core/dist/index.js install --config omni.global.toml`。该文件只声明期望内容，创建它不执行安装。

安装器行为（读自 omni-core 源码，非本仓库代码）：

1. `discoverPlugin` 按目录约定收集：`skills/*/SKILL.md` 列入 `plugin.skills`；`agents/*.md`；`hooks/hooks.json` 存在即声明；不读取 `package.json#files`。
2. Claude 侧 native 模式：在 `~/.claude/plugins/marketplaces/<marketplace>/plugins/<name>/` 写插件树（`writeClaudePluginTree`，copy 模式），生成 `.claude-plugin/plugin.json` manifest（有 hooks.json 时显式声明 `hooks` 字段）与 marketplace.json，然后调 Claude Code CLI 完成注册。写树时复制：skills（逐 skill 目录）、agents（整目录）、`hooks` 与 `scripts` 附属目录、`.app.json`、`assets`。**`commands/` 不在其中**。
3. Codex 侧：写 `~/.agents/plugins/...` 对应树，skills/agents 逐项复制，`hooks`/`scripts` 同样作为附属目录复制。
4. `[skills]` 表由 Skills CLI direct 安装（不经插件包装），产物锁在 `skills-lock.json`（见 [独立 Skill 仓库](../skills/index.md)）。

## 边界与上下文

本仓库提供清单与插件源；Omni 负责解析、复制、注册；Claude Code / Codex 负责运行时加载。`omni.global.toml` 中用户侧未提交的手工调整（增删第三方 skill 条目）是声明演进，本页不逐一记录。

## 设计地图

1. [english-improver 安装产物](english-improver-install.md) — 一次安装后，marketplace 副本里实际有什么、cache 与源的关系、修改如何生效。

## 横切关注点

- **重装生效链**：改源仓库代码不会影响已安装副本；必须重跑 Omni 安装（native copy 模式下源到 marketplace 是物理拷贝）。
- **scope 陷阱**：PATH 上 Omni 0.2.3 忽略 `--global` 且固定 project scope；正确安装依赖本地构建的 omni-core（文件头注释已记录该约束）。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- Omni 复制范围（skills/agents/hooks/scripts/assets）与 `package.json#files` 声明（含 `commands/`、`src/`、`README.md`、`LICENSE`）互不感知；两套"打包边界"并存且不一致，尚无规格确认哪套是权威。
