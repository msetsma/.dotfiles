# Step 9: replace the agents sync engine with mise

Part of the [migration plan](../migration-plan.md). Do not start before steps 0 to 8 are done.

Target state: `~/.dotfiles-agents` holds a `mise.toml`, one data file describing the servers, a template per client, the skill sources, the instruction sources, the Python gate, the Git hooks and the Claude mods marketplace. The Python sync engine is gone.

This step does not depend on the Dotter decision in step 5. It runs its own feature tests, below.

The engine is about 2,600 lines: `bin/agent_sync.py`, `bin/agentsync/`, `bin/agent_update.py`, `bin/agent_profile.py`, `bin/jsonc.py`. The gate (`bin/clean-python`, `bin/python_gate.py`, `bin/pygate/`, `githooks/`) is a separate tool and stays.

## What was tested

Three throwaway prototypes on Windows with mise 2026.12.11, against scratch files only. Nothing was run on the Mac or against a real client config.

Run and observed:

- A `merge = true` entry deep-merged objects into JSON, JSONC and TOML targets and kept hand-made entries and other keys. It kept a comment in a JSONC file, which `agent-sync` refuses to write.
- `template = "tera"` works together with `merge`. `read_toml()` loaded one server table, and two templates rendered it into a Claude JSON fragment and a Codex TOML fragment, filtered by tag and using shim paths from `[vars]`. One definition per server can therefore be kept. Relative paths worked. `config_root` was empty in that context.
- Arrays are replaced, not appended. A merged hook array deleted a hand-made hook in it.
- Merge never removes. A server dropped from the source stayed in the target, and so would a single key dropped from inside a server that remains.
- A `block` entry wrote a marked block into a Markdown file. With `comment = "<!--"` the marker lines have no closing `-->`.
- `[skills.<name>]` with a `path:` source needed `experimental = true`. `mise skills sync --dir` linked skills into a named folder, and also linked mise's built-in `mise` skill.

Read from help or docs, not run: per-skill `dirs`, GitHub skill sources, `[bootstrap.repos]`, `[bootstrap.macos.launchd.agents]`, `npm:` tools as MCP launchers.

## What the engine does today, and what replaces it

| Engine behaviour | Replacement | Open point |
|---|---|---|
| Renders each server into Claude Code, Claude Desktop and Codex | One `servers.toml` read by a template per client, applied as merge entries | The contract below must be reproduced |
| Replaces whole managed entries, removing stale keys, while keeping Codex `tools` approvals | Reconcile helper with an ownership record | Merge alone cannot do this |
| Tags, named excludes, client auto-detection, local overrides | Tag filtering in templates, values from the per-machine file | Auto-detection and arbitrary overrides have no direct equivalent |
| Rewrites served servers to `http` with an `Authorization` header for some clients | Template logic plus a secret source | How the token is supplied without printing it or committing it |
| Validates ports, collisions and the required token | A check task | Must exist before the engine is deleted |
| Writes the three LaunchAgents at mode 0600 and reloads them | `[bootstrap.macos.launchd.agents]` | Not tested. Mode, environment and reload behaviour to confirm on the Mac |
| Hooks, protecting hand-written groups | Merge entries that own each event array | Before overwriting, stop if the array holds an entry that is not ours |
| Instruction blocks | Block entries | Marker issue, and migrating existing blocks without leaving two |
| Skills, per client and per tag | `[skills]` with per-skill `dirs` | Existing links and real folders are left alone by `sync`, so ownership must be handed over explicitly |
| Skill packs, tracking added and removed skills | A GitHub `[skills]` source for the pack's folder, `mise skills upgrade` | Whether a folder source picks up skills added later |
| Claude Code plugins: options, ordering (`style` loads first), marketplace registration, uninstall | Merge entries plus a task | A merge keeps existing key order, so ordering needs the helper or a rewrite of the key |
| Vendor clones, pulls, build steps with retry, SSH URLs for identity | `[bootstrap.repos]` plus a build task | Not tested. Build retry marker and tag-pinned repos |
| Databricks: upstream tag discovery, dependency rewrite and `uv lock` | Its own task | Must be written |
| uv tool updates (apple-mailbox-mcp, entra-mcp) | `uv tool upgrade` in `update` | Ownership per step 4.3 |
| npm server version bumps | `npm:` tools in the global mise config, launched from shims | A project-level tool is invisible to a GUI client started elsewhere, so these belong in the global config |
| Re-sync after an update | The `update` task applies after upgrading | |
| Retirement list | Reconcile helper | |
| Unmanaged-items report | None | Dropped unless wanted |
| pi packages | None | Unused today |
| Antigravity skills, copied because it skips nested links | A copy entry per skill, tracked in the ownership record | Test real discovery in Antigravity, including mise's extra built-in skill |

Rendering contract to reproduce:

| Client | Behaviour |
|---|---|
| Claude Code | stdio or `http` types, and per-server extras such as Databricks `defer_loading` |
| Claude Desktop | Different config path per OS, an injected PATH on the Mac and none on Windows, stdio even for served servers |
| Codex | TOML tables, local servers only, existing tool approvals preserved |
| Windows | `cmd /c npx`, the uv shim, the notes vault path override |
| Mac | The `http` rewrite for selected clients, `Authorization` headers, LaunchAgent environment |

Environment references that the client resolves at launch must stay unresolved in the rendered output.

## Contracts to settle before building

- **Ownership record.** Merge cannot see what was removed once the definition is gone. The reconcile helper keeps a record of every entry, key, link and block it wrote, per target, and removes what is in the record but no longer in the source. Writes are atomic. An interrupted run is detected and finished on the next run. Deletion fixtures are mandatory.
- **Secrets.** Tokens come from Keychain or environment variables and are never in a tracked file. A rendered client config or plist may hold one when the client needs it there, written at mode 0600 outside Git. Nothing logs a rendered entry.
- **All clients, not three.** Claude Code, Claude Desktop and Codex get MCP servers. Antigravity and pi get skills and instructions. Antigravity skips nested links, so its skills are copied, not linked. The active skill pack (`catalog/skillpacks/pstack-t3.toml`) targets Antigravity from a named branch.
- **Private file.** Add `mise.local.toml` to the agents repo's `.gitignore` before it is first used.

## How to move it

The engine's entry point imports every module, and the updater shares the catalog. An empty catalog is not a no-op: the engine treats it as "remove everything of this kind". `serve.py:69-82` unloads and deletes plists that are not in the catalog, `skills.py:34-43` removes links, and `instructions.py:89-112` removes blocks. So:

1. Remove opencode first: its entry in `catalog/clients.toml`, `catalog/instructions/opencode-delegation.toml` and `.md`, `catalog/plugins/python-clean.toml` and `python-clean.ts`, the renderer branches in `bin/agentsync/` (`catalog.py:157`, `common.py:141`, `instructions.py:26`, `mcp.py:32,75,81`), the comment in `bin/clean-python`, the tests that name it, and the docs. Run the tests and a dry-run sync.
2. Add a per-kind switch to the old engine, covering the syncer, the updater and the service reconciler. With a kind switched off the engine neither writes nor removes anything of that kind. Test it.
3. Build the mise side beside the engine, one kind at a time.
4. For each kind, prove equivalence on fixtures, not live files: run the old renderer and the new one against the same empty, populated, drifted and partly removed inputs and compare parsed values. Apply twice and require the second run to change nothing.
5. Cut a kind over by switching it off in the engine and on in mise. Then run both implementations twice, including an update, and confirm neither touches what the other owns. Way back: flip the switch.
6. After every kind is cut over and both machines pass the baseline checks, delete the engine, its wrappers and its tests in one change. Move what is still needed out of `catalog/` first: skill folders, instruction sources and the private local files.
7. Replace the `Makefile` with mise tasks. The replacement update task must work before the `Makefile` goes. Have `update` in `~/.dotfiles` call it. Then `make` can leave Windows.
8. Rewrite `AGENTS.md` and the README for the new layout.

Order of kinds: skills, skill packs, instruction blocks, MCP servers, hooks, Claude Code plugins, vendor repos, LaunchAgents, version updates including Databricks, retirement. LaunchAgents and version updates read the MCP server definitions, so the shared source data stays in place until they have moved.

What is given up, knowingly: the unmanaged-items report and client auto-detection. pi package management is unused today.

Check after each kind: fixtures match, the live result matches the baseline in redacted form, a second apply changes nothing, and the servers, skills, hooks, plugin load order and jobs from the baseline still work on both machines. The gate tests still pass.
