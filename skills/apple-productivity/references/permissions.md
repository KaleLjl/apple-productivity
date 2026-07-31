# macOS permissions

## Normal authorization

- Calendar: System Settings > Privacy & Security > Calendars. Reading requires Full Access.
- Reminders: System Settings > Privacy & Security > Reminders.
- Notes: allow Notes automation when macOS prompts. Some metadata and attachment features may require Full Disk Access; request it only when the feature actually needs it.

Applications appear in privacy settings only after making a valid permission request. If no Codex or helper entry appears, retry a read-only operation once before diagnosing the connector.

## Safe diagnostic sequence

1. Retry a list/read operation for the affected service.
2. Record whether the result is `not determined`, `denied`, `restricted`, or write-only.
3. Check whether the requesting application appears in the matching Privacy & Security pane.
4. Do not reset all Calendar or Reminders decisions; that would affect unrelated applications.
5. If `mcp-server-apple-events` uses an unregistered EventKitCLI and never displays a prompt, offer the bundled repair script.

## EventKit helper repair

Run only with explicit user authorization:

```bash
python3 scripts/repair_eventkit_permissions.py --apply
```

The script locates the newest cached `mcp-server-apple-events` package unless `--package-dir` is supplied. It backs up the original binary, rebuilds it with its privacy declarations, creates and signs a local app bundle, registers the bundle, installs a Launch Services wrapper, and resets only `com.mcp.apple-reminders.eventkitcli` permission records.

After repair, trigger a read-only Reminders call and a read-only Calendar call. Accept the two macOS prompts and verify both reads.
