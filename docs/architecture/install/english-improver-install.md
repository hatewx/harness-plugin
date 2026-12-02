---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-install-english-improver-install"
title: "english-improver 安装产物"
project: "HARNESSPLUGIN"
architecture_path: "install/english-improver-install"
parent: "ARCH-HARNESSPLUGIN-install"
page_kind: "topic"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# english-improver 安装产物

> 安装后 english-improver 在磁盘上的实际形态与多副本关系。

## 当前状态

本机 Claude Code 经 `~/.claude/settings.json#enabledPlugins` 启用 `english-improver@in404`（marketplace `in404`，directory source 指向 `~/.claude/plugins/marketplaces/in404`）。

`~/.claude/plugins/marketplaces/in404/plugins/english-improver/` 实测内容：

```
.claude-plugin/plugin.json   （Omni 生成的 manifest；hooks 字段显式声明）
hooks/hooks.json             （UserPromptSubmit → bun ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/check-english.ts）
hooks/scripts/check-english.ts
hooks/scripts/prompt-policy.mjs
skills/english-improver/SKILL.md
skills/english-improver/examples/common-errors.md
skills/english-improver/references/preposition-guide.md
agents/                      （空目录）
check-english.log            （hook 运行日志，随运行追加）
```

**源仓库有、副本里没有**：`commands/en-improver.md`、`src/utils.ts`、`README.md`、`LICENSE`、`package.json`、两个 `*.test.mjs`、`.claude-plugin/plugin.json`（源仓库自带的 manifest 被 Omni 生成的同名文件替代——native 模式重写 manifest 而非复制源 manifest）。

多副本分布：

| 层 | 路径 | 角色 |
| --- | --- | --- |
| 源 | `~/Work/code/harness-plugin/packages/plugin-english-improver/` | 编辑目标，git 跟踪 |
| marketplace 副本 | `~/.claude/plugins/marketplaces/in404/plugins/english-improver/` | Claude Code 实际加载运行的副本（hook 日志 `check-english.log` 写在这里） |
| cache | `~/.claude/plugins/cache/in404/english-improver/<version>/` | Claude Code 按版本缓存 |

## 边界与上下文

`check-english.log` 里出现的 marketplace 副本路径是判定"哪份代码在跑"的直接证据；`.spec`/文档都在源仓库，与运行副本无关。

## 设计地图

本页为叶子专题页，无子级。

## 横切关注点

- 修改源仓库 hook 代码后须重跑 Omni 安装（`--force`）才进入运行副本；直改 marketplace 副本会在下次安装时被覆盖。
- hook 写日志的 `pkgRoot` 探测（向上找 `package.json`）：marketplace 副本里没有 package.json，向上会落到 marketplace 目录层级——`ENGLISH_IMPROVER_LOG_PATH` 未设置时日志位置依赖该探测结果（当前实际落在副本根，即 `check-english.log` 所在处）。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- 源仓库自带的 `.claude-plugin/plugin.json`（description 详尽）与 Omni 生成的（description 固定 `Omni plugin: <name>`）语义重复；native 安装以生成版为准，源版本仅对 `--plugin-dir` 直加载有意义。
