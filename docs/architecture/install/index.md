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
updated: "2026-12-11"
associated_specs: []
---

# Omni 安装管线

> 从 `omni.global.toml` 声明到两端磁盘安装产物的过程。Omni 本体属另一仓库（`~/Work/code/omni`），本页只描述输入、输出与本仓库侧的观察。

## 当前状态

安装入口是仓库根目录的 `omni.global.toml`。它指定 Claude Code 与 Codex，使用 `scope = "user"`、`mode.plugin = "native"` 和 `mode.skill = "direct"`。`[plugins]` 声明两个本地包和四个 registry 包，`[skills]` 声明独立 Skill 来源，其中 Firecrawl 对应单个 `firecrawl` 条目。

从仓库根目录执行：

```sh
omni install --config omni.global.toml
```

CLI 需要支持独立安装模式和 user scope。本机已用链接到本地构建的 Omni 验证。重复运行时，版本、内容和目标状态均一致的项目会跳过。实跑确认 6 个插件在两端的 12 个目标与 11 个独立 Skills 全部跳过。

安装器行为（读自 omni-core 源码，非本仓库代码）：

1. `discoverPlugin` 按目录约定收集：`skills/*/SKILL.md` 列入 `plugin.skills`；`agents/*.md`；`hooks/hooks.json` 存在即声明；不读取 `package.json#files`。
2. Claude 侧 native 模式：在 `~/.claude/plugins/marketplaces/<marketplace>/plugins/<name>/` 写插件树（`writeClaudePluginTree`，copy 模式），生成 `.claude-plugin/plugin.json` manifest（有 hooks.json 时显式声明 `hooks` 字段）与 marketplace.json，然后调 Claude Code CLI 完成注册。写树时复制：skills（逐 skill 目录）、agents（整目录）、`hooks` 与 `scripts` 附属目录、`.app.json`、`assets`。**`commands/` 不在其中**。
3. Codex 侧：写 Codex 配置目录下的 `plugins/marketplaces/<marketplace>/plugins/<name>/` 对应树，skills/agents 逐项复制，`hooks`/`scripts` 同样作为附属目录复制。
4. `[skills]` 表由 Skills CLI direct 安装（不经插件包装），安装由上游 Skills CLI 记录，Omni 的 user scope 安装记录保存在本仓库的 `.omni/user/.omni.lock.json`（见 [独立 Skill 仓库](../skills/index.md)）。

## 边界与上下文

本仓库提供清单与插件源；Omni 负责解析、复制、注册；Claude Code / Codex 负责运行时加载。`omni.global.toml` 中用户侧未提交的手工调整（增删第三方 skill 条目）是声明演进，本页不逐一记录。

## 设计地图

1. [english-improver 安装产物](english-improver-install.md) — 一次安装后，marketplace 副本里实际有什么、cache 与源的关系、修改如何生效。

## 横切关注点

- **本地源变更**。native 插件以物理副本加载。修改本地源后，重新运行安装会检测内容变化并刷新受影响的目标。
- **全局路径**。user scope 写入两端的用户级目录。Omni 安装记录按调用仓库存放。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- Omni 复制范围（skills/agents/hooks/scripts/assets）与 `package.json#files` 声明（含 `commands/`、`src/`、`README.md`、`LICENSE`）互不感知；两套"打包边界"并存且不一致，尚无规格确认哪套是权威。
