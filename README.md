# Local LaTeX Skill

[![Windows and Linux](https://github.com/Jellyme123/local-latex-skill/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Jellyme123/local-latex-skill/actions/workflows/ci.yml)

Use Claude Code or Codex to compile LaTeX on your computer, fix common errors, and check the finished PDF. The skill keeps your original source intact and produces a build log, a PNG of each page, and an HTML report you can open offline.

## Quick start

You'll need Python 3.10 or later, pip, and an internet connection for the first run. On Windows, you can replace `python3` with `py -3`.

```sh
git clone https://github.com/Jellyme123/local-latex-skill.git
cd local-latex-skill
python3 install.py
```

The installer compiles a sample document and renders a preview to verify the setup. By default, it installs the skill in both `~/.claude/skills/local-latex` and `~/.codex/skills/local-latex`. To install for just one agent, add `--agent claude` or `--agent codex`. The installer backs up previous versions under `~/.claude/local-latex-backups/` or `~/.codex/local-latex-backups/`.

Start a new local session and try this prompt.

> Use local-latex to compile main.tex. Fix common errors, check whether any equations extend past the margins, and give me the PDF and the page-by-page report.

In Claude Code, you can also type `/local-latex compile main.tex`.

If your [ChatGPT workspace supports Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), you can try uploading a ZIP of the `local-latex` directory. Compiling on your computer requires local terminal access. Uploading the skill alone does not grant that access to a hosted session.

## Try the examples

```sh
python3 local-latex/scripts/compile.py examples/hello.tex
python3 local-latex/scripts/compile.py examples/repair.tex
python3 local-latex/scripts/compile.py examples/layout.tex
```

| Example | What to expect |
| --- | --- |
| [hello.tex](examples/hello.tex) | Tectonic runs multiple passes to resolve a section reference. |
| [repair.tex](examples/repair.tex) | The script fixes a misspelled section command, escapes an ampersand in the text, and saves a corrected copy. |
| [layout.tex](examples/layout.tex) | The report flags an overfull line, content near the right edge of page 1, and a blank second page. |

## Read the results

By default, the script saves results in `build/` next to the main source file. Each review gets its own directory. Open the `index.html` path printed in the terminal and click a page to see the full-size PNG. Agents can read `report.json` for page numbers, layout flags, and TeX warnings.

The reviewer checks the build log and rendered pixels. It flags blank pages, content within 9 pt of a page edge, and pages where the visible content spans less than 12% of the page height. Page numbers, decorative rules, and intentional whitespace can affect these checks. Inspect the images to judge overlaps and equation readability.

## How automatic repairs work

The script uses line numbers in TeX diagnostics to fix selected command typos, unescaped ampersands in text, and some unclosed environments in a UTF-8 main file. Each retry uses a temporary copy. If your project depends on the main filename, disable retries with `--retries 0`.

Review the corrected `*.fixed-*.tex` file before adopting changes. If it uses relative paths, place the copy in the original project directory before compiling it separately.

If compilation fails, check `*.build.log` for details of each attempt. A PDF from a previous successful build may still be present. If the PDF was saved but the review failed, check the rendering dependencies.

## Command-line options

| Option | Effect |
| --- | --- |
| `-o DIR` | Write results to the specified directory. |
| `--offline` | Use only cached tools and TeX resources. |
| `--retries 0` | Compile the original source without repairs. The default allows up to three retries. |
| `--timeout 300` | Set the time limit in seconds for each compilation attempt. |
| `--no-review` | Skip page rendering and report generation. |

## Setup and compatibility

The script searches for Tectonic first in `TECTONIC_BIN`, then in `PATH`, the skill cache, and an existing Codex installation. If needed, it downloads the official [Tectonic 0.17.0 release](https://github.com/tectonic-typesetting/tectonic/releases/tag/tectonic%400.17.0) and verifies its SHA-256 checksum.

Automatic downloads support macOS and Linux on x86_64 and ARM64, plus Windows x64. Other platforms require a compatible Tectonic executable and Python wheels.

The installer uses pip to put rendering dependencies in `~/.cache/local-latex`, leaving system Python packages untouched. Set `LOCAL_LATEX_HOME` to change that location. Tectonic maintains a separate cache and may download additional packages the first time you build a new project.

For Chinese typesetting, use xeCJK with an installed Chinese font. Projects that require LuaLaTeX or shell escape are unsupported.

## Privacy and security

The script compiles locally and does not upload source files to an online compiler. Your agent's data handling depends on the service you use. Only compile trusted projects. Tectonic's `--untrusted` mode provides limited protection and cannot replace operating system isolation.

## Tests

After installation, run the offline regression suite from the repository root.

```sh
python3 -m unittest discover -s tests -v
```

GitHub Actions tests a clean installation, the offline suite, and both installed scripts on Windows x64 and Ubuntu x86_64 with Python 3.12. The skill has also been tested locally on Apple Silicon Macs.

## License

Copyright © 2026 Jellyme123. The original code and examples in this repository are available under the [MIT License](LICENSE). Separately downloaded tools and packages retain their own licenses, including [Tectonic](https://github.com/tectonic-typesetting/tectonic), [pypdfium2 and PDFium](https://github.com/pypdfium2-team/pypdfium2), and [Pillow](https://github.com/python-pillow/Pillow).
