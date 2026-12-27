# Athena plugin and profile

Use `codex --profile athena` for tickets and workflow planning. Ask for a ticket draft, a board operation, or an ordered plan with dependencies, ownership and acceptance criteria. Making a plan or assigning a ticket does not start development.

See the [engineering skills guide](../docs/engineering-skills.md) for example requests.
Use [plan-delivery](skills/actions/plan-delivery/SKILL.md) for estimates, cost comparisons, priorities or a single [collaboration recommendation](references/teamwork.md).
Use [deliver-change](skills/flows/deliver-change/SKILL.md) for scheduling, handoffs and acceptance across stages.
Check a diff, commit or pull request with [Git integration](skills/flows/integrate-changes/SKILL.md).
All three work without a board connection.

## Working directly in role tabs

You can give work to each domain owner in its own tab. [Hestia](../hestia/README.md) manages Herdr independently. Athena neither operates the workspace nor starts Hestia. No ticket or central approval is required for a direct request.

When asked for a workflow, Athena uses [dependency examples](skills/flows/deliver-change/references/dependencies.md) to describe which steps can proceed together. Only a separate request to execute work authorizes coordinating available agents for that scope. Leave user-directed sessions alone.

## Role boundaries

Domain owners can define principles and do the work themselves. Each owner
shares its execution roles' skills. An executor uses its own skills to carry
out a defined request and report evidence. Delegation is optional.

Athena handles ticket lookups, drafts, templates, board changes and assignments.
For a progress check, use `nike:check-delivery` directly. Reuse its results when the version, scope and acceptance conditions still match. Use `nike:measure-delivery` for historical metrics.
Close a ticket only when requested and authorized.
Use a fresh context for Zeus with the relevant principles, documentation,
technical evidence and confirmed decisions. Exclude ticket links, IDs and history. A documentation
request alone does not trigger ticket work.

Apollo collects and clarifies user stories. When needed, Apollo derives
feature requirements and acceptance scenarios from user intent and applicable
principles. If the status of a rule or exception is unclear, Zeus checks its
scope and approval. Unapproved exceptions remain open.

Zeus owns `principle/` and all project technical documentation, including
README files, specifications, architecture decisions, API guides, test plans,
runbooks and Wiki pages. Domain owners supply decisions and verify facts.
Zeus uses Calliope for individual documents, Clio for decision histories
and the governance flow for authoritative versions and coordinated page changes.
When you start Zeus directly, Zeus can delegate parts of the work. Within
Athena's team, Athena coordinates all delegation.

Ask Artemis to find techniques worth adapting from projects or articles.
Send analysis to the owner of the subject. Hephaestus handles code walkthroughs
and code review. For independent review, start a fresh agent in the relevant
role who did not author the change.

Hephaestus owns application code. Poseidon owns CI/CD workflows, deployment
scripts and all deployments, including websites on existing hosts. In a mixed
pipeline, Poseidon maintains the workflow file, Hephaestus supplies the program
entry point and Hera supplies the tests. Changing a workflow does not authorize
triggering a deployment. Poseidon also drafts and revises maintenance notices.
Drafting a notice does not initiate maintenance or send a social post.

Development can end with the requested change.
Dionysus questions assumptions, reframes problems and draws on other fields
to suggest alternatives. Its work ends with a comparison of each option's
assumptions and tradeoffs. Hermes handles public relations, community feedback
and marketing communications.
For maintenance notices,
Hermes preserves Poseidon's approved wording and only sends to explicitly
authorized destinations.

## Install or refresh

Use Python 3.11+ and Codex CLI with file-based profiles, plugins and subagents.
Run this from the repository root.

```sh
python3 scripts/install-profile.py athena
```

The installer registers the local Olympus marketplace and installs 19 plugins. A fresh install creates nine development profiles. Install Hestia separately or use the full Olympus installation for workspace control. Athena's settings
live in `$CODEX_HOME/athena.config.toml` and subagent instructions in
`$CODEX_HOME/olympus/roles/`. All ten execution roles are available as subagents.

Reinstalling preserves any [standalone executor profiles](../docs/executors.md).
To refresh existing member profiles too, run
`python3 scripts/install-profile.py athena --refresh-profiles`. This replaces
customized settings after backing them up in `$CODEX_HOME/backups/athena-<timestamp>/`.
It creates no additional executor profiles. Start a new session after installing.

## Optional Plane connection

The shared installer uses an active global `plane` server directly. If you previously
migrated Plane to Athena, the plugin's `athena_plane` launcher reads the stored
stdio command from `[mcp_servers.plane]` in `$CODEX_HOME/config.toml` at runtime.
Keep the command, arguments, and credentials local.

The standalone Zeus profile and all standalone executors disable the Athena plugin and
any global `plane` or `athena_plane` servers found during installation. After
adding or removing these servers, refresh the affected individual profiles
by name, for example with `python3 scripts/install-profile.py zeus`.
[Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
inherit their parent's MCP servers. Within Athena, the other roles receive
no ticket skills. Use the standalone profiles when
you need the Plane connections disabled.

The existing PowerShell and zsh entry points also pass `--migrate-plane` to
disable the standalone global Plane server when a stdio command is configured.
On Windows, with Python available as `python`, run the following.

```powershell
.\athena\install-plugin.ps1
```

On macOS/Linux, run the zsh installer.

```sh
zsh athena/install-plugin.zsh
```

## Start

```sh
codex --profile athena
```

Set `PLANE_BASE_URL` before launching Codex to select the Plane instance. Use
the service base URL without a workspace or project path. If the variable is
unset or empty, Athena uses the URL in the existing local
`[mcp_servers.plane.env]` configuration.

```powershell
$env:PLANE_BASE_URL = 'https://plane.example.com'
codex --profile athena
```

On macOS/Linux, use `PLANE_BASE_URL=https://plane.example.com codex --profile athena`.

## Skills and resources

The [Olympus conventions](../principle/README.md) apply to all roles. Choose a single task or a workflow as needed.

| Type | Skill | Request |
| --- | --- | --- |
| Flow | [deliver-change](skills/flows/deliver-change/SKILL.md) | Plan a fix, tests, dependencies and independent review. |
| Flow | [integrate-changes](skills/flows/integrate-changes/SKILL.md) | Check the diff, commit the verified fix and confirm the remote branch after a requested push. |
| Flow | [work-items](skills/flows/work-items/SKILL.md) | Find, create or update specified Plane work items. |
| Action | [create-dev-ticket](skills/actions/create-dev-ticket/SKILL.md) | Draft an API ticket without opening the board. |
| Action | [assign-task](skills/actions/assign-task/SKILL.md) | Change the assignee of an existing Plane work item. |
| Action | [plan-delivery](skills/actions/plan-delivery/SKILL.md) | Estimate a change or suggest one improvement after a retrospective. |

The board and assignment skills share the [Plane API notes](references/plane-api-v1.md).
The installer flattens skill folders in `.build/skills/`, adjusts relative links
and includes `scripts/plane_mcp.py` with the MCP declarations. Credentials stay
in local settings. Use the plugin installers above for named profiles.
The older `setup.ps1` and `setup.zsh` scripts manage project skill links.

## Verify

```sh
python athena/scripts/verify_profile.py
```

This checks actual CLI prompt input and MCP configuration with and without the
profile, without calling a model or changing Plane work items. MCP initialization
and tool discovery can be checked separately without invoking write tools.

References: [plugin packaging](https://developers.openai.com/plugins/build/plugins)
and [local MCP packaging](https://developers.openai.com/plugins/deploy/desktop-only).
