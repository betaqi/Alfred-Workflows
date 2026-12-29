# Alfred Workflows

[中文](README.md) · [English](README.en.md)

Translate UI copy, name variables, launch projects, and convert development data in Alfred. Each workflow installs independently.

## Alfred 6 workflows

These three workflows require **Alfred 6 with Powerpack** and **Python 3.9+** at `/usr/bin/python3`. They use only the Python standard library. Download a package, double-click the `.alfredworkflow` file, and confirm the import in Alfred.

| Download | Version | Try it | Source |
| --- | --- | --- | --- |
| [AI Translation](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20Translation.alfredworkflow) | 3.1.2 | `t 接口超时` for a technical translation | [ai-translation](src/ai-translation/) |
| [AI generated var](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20generated%20var.alfredworkflow) | 2.1.2 | `var user_list` for local case conversion | [ai-variable](src/ai-variable/) |
| [Frontend Dev Toolkit](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Frontend%20Dev%20Toolkit.alfredworkflow) | 1.0.0 | `dev {"ok":true}` to format JSON | [frontend-toolkit](src/frontend-toolkit/) |

**Upgrading** — The translation keyword `tr` has changed to `t`, `tt`, and `td`. Naming still uses `var`. Check your model settings after upgrading. For Alfred 5, download the original packages from the [previous collection](https://github.com/betaqi/Alfred-Workflows/tree/6ead296b91fcf720a9ffe588e3891ce2e42bf440).

## Translation and variable naming

In Alfred's Workflows pane, choose each AI workflow and open **Configure Workflow**. Enter the full Chat Completions endpoint, model name, and your own API key. The endpoint typically ends in `/chat/completions`. The system prompt is optional. For naming, use a service that accepts the `thinking` request field.

- Use `t` for technical content, `tt` for conversation, and `td` for formal documents. The panel detects the translation direction between Chinese and English and the content type. It shows up to two distinct translations.
- `var 用户列表` suggests one name in up to three forms, such as `userList`, `UserList`, and `user_list`. Common English identifiers are converted locally without model credentials.
- In either panel, press `⌘E` to edit, `⌘↩` to submit, `↑` / `↓` to select, and `↩` to copy. Press `⌘` plus the row number to copy a result directly.

**Data handling** — Pressing Return on a keyword with an argument processes it immediately. Translation and model-assisted naming send your input and prompts to the provider you configure. Universal Actions prefill the AI panel and wait for `⌘↩` before submitting. Keep sensitive text out of requests and keep your local `prefs.plist` private.

## Frontend Dev Toolkit

| Entry | Action |
| --- | --- |
| `p dashboard` | Find a project by name or parent directory. Press `↩` for WebStorm or `⌘↩` for Ghostty |
| `dev` | Format JSON, encode or decode URLs and Base64 text, convert timestamps, or switch between HEX and RGB / RGBA locally |
| `gh vueuse` · `npm axios` | Search GitHub repositories or npm packages in your browser |
| `mdn fetch` · `vue watch` | Search MDN in Chinese or use Google to search the Chinese Vue documentation |

**Project roots** — By default, `p` scans two levels under `~/Desktop` and `~/Projects`. To replace these defaults, open **Configure Workflow → 项目根目录** and enter one absolute or `~/` path per line. Only the project launcher needs WebStorm or Ghostty installed in `/Applications`.

**Conversions** — Enter text on the left, choose an operation, and press `⌘↩` to convert. Press `⇧⌘C` to copy. Timestamps use 10-digit seconds or 13-digit milliseconds. Leave the input blank in time mode for the current timestamp. Invalid JSON reports a line and column.

## Selected text

Check or set your Selection Hotkey under **Features → Universal Actions**. Select text and press the hotkey to use the installed actions **AI 翻译** (translation), **变量命名** (naming), or **JSON 格式化** (formatting). You can also bind the separate translation hotkey. The three packages leave global hotkeys unassigned.

## Other workflows

| Download | Purpose |
| --- | --- |
| [IP Address](workflows/IP%20Address.alfredworkflow) | `ip` shows local and public IP addresses |
| [Open With Editors](workflows/Open%20With%20Editors.alfredworkflow) | Open files or folders with `code`, `idea`, `web`, `py`, or `cursor` |
| [TimeStamp Convert](workflows/TimeStamp%20Convert.alfredworkflow) | `ts` converts between timestamps and dates |
| [cd to Ghostty](workflows/cd%20to%20Ghostty.alfredworkflow) | `cd` opens Ghostty in a directory |
| [frontghostty](workflows/frontghostty.alfredworkflow) | Launch or focus Ghostty |

Get [Text Transformer](https://github.com/alfredapp/text-transformer-workflow) and [Mobile Web Tester](https://github.com/alfredapp/mobile-web-tester-workflow) from their upstream repositories.

## Build from source

Run these commands from the repository root. Tests run offline without API keys.

```sh
python3 -m unittest discover -s tests
python3 build.py
```

The [build script](build.py) rebuilds only the three Alfred 6 packages in [workflows/](workflows/). Both AI packages use [ai_common.py](src/ai_common.py), which the build places at `Results.alfredui/run` inside each archive. Build from source to keep your installed preferences out of releases.

## License

Original contributions follow the repository's MIT terms. Third-party workflows and assets retain their respective licenses.
