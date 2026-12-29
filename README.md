# Alfred Workflows

[中文](README.md) · [English](README.en.md)

在 Alfred 里翻译界面文案、生成变量名、打开项目和处理开发数据。每个工作流都可以独立安装。

## Alfred 6 工作流

需要 **Alfred 6、Powerpack** 和 **Python 3.9+**。脚本使用 `/usr/bin/python3`，仅依赖标准库。下载后双击 `.alfredworkflow` 文件，在 Alfred 中确认导入。

| 下载 | 版本 | 试一试 | 源码 |
| --- | --- | --- | --- |
| [AI Translation](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20Translation.alfredworkflow) | 3.1.2 | `t 接口超时` 查看技术翻译 | [ai-translation](src/ai-translation/) |
| [AI generated var](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/AI%20generated%20var.alfredworkflow) | 2.1.2 | `var user_list` 在本地转换命名 | [ai-variable](src/ai-variable/) |
| [Frontend Dev Toolkit](https://github.com/betaqi/Alfred-Workflows/raw/refs/heads/main/workflows/Frontend%20Dev%20Toolkit.alfredworkflow) | 1.0.0 | `dev {"ok":true}` 格式化 JSON | [frontend-toolkit](src/frontend-toolkit/) |

**升级提示**　翻译关键词从 `tr` 改为 `t`、`tt` 和 `td`，命名仍用 `var`。升级后请核对各自的模型设置。使用 Alfred 5 时，请从[旧版目录](https://github.com/betaqi/Alfred-Workflows/tree/6ead296b91fcf720a9ffe588e3891ce2e42bf440)下载原版安装包。

## 翻译与变量命名

在 Alfred 的 Workflows 中选中对应工作流，打开 **Configure Workflow**。分别填写完整的 Chat Completions 接口地址、模型名称和自己的 API Key。接口地址通常以 `/chat/completions` 结尾。系统提示词可选。命名请求包含 `thinking` 字段，请选用支持该字段的服务。

- `t` 用于技术语境，`tt` 用于日常对话，`td` 用于正式文档。自动识别翻译方向和内容类型，最多展示两条不同译文。
- `var 用户列表` 生成一个英文名，最多显示 `userList`、`UserList`、`user_list` 三种写法。输入常见英文标识符可在本地转换，无需配置模型。
- 在面板中按 `⌘E` 编辑，`⌘↩` 提交，`↑` / `↓` 选取，`↩` 复制。也可按 `⌘` 加行号直接复制。

**数据流向**　使用关键词带上内容并按回车会直接处理输入。翻译和需要模型的命名会把输入及提示词发送到你配置的服务。通过选中文本操作进入 AI 面板时，只预填内容，按 `⌘↩` 才提交。请勿提交敏感文本或分享本机的 `prefs.plist`。

## 前端开发工具箱

| 入口 | 用法 |
| --- | --- |
| `p dashboard` | 按名称或上级目录筛选项目，`↩` 在 WebStorm 打开，`⌘↩` 在 Ghostty 打开 |
| `dev` | 本地处理 JSON、URL 编解码、Base64 文本编解码、时间戳和 HEX / RGB / RGBA 颜色转换 |
| `gh vueuse` · `npm axios` | 在浏览器里搜索 GitHub 仓库或 npm 软件包 |
| `mdn fetch` · `vue watch` | 搜索 MDN 中文文档，或通过 Google 限定搜索 Vue 中文官网 |

**项目目录**　默认在 `~/Desktop` 和 `~/Projects` 下查找两层。在 **Configure Workflow → 项目根目录** 中每行填写一个绝对路径或以 `~/` 开头的路径，替换默认范围。仅项目启动需要在 `/Applications` 下安装相应的 WebStorm 或 Ghostty。

**转换**　在左侧输入内容，选择操作，按 `⌘↩` 转换，按 `⇧⌘C` 复制。时间戳支持 10 位秒和 13 位毫秒，留空可取当前时间。格式化 JSON 时如有错误，面板会显示行列位置。

## 选中文本

在 **Features → Universal Actions** 中查看或设置 Selection Hotkey。选中文字后按该快捷键，选择已安装的操作「AI 翻译」「变量命名」或「JSON 格式化」。翻译工作流也提供可自行绑定的独立热键。安装包不预设全局快捷键。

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

[打包脚本](build.py) 只重建上面三个 Alfred 6 安装包，输出到 [workflows/](workflows/)。两个 AI 工作流共用 [ai_common.py](src/ai_common.py)，构建时写入各自的 `Results.alfredui/run`。请从源码构建，避免将本机设置打进安装包。

## 许可

本仓库原创内容沿用 MIT 许可。第三方工作流和资源遵循各自的许可。
