"""Small, diagnostic-driven corrections for a UTF-8 main file."""
import re

TYPOS = {"secton": "section", "secion": "section", "textbfh": "textbf",
         "textitit": "textit", "subsecton": "subsection",
         "emhp": "emph", "frca": "frac", "begni": "begin", "itme": "item"}


def repair(text, filename, diagnostics):
    match = re.search(r"^error: (?:.*[/\\])?" + re.escape(filename) +
                      r":(\d+): (.+)", diagnostics, re.M)
    if not match:
        return
    number, reason = int(match[1]), match[2]
    lines = text.splitlines(keepends=True)
    if not 1 <= number <= len(lines):
        return
    line = lines[number - 1]
    if "Undefined control sequence" in reason:
        for bad, good in TYPOS.items():
            pattern = r"(?<!\\)\\" + bad + r"(?![a-zA-Z])"
            if re.search(pattern, line.split("%")[0]):
                lines[number - 1] = re.sub(pattern, lambda _: "\\" + good, line, count=1)
                return "".join(lines), f"line {number}: {bad} -> {good}"
    if "Misplaced alignment tab character" in reason and " & " in line:
        lines[number - 1] = line.replace(" & ", r" \& ", 1)
        return "".join(lines), f"line {number}: escaped ampersand"
    if "LaTeX Error: \\begin{" in reason and "ended by \\end{document}" in reason:
        env = re.search(r"\\begin\{(itemize|enumerate|center|quote)\}", reason)
        if env and line.strip() == r"\end{document}":
            lines.insert(number - 1, "\\end{" + env[1] + "}\n")
            return "".join(lines), f"line {number}: closed {env[1]}"
