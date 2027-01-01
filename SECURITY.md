# Security policy

skjald is early software. Fixes target the current `main` branch. Older
tags do not have a separate maintenance or backport policy.

## Reporting a concern

During the private preview, contact the maintainer through the private
channel used to invite you. GitHub private vulnerability reporting is
unavailable on private repositories. Once public, use **Security → Report
a vulnerability** on GitHub if available. If the
button is missing, ask the maintainer for a private reporting channel
without disclosing the issue. Do not put sensitive details in public issues,
pull requests or workflow logs.

Include the version, platform, expected behavior, observed impact and a
minimal example using fictional data. Remove tokens, local paths, private
URLs, unpublished writing and identifying metadata from attachments.

## Safe use

- Open only trusted projects. Hugo, Git hooks, editors and deployment
  commands can execute code with your account's permissions.
- Keep your configuration directory private and outside version control.
  It can contain unpublished Markdown, backups, history and local paths.
  New settings, backups, sync and build directories use mode `0700`. New
  backups, receipts, settings, sync records and history files use `0600`.
  Existing directories and old backups keep their permissions. The startup
  warning checks common settings files and directories, not every old file.
  Inspect
  older installations with `ls -ld ~/.config/skjald ~/.config/skjald/config.json`.
  Only restrict a directory after checking it is dedicated to your own
  skjald settings, especially if you override `SKJALD_HOME`.
- Use existing credential managers or SSH agents. Avoid secrets in command
  arguments and site settings.
- Review the active site, content diff and destination before approval.
  Git commits may include private drafts under `content/`. A push can expose
  both these files and earlier commits. Skjald asks separately for Git and
  deployment approval before either operation begins.
  A dry run may invoke local build tools. Keep an independent backup:
  a multi-file change or remote transfer can stop partway through.
