---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-skills-plugin-skills"
title: "插件自带 Skill 与独立 Skill"
project: "HARNESSPLUGIN"
architecture_path: "skills/plugin-skills"
parent: "ARCH-HARNESSPLUGIN-skills"
page_kind: "topic"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# 插件自带 Skill 与独立 Skill

> 同一个仓库里，Skill 走两条分发通道；本页对比两者并记录现状交叠。

## 当前状态

| 维度 | 插件自带 Skill | 独立 Skill |
| --- | --- | --- |
| 位置 | `packages/<plugin>/skills/<skill>/` | 根 `skills/<skill>/` |
| 安装方式 | 随插件经 Omni native 安装，作为插件树一部分复制 | Skills CLI direct 安装（`omni.global.toml#skills` 声明） |
| 版本语义 | 跟随 `package.json#version`（当前 0.1.0，未发布） | `skills-lock.json` v2 锁 commit + computedHash |
| 升级路径 | 重跑 Omni 安装（`--force`） | Skills CLI 按 source 重新解析并刷新锁 |
| 运行副本 | `~/.claude/plugins/marketplaces/<m>/plugins/<p>/skills/` | 用户级 skills 目录 |

**现状交叠**：`plugin-english-improver/skills/english-improver` 与 `plugin-noesis/skills/*` 走插件通道；根 `skills/` 8 个走独立通道，两者当前无同名冲突。但 english-improver 的插件 Skill 同时承担**运行时资产**角色——hook 的 `getSkillPrompt` 从安装副本里读它作 system prompt（见 [english-improver 插件](../packages/english-improver.md)），它不只是给用户调用的 skill 文档。

`plugin-monthly-report/skills/write-rd-monthly-report`（空）与根 `skills/write-rd-monthly-report`（实内容）同名，是历史迁移残留：该能力已迁往独立通道，空包壳未删。

## 边界与上下文

本页只讨论分发结构；Skill 内容本身的设计不属于 Architecture 范围。

## 设计地图

本页为叶子专题页，无子级。

## 横切关注点

- english-improver 的 SKILL.md 是"双消费方"文件（hook system prompt + skill 调用），移出插件包会破坏 `getSkillPrompt` 的相对路径读取——这是讨论"插件不装 skills"时必须一并处理的结构约束。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- **仓库级治理文档与安装产物的边界**：`docs/`（架构树）与 `.spec/`（规格控制面）位于仓库根，三套分发机制（npm `files` 白名单、Omni 目录约定复制、Skills CLI 单 skill 目录复制）的复制起点均不包含它们，因此现状不泄漏。但该边界是结构性的隐式结果，无规格守护；是否将其契约化（安装产物只含运行资产）尚待负责人确认。
- noesis 三个 Skill 的独立通道迁移**不**是当前决策；此前讨论中按误读方向给出过迁移推荐，已作废。
