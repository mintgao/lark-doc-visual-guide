# Dependencies

## Principle

This skill should degrade gracefully. Missing Lark or rendering tools should change the workflow mode, not stop the task.

Do not bundle third-party binaries inside the skill zip. Instead, bundle detection scripts and instructions so the agent can identify what is missing and guide the user through installation or authorization.

## Preflight Command

From any workspace:

```bash
python3 <skill-dir>/scripts/check_environment.py
```

For machine-readable output:

```bash
python3 <skill-dir>/scripts/check_environment.py --json
```

## Modes

| Mode | Available tools | What the agent can do |
| --- | --- | --- |
| `full` | Python 3, `lark-cli`, Node.js, `npx`, PNG renderer | Read Lark docs, inspect embedded resources, and run local validation/render helpers. |
| `connected` | Python 3, `lark-cli` | Read Lark docs directly, then use static checks or available renderers. |
| `enhanced` | Python 3, Node.js, `npx` | Work from exported text/Markdown and run JS-based rendering/conversion helpers. |
| `basic` | Python 3 | Work from provided text/Markdown and run bundled SVG static checks. |
| `text-only` | None detected or script cannot run | Produce the guide plan/content only; state that local validation could not run. |

## Dependency Roles

| Dependency | Required? | Why it matters |
| --- | --- | --- |
| Python 3 | Strongly recommended | Runs `check_svg.py` and `check_environment.py`. |
| `lark-cli` | Required for direct Lark access | Reads Feishu/Lark docs, resolves embedded resources, and can update Lark targets when explicitly requested. |
| `resvg` | Recommended for PNG | Fast, deterministic high-quality SVG to PNG rendering. |
| `rsvg-convert` | Recommended alternative for PNG | High-quality SVG to PNG rendering from librsvg. |
| `inkscape` | Optional fallback for PNG | SVG to PNG rendering when dedicated lightweight renderers are unavailable. |
| Chrome / Edge | Last-resort PNG fallback | Used only through `render_svg_png.py` with timeout and process cleanup. |
| Node.js | Optional but useful | Supports JavaScript render/conversion tools. |
| `npx` | Optional but useful | Runs `@larksuite/whiteboard-cli` without bundling it into this skill. |

## Guidance When Missing

### Missing `lark-cli`

Tell the user:

```text
I can still build the guide from exported Markdown or pasted text. To read Feishu/Lark documents directly, install and configure lark-cli using your organization or agent platform's official lark-cli installation method, then run `lark-cli --version`.
```

After installation, setup usually requires:

```bash
lark-cli config init --new
lark-cli auth login --scope "<needed-scope>"
```

Use the local `lark-shared` skill when available for authentication details, split-flow login, permission errors, and scope handling.

### Missing Node.js or `npx`

Tell the user:

```text
I can still create SVG and run static checks. Install Node.js with npx if you want whiteboard-cli rendering or conversion helpers.
```

Common routes are the official Node.js installer, `nvm`, or an OS package manager. After installation, verify:

```bash
node -v
npx -v
```

### Missing PNG Renderer

PNG output is required for this skill. Prefer installing one of:

```bash
resvg --version
rsvg-convert --version
```

Common installation routes:
- macOS Homebrew: `brew install resvg` or `brew install librsvg`
- Linux package managers: install `resvg` or `librsvg2-bin`

If Chrome or Edge is available, `scripts/render_svg_png.py` can use it as a bounded fallback, but dedicated renderers are faster and less likely to leave background processes running.

### Missing Python 3

Tell the user:

```text
I can draft the guide content and structure, but I cannot run the bundled validation scripts until Python 3 is available.
```

After installation, verify:

```bash
python3 --version
```

## Authorization Versus Installation

`lark-cli` can be installed but not authorized for the document. Treat these separately:

- Installation problem: `lark-cli` command is missing or cannot report a version.
- Authorization problem: command exists, but Lark reads fail with permission, scope, login, or Keychain errors.

For authorization problems, do not ask the user to reinstall. Follow the Lark auth flow in `lark-shared` when available, or ask the user to authorize the required scope through their official Lark CLI setup.
