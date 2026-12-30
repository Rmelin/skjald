# Security policy

skjald is early software. Fixes target the current `main` branch. Older
tags do not have a separate maintenance or backport policy.

## Reporting a concern

Use **Security → Report a vulnerability** on GitHub if available. If the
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
- Use existing credential managers or SSH agents. Avoid secrets in command
  arguments and site settings.
- Review the active site, content diff and destination before approval.
  A dry run may invoke local build tools. Keep an independent backup:
  a multi-file change or remote transfer can stop partway through.
