# skjald roadmap

## 0.0.9 — Installation and testing

The current build adds a verified Blood installer, a standalone executable
test, a temporary demo site, a dashboard capture and contributor guidance.
GitHub Actions runs build and core checks on macOS ARM64 and Ubuntu x86-64.
The macOS job also exercises terminal graphics, Hugo and simulated publishing.

## 0.0.8 — Initial source release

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
| 0.1.0 alpha readiness | Verify Linux ARM64, test the full integration suite on Linux, review release files and confirm the security reporting channel before opening the repository. |
| Site-specific workflows | Hide disabled micropost actions. Support custom draft fields and test news sites that use a single article section. |
| Publishing accuracy | Compare local schedule predictions with Hugo for date overrides and cascades. Test recovery from interrupted writes and deployments. |
| Distribution | Provide checksummed builds for verified platforms and document upgrades, configuration compatibility and recovery. |

## Deferred

Unattended publishing is on hold. Any future scheduler must be disabled
by default and require explicit approval for each site. Test it with local
destinations and simulated services before considering live use.
