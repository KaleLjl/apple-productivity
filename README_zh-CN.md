# Apple Productivity

[English](README.md) | [简体中文](README_zh-CN.md)

Apple Productivity 是一款 Codex 插件，通过 macOS 原生集成来协同管理 Apple 日历、提醒事项和备忘录。

## 功能

- 统一查看日历日程和未完成的提醒事项。
- 创建、更新和整理 Apple 日历日程及提醒事项。
- 搜索、创建和更新 Apple 备忘录。
- 支持会议准备与跟进、每日回顾，以及将备忘录内容转为待办事项等工作流。
- 执行修改前先读取现有内容，并遵循 macOS 隐私与权限保护机制。

## 使用要求

- macOS
- 已安装 Node.js，并可使用 `npx`
- 根据 macOS 提示，授予日历、提醒事项和备忘录的相应权限

本插件固定使用以下 MCP 服务器版本：

- `mcp-server-apple-events@1.4.0`
- `apple-notes-mcp@2.5.12`

## 目录结构

```text
.codex-plugin/plugin.json
.mcp.json
skills/apple-productivity/
```

请从 GitHub Releases 下载带版本号的 ZIP 文件，解压后将其作为 Codex 本地插件源使用。

## 安全机制

修改已有日程、提醒事项或备忘录前，插件会先读取原内容；创建项目前会检查是否存在重复内容，并且不会绕过 macOS 的隐私控制。删除、批量修改或其他影响范围较大的操作，需要用户明确确认。

## 许可证

MIT
