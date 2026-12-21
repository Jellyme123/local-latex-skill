# Local LaTeX Skill

[![Windows and Linux](https://github.com/Jellyme123/local-latex-skill/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Jellyme123/local-latex-skill/actions/workflows/ci.yml)

Compile LaTeX locally, retry common errors and review rendered PDF pages in Claude Code or Codex.

用一句话让本地 Agent 编译论文、尝试纠错并检查排版。脚本保留原稿，生成 PDF、编译记录、逐页 PNG 和可离线浏览的 HTML 报告。

## 一键安装

准备 Python 3.10+ 和 pip。首次运行需要联网。在仓库根目录执行 `python3 install.py` 即可。也可以从克隆开始：

```sh
git clone https://github.com/Jellyme123/local-latex-skill.git
cd local-latex-skill
python3 install.py
```

Windows 可用 `py -3` 替换 `python3`。默认安装到 `~/.claude/skills/local-latex` 和 `~/.codex/skills/local-latex`。只装一个可加 `--agent claude` 或 `--agent codex`。同名旧目录备份在各自的 `local-latex-backups/` 下。安装时会编译示例并生成预览，验证引擎与渲染器。

新开本地会话，试试：

> 用 local-latex 编译 main.tex，修复常见错误，检查公式有没有超出页面，并把 PDF 和逐页报告给我。

Claude Code 也可以用 `/local-latex 编译 main.tex`。支持 [Skills 的 ChatGPT 工作区](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) 可尝试导入打包后的 local-latex 目录。实际在个人电脑上运行仍需要本机终端权限。云端会话不会因导入技能而获得电脑访问权。

## 功能演示

```sh
python3 local-latex/scripts/compile.py examples/hello.tex
python3 local-latex/scripts/compile.py examples/repair.tex
python3 local-latex/scripts/compile.py examples/layout.tex
```

| 示例 | 预期结果 |
| --- | --- |
| hello.tex | 自动多轮编译，解析章节交叉引用 |
| repair.tex | 先修复拼错的章节命令，再转义正文中的 &，保存修正副本 |
| layout.tex | 报告过宽的行、第一页靠右边缘的内容和第二页空白 |

默认写入主文件旁的 `build/`。打开 `*.review-*/index.html` 浏览本次报告，点击页面可查看 PNG 原图。每次报告独立保存，终端会打印本次路径。`report.json` 包含逐页标记和 TeX 警告，供 Agent 读取。视觉检查基于像素和日志，正文距纸边不足 9 pt、页面空白或着墨高度不足页面 12% 时提示复核。页码、装饰线和刻意留白可能影响判断。复杂重叠和公式可读性仍需查看渲染图。

纠错只处理 UTF-8 主文件中有明确报错行的部分命令拼写、正文与号和部分未闭合环境。每轮使用临时副本，依赖主文件名的项目应关闭重试。成功后请核对 `*.fixed-*.tex`，如有相对路径依赖，请把副本放回原项目目录再单独编译。失败时查看 `*.build.log` 中的各轮记录，旧 PDF 仍会保留。若提示 PDF 已保存但报告失败，可单独排查渲染依赖。

| 参数 | 作用 |
| --- | --- |
| `-o DIR` | 指定输出目录 |
| `--offline` | 禁止自动下载，要求缓存已有所需依赖和宏包 |
| `--retries 0` | 严格编译原稿。默认最多纠错三轮 |
| `--timeout 300` | 每轮编译超时秒数 |
| `--no-review` | 跳过渲染和报告 |

## 环境与安全

引擎依次查找 TECTONIC_BIN、PATH、技能缓存和已存在的 Codex 内置版本。缺失时下载 [Tectonic 0.17.0](https://github.com/tectonic-typesetting/tectonic/releases/tag/tectonic%400.17.0) 官方包并核对 SHA-256。自动下载面向 macOS 和 Linux 的 x86_64、arm64，以及 Windows x64。GitHub Actions 使用 Python 3.12 在 Windows x64 和 Ubuntu x86_64 上测试从零安装、离线回归及两个已安装的脚本。另在 Apple Silicon macOS 上做了本地测试。其他平台需有兼容的可执行文件和 Python wheel。

渲染依赖通过 pip 安装到用户缓存，不改动系统 Python 包。可用 LOCAL_LATEX_HOME 改变默认的 `~/.cache/local-latex`。Tectonic 自行管理 TeX 宏包缓存。首次编译新文档可能需要下载额外资源。中文排版可用 xeCJK 和本机中文字体。依赖 LuaLaTeX 或 shell escape 的项目不适用。

脚本不向在线编译服务上传源码。Agent 自身的数据处理取决于所用服务。仅编译可信项目，Tectonic 的 `--untrusted` 不能代替系统隔离。

安装后运行 `python3 -m unittest discover -s tests -v` 执行离线回归测试。

## License

本仓库原创代码及示例采用 [MIT License](LICENSE)，版权归 Jellyme123。第三方工具和宏包单独下载，各自遵循上游许可，包括 [Tectonic](https://github.com/tectonic-typesetting/tectonic)、[pypdfium2 / PDFium](https://github.com/pypdfium2-team/pypdfium2) 和 [Pillow](https://github.com/python-pillow/Pillow)。
