# Alfred Workflows

[中文](README.md) · [English](README.en.md)

在 Alfred 里打开项目、预览本地服务、转换数据和对比 JSON，也可以翻译文案、生成变量名。每个工作流都可以独立安装。

[下载](#alfred-6-工作流) · [快捷键速查](#快捷键速查) · [项目与转换](#前端开发工具箱) · [端口与扫码](#port-checker-ui) · [差异对比](#simple-diff-ui) · [AI 设置](#翻译与变量命名)

## Alfred 6 工作流

需要 **Alfred 6、Powerpack** 和 **Python 3.9+**。使用 macOS 自带的工具与 `/usr/bin/python3`，无需安装第三方 Python 包。下载后双击 `.alfredworkflow` 文件，在 Alfred 中确认导入。

| 下载 | 版本 | 试一试 | 源码 |
| --- | --- | --- | --- |
| [AI Translation](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20Translation.alfredworkflow) | 3.2.0 | `t 接口超时` 查看技术翻译 | [ai-translation](src/ai-translation/) |
| [AI generated var](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20generated%20var.alfredworkflow) | 2.2.0 | `var user_list` 在本地转换命名 | [ai-variable](src/ai-variable/) |
| [Frontend Dev Toolkit](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Frontend%20Dev%20Toolkit.alfredworkflow) | 1.1.0 | `p dashboard` 找项目，`dev #1677ff` 转颜色 | [frontend-toolkit](src/frontend-toolkit/) |
| [Port Checker UI](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Port%20Checker%20UI.alfredworkflow) | 1.1.0.2 | `port 5173` 查看占用端口的进程 | [port-checker](src/port-checker/) |
| [Simple Diff UI](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Simple%20Diff%20UI.alfredworkflow) | 2024.3.1 | `diff` 对比最近两条剪贴板文本 | [simple-diff](src/simple-diff/) |

两个 UI 定制版使用独立标识。如果已装原版 Port Checker 或 Simple Diff，建议停用重复入口，避免关键词冲突。

**升级提示**　翻译关键词从 `tr` 改为 `t`、`tt` 和 `td`，命名仍用 `var`。新版 AI 工作流从本机登录钥匙串读取 API Key。旧版用户请先按 [AI 设置](#翻译与变量命名) 添加密钥。使用 Alfred 5 时，请从[旧版目录](https://github.com/betaqi/Alfred-Workflows/tree/6ead296b91fcf720a9ffe588e3891ce2e42bf440)下载原版安装包。

## 快捷键速查

在 Alfred 输入关键词，选中工作流后按 `↩` 进入面板。下表中的按键只在对应面板内生效。⌘ 是 Command，⌥ 是 Option，⇧ 是 Shift，↩ 是回车。

| 面板 | 快捷键与操作 |
| --- | --- |
| `p` 项目、`port` 端口 | `↑` / `↓` 选择上一项或下一项 · `⌘R` 刷新列表 |
| `p` 查找与打开 | `⌘F` 筛选项目、目录或端口 · `↩` 在 WebStorm 打开 · `⌘↩` 在 Ghostty 打开 |
| `p` 浏览器预览 | `⌥↩` 在列表中预览 · `⌘B` 在列表或搜索框中预览 |
| `port` 打开与复制 | `↩` 浏览器打开 · `⌘C` 复制本机地址 · `⌘L` 复制局域网地址。复制后关闭面板 |
| `dev` 输入与转换 | `⇧↩` 换行 · `⌘↩` 按当前选项重新转换 |
| `dev` 复制 | `↩` 或 `⇧⌘C` 复制有效结果并关闭面板 |
| `diff` 对比 | `↩` 有差异时复制差异并关闭面板 |
| `t` / `tt` / `td` 翻译、`var` 命名 | `⌘E` 编辑输入 · `⌘↩` 提交 · `↑` / `↓` 选取 · `↩` 复制 |
| 翻译、命名快速复制 | `⌘1` / `⌘2` 直接复制对应行 · `⌘3` 仅命名的第三行可用 |

## 前端开发工具箱

**项目启动**　输入 `p` 查看项目，或用 `p dashboard`、`p 5173` 直接筛选。最近通过面板打开或预览的项目排在前面。默认在 `~/Desktop` 和 `~/Projects` 下最多扫描三层。在 **Configure Workflow → 项目根目录** 中每行填写一个绝对路径或以 `~/` 开头的路径，即可替换默认范围。需要使用的 WebStorm 或 Ghostty 应装在 `/Applications` 下。

「运行中」表示当前用户有进程在项目目录或其子目录下监听 TCP 端口。浏览器预览使用 HTTP，项目有多个端口时可选择其中一个。此功能无需安装 Port Checker UI。

**本地转换**　输入 `dev {"ok":true}` 格式化 JSON，`dev #1677ff` 得到 `rgb(22, 119, 255)`。面板也能自动识别 RGB / RGBA、10 位秒或 13 位毫秒时间戳、日期时间和 URL 百分号编码。手动选择可进行 Base64 文本编解码或 URL 编码。时间戳模式下留空可取当前时间。

**快捷搜索**　`gh vueuse` 搜 GitHub 仓库，`npm axios` 搜 npm 包，`mdn fetch` 打开 MDN 中文搜索，`vue watch` 通过 Google 搜索 Vue 中文文档。

## Port Checker UI

`port` 列出本机可见的 TCP 监听端口，可按端口、项目目录名、进程名或 PID 筛选。选中服务后点 **二维码**，即可用同一局域网内的手机扫码。二维码在本机生成，服务须支持 HTTP 并监听可用的局域网 IPv4 地址。仅监听 `localhost` 时，面板会提示原因，不会修改网络设置。

**结束进程** 会先列出该进程使用的全部可见监听端口。确认后请求当前用户的整个进程退出，同一进程上的其他服务也会受影响。

## Simple Diff UI

先复制旧内容，再复制新内容，输入 `diff`。两段都是 JSON 对象或数组时，面板按字段路径标出新增、删除和修改。对象键的顺序不影响结果，数组按位置对比。普通文本按行对比。此功能需要启用 Alfred 剪贴板历史，两条文本会写入本机工作流缓存。

对比文件时，在访达选中两个文件或两个文件夹，打开通用操作并选择 **Path Diff**。

## 翻译与变量命名

仅用 `var user_list` 转换英文命名时，可跳过以下设置。

1. 在 Alfred 的 **Workflows → Configure Workflow** 中分别填写完整的 Chat Completions 接口地址和模型名称。接口地址通常以 `/chat/completions` 结尾。系统提示词可选。命名请求包含 `thinking` 字段，请选用支持该字段的服务。
2. 在每台 Mac 上打开[钥匙串访问](https://support.apple.com/zh-cn/guide/keychain-access/kyca1083/mac)，选择「登录」钥匙串。按下表新增或更新密码项目，密码填对应服务的 API Key。两个工作流共用同一密钥时，也要分别创建两项。

| 工作流 | 钥匙串项目名称 | 账户 |
| --- | --- | --- |
| AI Translation | `com.user.aitranslate` | `modelKey` |
| AI generated var | `com.sunzsh.varname` | `modelKey` |

**从旧版升级**　工作流不会自动迁移或清理旧设置中的密钥。请先确认钥匙串项目已保存，再升级并检查旧配置。若密钥缺失或访问被拒绝，面板会显示提示并停止请求。

- `t` 用于技术语境，`tt` 用于日常对话，`td` 用于正式文档。自动识别翻译方向和内容类型，最多展示两条不同译文。
- `var 用户列表` 生成一个英文名，最多显示 `userList`、`UserList`、`user_list` 三种写法。

**数据流向**　使用关键词带上内容并按回车会直接处理输入。翻译和需要模型的命名会把输入及提示词发送到你配置的服务。通过选中文本操作进入 AI 面板时，只预填内容，按 `⌘↩` 才提交。请勿提交敏感文本或分享本机的 `prefs.plist`。

## 选中文本

在 **Features → Universal Actions** 中查看或设置 Selection Hotkey。选中文字后按该快捷键，选择已安装的操作「AI 翻译」「变量命名」「智能转换」或「JSON 格式化」。翻译工作流也提供可自行绑定的独立热键。安装包不预设全局快捷键。

## 其他工作流

| 下载 | 用途 |
| --- | --- |
| [IP Address](workflows/IP%20Address.alfredworkflow) | `ip` 查看本机及公网 IP |
| [Open With Editors](workflows/Open%20With%20Editors.alfredworkflow) | 用 `code`、`idea`、`web`、`py` 或 `cursor` 打开文件或文件夹 |
| [TimeStamp Convert](workflows/TimeStamp%20Convert.alfredworkflow) | `ts` 时间戳与日期互转 |
| [cd to Ghostty](workflows/cd%20to%20Ghostty.alfredworkflow) | `cd` 在指定目录打开 Ghostty |
| [frontghostty](workflows/frontghostty.alfredworkflow) | 唤起或切换到 Ghostty |

另可从上游获取 [Text Transformer](https://github.com/alfredapp/text-transformer-workflow) 和 [Mobile Web Tester](https://github.com/alfredapp/mobile-web-tester-workflow)。

## 从源码构建

在仓库根目录运行以下命令。测试使用离线样例，无需 API Key。

```sh
python3 -m unittest discover -s tests
python3 build.py
```

[打包脚本](build.py) 只重建上面五个 Alfred 6 安装包，输出到 [workflows/](workflows/)。两个 AI 工作流共用 [ai_common.py](src/ai_common.py)，构建时写入各自的 `Results.alfredui/run`。项目面板和 Port Checker UI 共用端口检测和地址处理代码。请从源码构建，避免将本机设置打进安装包。

## 许可

本仓库原创内容沿用 MIT 许可。第三方工作流和资源遵循各自的许可。

- Port Checker UI 基于 Stephen Millard 的 [Port Checker 1.1.0](https://www.thoughtasylum.com/software/port-checker/) 修改。2026-12-30 改用 Alfred UI，增加退出确认、地址复制和离线二维码，移除原自动更新器。原声明保留在 [工作流说明](src/port-checker/info.plist) 中。
- Simple Diff UI 是基于 Vítor Galvão 的 [Simple Diff 2024.3](https://github.com/alfredapp/simple-diff-workflow) 制作的非官方版本，增加了 JSON 对比面板。源码和安装包保留 [BSD-3-Clause 许可证](src/simple-diff/LICENSE)。
