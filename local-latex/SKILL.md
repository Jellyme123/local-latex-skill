---
name: local-latex
description: Compile LaTeX to PDF locally with Tectonic, fix common TeX errors, and review rendered pages for layout issues such as overflowing equations and blank pages.
---

Run on the user's local terminal with Python 3.10+ and pip. If only hosted execution is available, explain the boundary and provide the local command. Never upload source to a compiler. Only build trusted projects. Keep shell escape disabled.

1. Locate the main file containing `\documentclass`. Preserve the project tree. Save pasted code as UTF-8, wrapping fragments as needed. Use xeCJK with an installed CJK font for Chinese.
2. Resolve the script relative to this SKILL.md and run
   ~~~sh
   python3 "<skill-directory>/scripts/compile.py" "/path/to/main.tex"
   ~~~
   First use can download the engine, packages and review tools. Use `--offline` for cached resources only, `-o DIR` for custom output, `--retries 0` for strict builds and `--no-review` for compile-only requests.
3. Read stderr and the current build log. Up to three retries use a temporary main file. Compare any corrected copy with the original, verify the intended meaning and return both the PDF and corrected source paths. Never replace original files unless requested. A corrected copy needs the original project directory for relative includes.
4. On failure identify the first actionable error and source line. If a fix is unambiguous and within scope, make a working copy preserving dependencies, fix it and rerun at most twice. Stop on repeated errors, missing assets or ambiguous edits. A previous PDF may still exist. Exit 3 with "PDF saved, review failed" means the PDF was built but review is incomplete.
5. Open report.json in the printed review directory. Inspect rendered PNGs with the image viewer, especially flagged pages, equations, tables, margins and references. For long documents state which pages you sampled. If images cannot be viewed, disclose that only automated checks ran. Report confirmed issues with page numbers, distinguish intentional whitespace from defects and link the HTML review. For requested layout corrections, edit a working copy, rebuild and compare affected pages before delivery.
