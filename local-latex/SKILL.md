---
name: local-latex
description: Compile LaTeX source or a .tex project to PDF locally with Tectonic, inspect compilation errors and fix requested issues. Use for 本地编译 LaTeX、生成 PDF、排查 TeX 报错.
---

Use a terminal on the user's computer for local builds. If only a hosted runtime is available, explain the boundary and give the local command. Do not claim a hosted build ran on the user's device.

1. Locate the main file containing `\documentclass`. Keep includes, images and bibliography files in place. For pasted code, save a new UTF-8 .tex file and wrap fragments in a minimal document if needed. For Chinese text, use xeCJK with an installed CJK font.
2. Resolve the script relative to this SKILL.md and run
   ```sh
   python3 "<skill-directory>/scripts/compile.py" "/path/to/main.tex"
   ```
   Add `-o "/path/to/output"` for a requested directory. Add `--offline` for cache-only builds. Normal runs may download TeX resources. Never send source to an online compiler. Use only trusted projects, even with Tectonic's restricted mode.
3. On exit zero, return the printed PDF path and mention relevant warnings, especially missing glyphs or unresolved references. On failure read the .build.log, identify the first actionable error and line, and only change existing source within the user's request. Rebuild after edits. A previous PDF may remain after failure.
4. If Tectonic is missing, check PATH and TECTONIC_BIN. Explain incompatible requirements such as LuaLaTeX or shell escape. Do not enable shell escape.
