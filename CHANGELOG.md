# Changelog

## Unreleased

- Database addresses with a stand-in such as `user:password@`, or a container's default login such as `postgres:postgres@postgres`, are no longer reported.
- `history --allow` with a pattern that is not valid, such as `*@example.com`, says so and exits 2; before, it crashed with exit 1, which means "problems found".
- Finds a password written into a web, FTP or mail address, such as `https://user:password@host`.
- Finds the tokens that `.npmrc` files keep for a registry.
- `--ignore ./vendor` works like `--ignore vendor`; before, it ignored nothing.
- Redirected output on Windows no longer crashes on file names with letters outside its codepage.
- A file name that is not valid UTF-8 no longer stops `summary`.
- Cutting the output short, as with `| head`, no longer ends in an error.
- A page break (a form feed on its own line) is no longer reported or removed.
- Finds AWS secret access keys next to their usual setting name.
- A database URL whose password holds an `@` is reported; before, it was missed.
- A template such as `%(password)s` or `#{ENV[...]}` in a database URL is no longer reported.
- Finds Slack app tokens.
- Finds passwords in JDBC URLs.
- Finds Azure storage keys.
- Finds Stripe webhook secrets.
- Finds Microsoft Teams webhook URLs.
- Groq and Replicate API keys are found.
- Atlassian, Notion, Figma, New Relic and Square keys are found.
- Docker, RubyGems, GitLab runner, Netlify, Supabase and PlanetScale tokens are found.
- Google OAuth, Databricks, Pulumi and Doppler credentials are found.
- Postman API keys are reported.
- Linear API keys are reported.
- age secret keys are reported.
- HashiCorp Vault tokens are reported.
- Grafana service account tokens are reported.
- SendGrid, PyPI, Shopify, DigitalOcean, Hugging Face and Telegram tokens are reported.
- A password inside a database connection address is reported, also for driver forms such as `postgresql+psycopg2`, for `rediss` and `amqps`, and for Redis addresses with no user name.
- `secrets --history` finds keys that a commit added, even when a later one removed them.
- `--changed-since` includes edits that are not committed yet and new files. Before, it could report a clean result without looking at them.
- `check` and `fix` keep the tabs at the end of rows in `.tsv` and `.tab` files. They are empty columns, and `fix` used to delete them.
- The name and address on annotated tags are included in `history`.
- Addresses in `Signed-off-by` lines are included in `history`.
- Naming a folder that Git ignores, such as `dist`, checks it instead of reporting 0 files as clean.
- `--ignore vendor` leaves out the whole folder, not only a file of that name
- The example AWS key from Amazon's documentation is no longer reported
- `fix --ignore` leaves matching files alone.
- GitLab access tokens are found

## 0.4.0

- New GitHub Action: marks leaked keys and whitespace problems on pull requests
- `check` and `secrets` accept `--changed-since` and `--github`

## 0.3.1

- `fix` no longer rewrites patch files, and keeps CRLF in batch files and wherever
  Git is set to use it
- Old-style line endings (bare carriage returns) are fixed completely
- `secrets` now reads UTF-16 and Latin-1 files and files up to 50 MB, and knows
  more key formats
- Files that cannot be checked are named instead of silently skipped
- `summary` covers the whole repository when run from a subfolder

## 0.3.0

- New `history` command: finds public email addresses in commit authors, committers
  and co-authors, masked by default, with a `--mailmap` helper for rewriting

## 0.2.0

- One installable `atlas-tools` command
- Line numbers in every report, and `--json` output
- New `secrets` command that never prints the value it finds
- Skips Git-ignored and binary files
- Pre-commit hooks

### Changed

- `file-check` is now `check`, `clean-text` is now `fix`, `repo-summary` is now `summary`
- Tabs are no longer reported
