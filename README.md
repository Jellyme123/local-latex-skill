# Local LaTeX Skill

让能运行本机命令的 AI 助手把 LaTeX 项目编译成 PDF。使用 Python 3.9+ 标准库和 [Tectonic](https://tectonic-typesetting.github.io/)，支持自动多轮编译、错误日志和缓存离线编译。

## 安装

在 macOS 上可以用 `brew install tectonic`。脚本优先使用环境变量 `TECTONIC_BIN` 指定的可执行文件，其次查找 PATH，最后尝试本机已有的 Codex 运行时内置版本。

在仓库根目录执行对应命令。若已有同名技能，请先检查本地修改。

```sh
# Claude Code
mkdir -p ~/.claude/skills
cp -R local-latex ~/.claude/skills/

# Codex
mkdir -p ~/.codex/skills
cp -R local-latex ~/.codex/skills/
```

新开会话，试试「用 local-latex 编译 examples/hello.tex，给我 PDF 和编译警告」。Claude Code 也可输入 `/local-latex 编译 examples/hello.tex`。

如果 [ChatGPT 工作区支持 Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)，可在 Plugins → Skills → Add 中上传技能包。用 `zip -r local-latex.zip local-latex` 打包。要在个人电脑上编译，会话还需具备本机终端权限。普通云端对话无法仅靠上传技能访问本机，可在本地终端运行下方命令。

## 命令行

```sh
python3 local-latex/scripts/compile.py examples/hello.tex
python3 local-latex/scripts/compile.py --offline -o build examples/hello.tex
python3 -m unittest discover -s tests
```

首次使用可能联网下载宏包和字体，脚本不会上传源文件。测试依赖第一条命令预热缓存。默认在主文件旁的 build 目录写入同名 PDF 和 .build.log，成功后替换同名 PDF。失败时旧 PDF 保持不变。默认超时 300 秒，可用 `--timeout 600` 调整。

请传入含 `\\documentclass` 的主文件，图片和子文件路径相对于其所在目录。中文排版可用 xeCJK 配合本机已安装的中文字体。依赖 LuaLaTeX 或外部命令的工程不适用。脚本启用 Tectonic 的 `--untrusted`，仍请仅编译可信项目。
