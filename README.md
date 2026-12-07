# cbx-plugins

Migration plugins by CobuildX: five framework-to-React plugins, one cloud migration plugin (GCP to AWS), and a cryptography audit plugin.

| Plugin | Description |
|---|---|
| [ember-to-react](ember-to-react) | Migrate Ember.js apps to React — full rewrites or incremental strangler-fig migrations of any size. |
| [angular-to-react](angular-to-react) | Migrate Angular (2+) and AngularJS (1.x) apps to React — full rewrites or incremental strangler-fig migrations of any size, including hybrid ngUpgrade apps. |
| [backbone-to-react](backbone-to-react) | Migrate Backbone.js apps to React — full rewrites or incremental strangler-fig migrations of any size. |
| [jquery-to-react](jquery-to-react) | Migrate jQuery apps and pages to React — full rewrites or incremental strangler-fig migrations of any size, including jQuery plugins and jQuery UI. |
| [vanillajs-to-react](vanillajs-to-react) | Migrate vanilla JavaScript apps and pages to React — full rewrites or incremental strangler-fig migrations of any size, from script-tag pages to ES-module apps. |
| [gcp-to-aws](gcp-to-aws) | Migrate Google Cloud (GCP) workloads to AWS — compute, GKE, serverless, big data, and storage — from single snippets to full phased migrations. |
| [algorithm-audit](algorithm-audit) | Find every cryptographic algorithm in a codebase, report each as GOOD or BAD against NIST IR 8547, CNSA 2.0 and the December 2026 NSA/CISA warning, and plan the move to post-quantum and modern algorithms. |

## License

These plugins are MIT-licensed open source. They need no account or sign-up, collect no data, and make no calls to CobuildX servers.

## Install in Claude Code

```
/plugin marketplace add cobuild-tech/cbx-plugins
/plugin install ember-to-react@cbx-plugins
/plugin install angular-to-react@cbx-plugins
/plugin install backbone-to-react@cbx-plugins
/plugin install jquery-to-react@cbx-plugins
/plugin install vanillajs-to-react@cbx-plugins
/plugin install gcp-to-aws@cbx-plugins
/plugin install algorithm-audit@cbx-plugins
```

## Install in VS Code (GitHub Copilot)

Add to your VS Code user settings, reload the window, then search `@agentPlugins` in the Extensions view:

```json
"chat.plugins.enabled": true,
"chat.plugins.marketplaces": ["cobuild-tech/cbx-plugins"]
```

## Install in GitHub Copilot CLI

```
copilot plugin marketplace add cobuild-tech/cbx-plugins
copilot plugin install ember-to-react@cbx-plugins
copilot plugin install angular-to-react@cbx-plugins
copilot plugin install backbone-to-react@cbx-plugins
copilot plugin install jquery-to-react@cbx-plugins
copilot plugin install vanillajs-to-react@cbx-plugins
copilot plugin install gcp-to-aws@cbx-plugins
copilot plugin install algorithm-audit@cbx-plugins
```

## Install in Codex

```
codex plugin marketplace add cobuild-tech/cbx-plugins
codex plugin add ember-to-react@cbx-plugins
codex plugin add angular-to-react@cbx-plugins
codex plugin add backbone-to-react@cbx-plugins
codex plugin add jquery-to-react@cbx-plugins
codex plugin add vanillajs-to-react@cbx-plugins
codex plugin add gcp-to-aws@cbx-plugins
codex plugin add algorithm-audit@cbx-plugins
```

Codex loads the migration skill. It does not run the bundled agents or the `/plan` command; the skill tells Codex to follow the agent instructions itself. For current React docs, add Context7 once:

```
codex mcp add context7 --url https://mcp.context7.com/mcp
```

For `gcp-to-aws`, add the AWS Knowledge server instead (or as well):

```
codex mcp add aws-knowledge --url https://knowledge-mcp.global.api.aws
```

## Install in Cursor

Copy each plugin into Cursor's local plugins folder, then restart Cursor:

```
git clone https://github.com/cobuild-tech/cbx-plugins /tmp/cbx-plugins
mkdir -p ~/.cursor/plugins/local
for p in ember angular backbone jquery vanillajs; do
  rsync -a --delete --exclude .claude-plugin --exclude .codex-plugin --exclude .mcp.json \
    /tmp/cbx-plugins/$p-to-react/ ~/.cursor/plugins/local/$p-to-react/
done
rsync -a --delete --exclude .claude-plugin --exclude .codex-plugin --exclude .mcp.json \
  /tmp/cbx-plugins/gcp-to-aws/ ~/.cursor/plugins/local/gcp-to-aws/
rsync -a --delete --exclude .claude-plugin --exclude .codex-plugin \
  /tmp/cbx-plugins/algorithm-audit/ ~/.cursor/plugins/local/algorithm-audit/
```

## Repository layout

```
cbx-plugins/
├── .claude-plugin/marketplace.json   Claude Code / Copilot
├── .cursor-plugin/marketplace.json   Cursor
├── .agents/plugins/marketplace.json  Codex
├── shared/                      single source of truth, never shipped directly
│   ├── methodology/             strategies, validation, .migration/ state format
│   └── react/                   React target guidance shared by every plugin
├── scripts/
│   ├── sync-shared.sh           copies shared/ into each plugin (--check to verify)
│   └── check-references.sh      every reference file must be routed from SKILL.md
└── <framework>-to-react/
    ├── .claude-plugin/plugin.json
    ├── .mcp.json                Context7
    ├── agents/                  <framework>-inventory, <framework>-parity-reviewer
    ├── commands/plan.md
    └── skills/cobuildx-ai-<framework>-to-react-migration/
        ├── SKILL.md             workflow and routing table
        └── references/
            ├── mappings.md
            ├── <framework>/       framework-specific, one file per topic
            ├── react/           generated from shared/react
            └── methodology/     generated from shared/methodology

gcp-to-aws/                      same plugin shape; its references are its own
├── agents/                      gcp-inventory, aws-parity-reviewer
├── .mcp.json                    AWS Knowledge MCP
└── skills/cobuildx-ai-gcp-to-aws-migration/references/
    ├── mappings.md, compute.md, serverless.md, big-data.md, big-data-sql.md, storage.md
    ├── iam-identity.md, networking.md, cost-limits.md
    └── methodology/             phases, state format, validation, cutover (not synced from shared/)

algorithm-audit/                    audit-and-plan plugin; its references are its own
├── agents/                      algorithm-inventory (read-only sweep)
├── commands/audit.md            writes ALGORITHM-AUDIT.md + algorithm-audit.json
└── skills/cobuildx-ai-algorithm-audit/references/
    └── classification.md, detection-patterns.md, replacements.md, report-format.md, migration-plan.md
```

Edit `shared/`, never the generated copies, then run `scripts/sync-shared.sh` and commit the result. CI fails if the copies drift or a reference is never routed.

## Changelog

**algorithm-audit 1.0.0**

- New plugin. Inventories every cryptographic algorithm in a repo, rates each GOOD or BAD (Critical / High quantum-vulnerable / Medium) with sources (NIST IR 8547, CNSA 2.0, SP 800-131A, SP 800-63B, the 2 Dec 2026 NSA/CISA/ONCD advisory), and writes a wave-by-wave replacement plan. Changes no code.

**gcp-to-aws 1.2.0; angular, ember, backbone-to-react 2.3.0; vanillajs-to-react 1.3.0**

- gcp-to-aws: new checklist items and references for delays over 15 minutes (Cloud Tasks `schedule_time`, `dispatch_deadline`, `retry_config`), S3 event keys arriving URL-encoded, overwrite triggers, async Lambda retries, the 10-attribute limit and size limits on SNS/SQS, SQS's 4-day default retention, and Sunday-start weeks and weekday numbering in BigQuery SQL.
- angular-to-react: the AngularJS `currency` filter is not a drop-in for `Intl.NumberFormat` (uses `$locale`, returns `''` for null and non-numeric input); reproduce it and test it.
- ember-to-react: the bridge's service or store clears its own timers and subscribers in `willDestroy`, not just the React root.
- vanillajs-to-react: assign `window` bridges when the module loads, not in `useEffect`, and queue calls made before React mounts.
- backbone-to-react: carry over every re-render and re-sort trigger the old view declares (`modelEvents`, `viewComparator`, `viewFilter`).
- Evals: three arms (without / one-line prompt / with), Copilot CLI runner, deterministic vetoes, held-out cases, every run published. See [evals/README.md](evals/README.md).

