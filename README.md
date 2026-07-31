# Apple Productivity

[English](README.md) | [简体中文](README_zh-CN.md)

Apple Productivity is a Codex plugin for coordinating Apple Calendar, Reminders, and Notes through native macOS integrations.

## What it does

- Reviews calendars and incomplete reminders together.
- Creates, updates, and organizes Apple Calendar events and Reminders.
- Searches, creates, and updates Apple Notes.
- Supports meeting preparation, follow-up, daily reviews, and note-to-task workflows.
- Applies read-before-write checks and macOS privacy safeguards.

## Requirements

- macOS
- Node.js with `npx`
- Calendar, Reminders, and Notes permissions when requested by macOS

The plugin pins these MCP servers:

- `mcp-server-apple-events@1.4.0`
- `apple-notes-mcp@2.5.12`

## Package layout

```text
.codex-plugin/plugin.json
.mcp.json
skills/apple-productivity/
```

Download the versioned ZIP from GitHub Releases and extract it as a local Codex plugin source.

## Safety

The plugin reads an existing event, reminder, or note before changing it, checks for duplicates before creating items, and does not bypass macOS privacy controls. Destructive or broad changes require explicit confirmation.

## License

MIT
