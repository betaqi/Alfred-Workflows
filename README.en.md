# Alfred Workflows

[中文](README.md) · [English](README.en.md)

Launch projects, preview local services, convert data, compare JSON, translate UI copy, and name variables in Alfred. Each workflow installs independently.

[Downloads](#alfred-6-workflows) · [Keyboard shortcuts](#keyboard-shortcuts) · [Projects and conversions](#frontend-dev-toolkit) · [Ports and QR codes](#port-checker-ui) · [Compare changes](#simple-diff-ui) · [AI setup](#translation-and-variable-naming)

## Alfred 6 workflows

These workflows require **Alfred 6 with Powerpack** and **Python 3.9+** at `/usr/bin/python3`. They use the Python standard library and built-in macOS tools. Download a package, double-click the `.alfredworkflow` file, and confirm the import in Alfred.

| Download | Version | Try it | Source |
| --- | --- | --- | --- |
| [AI Translation](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20Translation.alfredworkflow) | 3.2.0 | `t 接口超时` for a technical translation | [ai-translation](src/ai-translation/) |
| [AI generated var](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20generated%20var.alfredworkflow) | 2.2.0 | `var user_list` for local case conversion | [ai-variable](src/ai-variable/) |
| [Frontend Dev Toolkit](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Frontend%20Dev%20Toolkit.alfredworkflow) | 1.1.0 | `p dashboard` to find projects or `dev #1677ff` to convert a color | [frontend-toolkit](src/frontend-toolkit/) |
| [Port Checker UI](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Port%20Checker%20UI.alfredworkflow) | 1.1.0.2 | `port 5173` to find the process listening on that port | [port-checker](src/port-checker/) |
| [Simple Diff UI](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Simple%20Diff%20UI.alfredworkflow) | 2024.3.1 | `diff` to compare the last two clipboard entries | [simple-diff](src/simple-diff/) |

Port Checker UI and Simple Diff UI install separately from the originals. Disable duplicate entries if both versions use the same keywords.

**Upgrading** — The translation keyword `tr` has changed to `t`, `tt`, and `td`. Naming still uses `var`. The AI workflows now read API keys from the local login keychain. Before upgrading, follow the [AI setup instructions](#translation-and-variable-naming). For Alfred 5, download the original packages from the [previous collection](https://github.com/betaqi/Alfred-Workflows/tree/6ead296b91fcf720a9ffe588e3891ce2e42bf440).

## Keyboard shortcuts

Type a keyword in Alfred, select the workflow, and press `↩` to open its panel. These shortcuts work within the indicated panel. ⌘ means Command, ⌥ Option, ⇧ Shift, and ↩ Return.

| Panel | Shortcuts and actions |
| --- | --- |
| `p` projects and `port` ports | `↑` / `↓` select a row · `⌘R` refresh the list |
| `p` find and open | `⌘F` filter by project, directory, or port · `↩` open in WebStorm · `⌘↩` open in Ghostty |
| `p` browser preview | `⌥↩` preview from the list · `⌘B` preview from either the list or the search field |
| `port` open and copy | `↩` open in a browser · `⌘C` copy local URL · `⌘L` copy LAN URL. Copying closes the panel |
| `dev` input and conversion | `⇧↩` insert a line break · `⌘↩` rerun the selected conversion |
| `dev` copy | `↩` or `⇧⌘C` copy a valid result and close the panel |
| `diff` comparison | `↩` copy changes and close the panel when differences exist |
| `t` / `tt` / `td` translation and `var` naming | `⌘E` edit · `⌘↩` submit · `↑` / `↓` select a result · `↩` copy |
| Translation and naming | `⌘1` / `⌘2` copy by row number · `⌘3` copy the third naming result |

## Frontend Dev Toolkit

**Projects** — Type `p` for the full list, or filter with `p dashboard` or `p 5173`. Projects recently opened or previewed through this panel appear first. By default, the workflow searches up to three levels under `~/Desktop` and `~/Projects`. Replace these roots under **Configure Workflow → 项目根目录** using one absolute or `~/` path per line. Install WebStorm or Ghostty in `/Applications` to use its launch shortcut.

A project shows **运行中** (running) when one of your processes listens on a TCP port with its working directory inside the project. Browser previews use HTTP. If several ports match, pick one in the panel. The project launcher works independently of Port Checker UI.

**Local conversions** — Try `dev {"ok":true}` for formatted JSON or `dev #1677ff` for `rgb(22, 119, 255)`. The panel also detects RGB / RGBA, 10-digit seconds or 13-digit milliseconds, dates and times, and percent-encoded URLs. Choose a mode manually to encode or decode Base64 text or encode a URL. Leave time mode empty for the current timestamp.

**Web searches** — Use `gh vueuse` for GitHub repositories, `npm axios` for npm packages, `mdn fetch` for MDN in Chinese, and `vue watch` for a Google search of the Chinese Vue documentation.

## Port Checker UI

Use `port` to list visible TCP listeners and filter by port, project directory name, process name, or PID. To preview a service on your phone, choose **二维码** (QR code) and scan it on the same LAN. Codes are generated locally. The service must support HTTP and listen on an accessible LAN IPv4 address. For a service bound only to `localhost`, the panel explains the limitation and leaves your network settings unchanged.

**结束进程** (end process) lists all visible ports for the process before asking for confirmation. Confirming requests that the entire process exit, affecting every service it runs. This action is limited to processes you own.

## Simple Diff UI

Copy the old content, then the new content, and run `diff`. If both entries are JSON objects or arrays, the panel shows additions, deletions, and changes by field path. It ignores object key order and compares arrays by position. Plain text is compared line by line. This feature requires Alfred Clipboard History and writes both entries to the local workflow cache.

For a file comparison, select two files or two folders in Finder and choose **Path Diff** in Universal Actions.

## Translation and variable naming

Skip setup if you only use `var user_list` to convert English identifiers locally.

1. In Alfred, open **Workflows → Configure Workflow** for each AI workflow. Enter the full Chat Completions endpoint and model name. The endpoint typically ends in `/chat/completions`. The system prompt is optional. For naming, choose a service that accepts the `thinking` request field.
2. On each Mac, open [Keychain Access](https://support.apple.com/guide/keychain-access/kyca1083/mac) and select the **login** keychain. Add or update a password item using the name and account below. Enter your API key as the password. If you use the same key for both workflows, create both items.

| Workflow | Keychain item name | Account |
| --- | --- | --- |
| AI Translation | `com.user.aitranslate` | `modelKey` |
| AI generated var | `com.sunzsh.varname` | `modelKey` |

**Upgrading from an older version** — The workflows do not migrate or erase keys from previous settings. Save the keychain items before upgrading and review the old settings afterward. If an item is missing or access is denied, the panel displays a message and skips the request.

- Use `t` for technical content, `tt` for conversation, and `td` for formal documents. The panel detects the translation direction between Chinese and English and the content type. It shows up to two distinct translations.
- `var 用户列表` suggests one name in up to three forms, such as `userList`, `UserList`, and `user_list`.

**Data handling** — Pressing Return on a keyword with an argument processes it immediately. Translation and model-assisted naming send your input and prompts to the provider you configure. Universal Actions prefill the AI panel and wait for `⌘↩` before submitting. Keep sensitive text out of requests and keep your local `prefs.plist` private.

## Selected text

Check or set your Selection Hotkey under **Features → Universal Actions**. Select text and press the hotkey to use the installed actions **AI 翻译** (translation), **变量命名** (naming), **智能转换** (automatic conversion), or **JSON 格式化** (formatting). You can also bind the separate translation hotkey. The five packages leave global hotkeys unassigned.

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

The [build script](build.py) rebuilds only the five Alfred 6 packages in [workflows/](workflows/). Both AI packages use [ai_common.py](src/ai_common.py), which the build places at `Results.alfredui/run` inside each archive. The project launcher and Port Checker UI share port discovery and URL handling code. Build from source to keep your installed preferences out of releases.

## License

Original contributions follow the repository's MIT terms. Third-party workflows and assets retain their respective licenses.

- Port Checker UI adapts Stephen Millard’s [Port Checker 1.1.0](https://www.thoughtasylum.com/software/port-checker/). The 2026-12-30 revision uses Alfred UI, adds confirmation before quitting a process, URL copying, and offline QR codes, and removes the original updater. The [workflow description](src/port-checker/info.plist) retains the original terms.
- Simple Diff UI is an unofficial adaptation of Vítor Galvão’s [Simple Diff 2024.3](https://github.com/alfredapp/simple-diff-workflow) with a JSON comparison panel. The source and package include the [BSD-3-Clause license](src/simple-diff/LICENSE).
