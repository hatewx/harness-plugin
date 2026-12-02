---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-skills"
title: "独立 Skill 仓库"
project: "HARNESSPLUGIN"
architecture_path: "skills/index"
parent: "ARCH-HARNESSPLUGIN-root"
page_kind: "overview"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# 独立 Skill 仓库

> 仓库根 `skills/` 下的独立 Skill：不经插件包装、由 Skills CLI direct 安装、锁在 `skills-lock.json`。

## 当前状态

根 `skills/` 有 8 个独立 Skill（全部 git 跟踪）：

employee-offboarding、engineering-atlas、patent-disclosure-cn、personal-health-record、pf-writing、pinerouter-approval-fulfillment、rd-best-practice、write-rd-monthly-report。

其中 4 个在 `omni.global.toml#skills` 里以 `"."` 本地源声明并已全局安装：engineering-atlas、personal-health-record、pf-writing、rd-best-practice。其余 4 个（employee-offboarding、patent-disclosure-cn、pinerouter-approval-fulfillment、write-rd-monthly-report）在仓库里维护但当前不在全局安装清单中。

`skills-lock.json` v2 记录每个已安装 Skill 的 source（github/local/URL）、commit、`skillPath`、`computedHash`；本地源（`"."`）条目也有 hash，用于漂移检测。用户侧对该文件有未提交的手工调整（哈希随 Skill 内容变化刷新）。

## 边界与上下文

独立 Skill 与插件包内 Skill 的分发差异见 [插件自带 Skill 与独立 Skill](plugin-skills.md)。`.agents/skills/engineering-atlas/` 是 Codex 侧安装残留（仅 `.DS_Store`），非源内容。

## 设计地图

1. [插件自带 Skill 与独立 Skill](plugin-skills.md) — 两种通道的安装路径、锁与升级语义差异，以及当前的交叠。

## 横切关注点

- 独立 Skill 有锁（hash + commit），插件包内 Skill 无锁：插件版本（`package.json#version` 0.1.0）是唯一的版本语义，且尚未发布到任何 registry。
- `skills-lock.json` 哈希刷新属正常演进；其与 `omni.global.toml#skills` 的条目一致性靠人工核对。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- 4 个未列入全局清单的 Skill 是否应安装属使用决策，本页只记录现状。
