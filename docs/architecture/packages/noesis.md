---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-packages-noesis"
title: "noesis 插件"
project: "HARNESSPLUGIN"
architecture_path: "packages/noesis"
parent: "ARCH-HARNESSPLUGIN-packages"
page_kind: "topic"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# noesis 插件

> 三个纯文档型 Skill 组成的知识工作流插件，无运行时代码。

## 当前状态

包 `@in404/plugin-noesis`（v0.1.0），`omni.capabilities` 声明 `noesis-collect` / `noesis-digest` / `noesis-retrieval-reflex`。三个 Skill 均为"指令文档"形态（SKILL.md，无脚本）：

- `skills/collect` — 把外部文章收进 Noesis 知识库作为可复用源笔记。
- `skills/digest` — 把已收集的源笔记消化为结构化知识。
- `skills/retrieval-reflex` — 断言实体细节前先检索 Noesis 高价值页面；带 `.gbrain-source.json` 溯源元数据（gbrain 0.42.58.0，2026-07-11 copy 安装）。

`skills.test.mjs` 断言每个 skill 目录含 frontmatter 合法的 SKILL.md。

## 边界与上下文

三个 Skill 操作的目标知识库是 `~/Work/noesis`（另一个仓库）；本插件只提供操作指令，不包含数据。包内无 hooks、无 commands；`package.json#files` 声明的 `agents/` 目录实际不存在。

## 设计地图

本页为叶子专题页，无子级。

## 横切关注点

- `retrieval-reflex` 的 `.gbrain-source.json` 记录外部安装来源；升级该 Skill 时以溯源元数据为准，避免手改漂移。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- 无运行风险（无代码）；风险集中在 Skill 文档内容与 Noesis 仓库结构的同步，本页不覆盖其内容质量。
