---
doc_type: "architecture"
id: "ARCH-HARNESSPLUGIN-packages-english-improver"
title: "english-improver 插件"
project: "HARNESSPLUGIN"
architecture_path: "packages/english-improver"
parent: "ARCH-HARNESSPLUGIN-packages"
page_kind: "topic"
status: "draft"
created: "2026-11-30"
updated: "2026-11-30"
associated_specs: []
---

# english-improver 插件

> 一个 Claude Code / Codex 插件：用户提交英文提示词时，后台调 MiniMax 给出语法建议。

## 当前状态

包 `@in404/plugin-english-improver`（v0.1.0）。运行入口是 `hooks/hooks.json` 注册的 `UserPromptSubmit` hook：Claude Code 每次用户提交提示词时执行 `bun "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/check-english.ts"`（timeout 15s），stdin 收到 `{"user_prompt": ...}` JSON。本机已实际运行，日志在包根 `check-english.log`（marketplace 副本侧，见 [安装产物](../install/english-improver-install.md)）。

## 边界与上下文

```
UserPromptSubmit
  └─ check-english.ts        主流程：判定、取密钥、调 API、渲染、输出
       ├─ prompt-policy.mjs  判定与 harness 适配（isMainlyEnglish / detectHarness / formatHookOutput）
       ├─ ../../skills/english-improver/SKILL.md   运行时读取，作为 system prompt（去 frontmatter）
       └─ MiniMax API  https://api.minimaxi.com/v1/chat/completions  model MiniMax-M2.7-highspeed
```

`src/utils.ts` 是旧版路径的同类实现（`../skills` 基准），当前无调用方，属遗留代码。

`commands/en-improver.md`（slash command）引用同一 SKILL.md；该目录不进入 Omni 安装产物。

### 判定（`prompt-policy.mjs#isMainlyEnglish`）

拉丁字母占比 ≥ 0.65 才判定为英文；slash 命令（`/` 开头）、代码特征（`CODE_KEYWORDS` 命中）直接跳过。判定不过则 hook 静默退出，不产生任何输出。

### 密钥获取（`check-english.ts#loadAuthFromShellRc`）

`MINI_AUTH_TOKEN` 优先取进程环境；缺失时在子 shell 里 `source ~/.bash_profile` 再 `printf` 读取（timeout 5s，`/bin/sh` 外壳）。这是对 GUI 启动 Claude Code（进程树不继承交互 shell 的 rc 导出）的兜底；token 从不落盘到本仓库任何文件，日志仅记录 `skip_no_env` 标记。

### 建议渲染（`check-english.ts#formatSuggestion`）

模型返回带 `<thinking>` 类推理前缀与 markdown fence 的 JSON；渲染链路：`stripReasoningPreamble`（去推理块）→ `extractJsonObject`（首个平衡 `{...}` 切片，字符串转义感知）→ 解析 `{original, corrected_versions, explanation}` → 60 列 ANSI 建议框（CJK 宽度按 2 计）。`shouldSuppressSuggestion` 在"无修正"（`corrected_versions` 为空或全部与原文同句）时返回空串，不显示框。

### Harness 适配（`prompt-policy.mjs#formatHookOutput` / `detectHarness`）

Claude Code：输出 `{"systemMessage": <框>}`；Codex（经 `ENGLISH_IMPROVER_HARNESS` / `PLUGIN_ROOT` 环境探测）：输出 `hookSpecificOutput.additionalContext`。`check-english.ts` 在 `main` 里组装最终 stdout。

### 失败路径

- 无密钥 → `skip_no_env` 日志，hook 静默退出（不打断用户会话）。
- API 非 2xx → `api_error` 日志，静默退出。
- JSON 解析失败 → `check-english-parse-error` 日志（含截断预览），返回清洗后的原文。
- stdin JSON 解析失败 → 直接退出。

所有日志写 `check-english.log`（`ENGLISH_IMPROVER_LOG_PATH` 可覆盖）。

## 横切关注点

- 密钥卫生见[根总览](../index.md#横切关注点)。
- SKILL.md 被两个消费方读取：hook 的 `getSkillPrompt`（system prompt）与 slash command（`en-improver`）；修改其 frontmatter 或位置会同时影响两者。

## 关联规格

当前无已登记的规格单元；`associated_specs` 为空。

## 演进与风险

- `src/utils.ts` 与 hook 内实现重复且路径基准不同，属待清理遗留（见[根总览](../index.md#演进与风险)）。
- 模型名与 API 基址硬编码在 `check-english.ts`；更换后端需改源码。
- `check-english.log` 被 git 跟踪且随包分发路径写入，日志增长会污染仓库。
