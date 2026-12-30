# skjald roadmap

## 0.0.8 — Current source release

This is the first source release. The earlier development milestones are
grouped here by feature. Build instructions and usage are in the [README](README.md).

| Area | Available now |
| --- | --- |
| Sites | CLI and terminal dashboard, site switching, search, diagnostics and per-site editor settings |
| Writing | Article and micropost drafts, Markdown and Obsidian imports, image conversion and media previews |
| Content safety | Sync comparisons, conflict review, warning repairs, backups and repair undo |
| Planning | Calendar, manual scheduling and expiry, monthly statistics and upcoming events |
| Publishing | Local Hugo preview and builds, optional Git steps, deployment review and history |

Scheduling edits Hugo metadata. A person still needs to rebuild and deploy
when a publication or expiry becomes due. See [known limits](docs/architecture.md#limits).

## Next priorities

These are proposed milestones. Their order may change as users report issues.

| Milestone | What to verify |
| --- | --- |
| Installation and testing | Automate clean builds and tests with the pinned Blood toolchain. Verify Linux ARM64 and x86-64 alongside macOS ARM64. |
| Site-specific workflows | Hide disabled micropost actions. Support custom draft fields and test news sites that use a single article section. |
| Publishing accuracy | Compare local schedule predictions with Hugo for date overrides and cascades. Test recovery from interrupted writes and deployments. |
| Distribution | Provide checksummed builds for verified platforms and document upgrades, configuration compatibility and recovery. |

## Deferred

Unattended publishing is on hold. Any future scheduler must be disabled
by default and require explicit approval for each site. Test it with local
destinations and simulated services before considering live use.
