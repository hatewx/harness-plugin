---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-packages"
title: "插件包"
project: "HARNESSPLUGIN"
architecture_path: "packages/index"
parent: "ARCH-HARNESSPLUGIN-root"
page_kind: "overview"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# 插件包

> 本页概述 `packages/` 下的插件包。每个插件的内部设计见对应专题页。

## 当前状态

`packages/` 是 npm workspaces 根（`package.json#workspaces: ["packages/*"]`）下的两个已声明插件包与一个空目录：

| 包 | omni.global.toml 声明 | 组成 | 测试 |
| --- | --- | --- | --- |
| `plugin-english-improver` | `file:./packages/plugin-english-improver` | hooks（UserPromptSubmit）、commands、skills、src | `skills.test.mjs` + `prompt-policy.test.mjs` |
| `plugin-noesis` | `file:./packages/plugin-noesis` | skills ×3、agents 目录见下 | `skills.test.mjs` |
| `plugin-monthly-report` | 未声明 | 空目录（`.codex-plugin/` + 空 `skills/`），未被 git 跟踪 | 无 |

`plugin-noesis` 的 `package.json#files` 声明了 `agents/`，但包内实际不存在 `agents/` 目录；Omni 发现阶段（`discoverPlugin`）按“目录存在才收集”处理，安装时仅创建空 `agents` 目标目录。

两个包的 `package.json` 均带 `omni` 字段（`type: "plugin"`、`capabilities`），`build` 为空操作，`test` 用 node 直接跑断言脚本。

## 边界与上下文

包内只放插件自身的运行资产（hook 脚本、command、skill 文档）；安装编排、marketplace 生成、目标端目录布局属于 [Omni 安装管线](../install/index.md)。根 `skills/` 的独立 Skill 不属于任何包（见 [独立 Skill 仓库](../skills/index.md)）。

## 设计地图

1. [english-improver 插件](english-improver.md) — 一条英文提示词的检查链路：入口判定 → 兜底取密钥 → MiniMax 调用 → 建议框渲染 → harness 适配输出。
2. [noesis 插件](noesis.md) — collect / digest / retrieval-reflex 三个知识工作流 Skill 的内容与来源。

## 横切关注点

- 两个包的 `package.json#files` 均含 `"skills/"`；该数组同时约束 npm 发布内容，但 Omni native 安装实际按目录约定（skills/agents/hooks/scripts）复制，不读取 `files`——`commands/` 与 `src/` 因此不进入安装产物。详见 [安装产物](../install/english-improver-install.md)。
- 测试在仓库根用 `npm run --workspaces test` 执行；无 CI，验证依赖本地运行。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- `files` 数组声明与 Omni 实际复制范围不一致（`files` 含 `commands/`、`src/`，但 Omni 不复制它们；`files` 的语义边界未被任何规格确认）。
- `plugin-monthly-report` 空目录：要么补全、要么删除，现状既不安装也不跟踪。
