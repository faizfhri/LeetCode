"Rebuild the solutions table in README.md from the folders in solutions/."

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOLUTIONS_DIR = os.path.join(ROOT, "solutions")
README = os.path.join(ROOT, "README.md")
START, END = "<!-- SOLUTIONS-TABLE:START -->", "<!-- SOLUTIONS-TABLE:END -->"

LANGS = {
    ".py": "Python", ".java": "Java", ".cpp": "C++", ".c": "C", ".js": "JavaScript",
    ".ts": "TypeScript", ".go": "Go", ".rs": "Rust", ".kt": "Kotlin", ".swift": "Swift",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".scala": "Scala", ".dart": "Dart",
    ".sql": "SQL", ".sh": "Bash",
}


def find_problems():
    problems = []
    if not os.path.isdir(SOLUTIONS_DIR):
        return problems
    for dirpath, _, files in os.walk(SOLUTIONS_DIR):
        code = sorted(f for f in files if os.path.splitext(f)[1].lower() in LANGS)
        if not code:
            continue
        folder = os.path.basename(dirpath)
        m = re.match(r"^(\d+)[-_.](.+)$", folder)
        number, slug = (int(m.group(1)), m.group(2)) if m else (None, folder)
        problems.append((number, slug, dirpath, code))
    problems.sort(key=lambda p: (p[0] is None, p[0] or 0, p[1]))
    return problems


def build_table(problems):
    if not problems:
        return "No solutions yet. The first one will show up here after the next sync."
    rows = ["| # | Problem | Solution | Language |", "|---|---|---|---|"]
    for number, slug, dirpath, code in problems:
        title = slug.replace("-", " ").title()
        num = str(number) if number is not None else "-"
        links, langs = [], []
        for f in code:
            rel = os.path.relpath(os.path.join(dirpath, f), ROOT).replace(os.sep, "/")
            links.append(f"[{f}]({rel})")
            lang = LANGS[os.path.splitext(f)[1].lower()]
            if lang not in langs:
                langs.append(lang)
        rows.append(
            f"| {num} | [{title}](https://leetcode.com/problems/{slug}/) "
            f"| {'<br>'.join(links)} | {', '.join(langs)} |"
        )
    return f"Solved so far: **{len(problems)}**\n\n" + "\n".join(rows)


def main():
    with open(README, encoding="utf-8") as fh:
        text = fh.read()
    if START not in text or END not in text:
        sys.exit("README.md is missing the SOLUTIONS-TABLE markers.")
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    new = f"{before}{START}\n{build_table(find_problems())}\n{END}{after}"
    if new != text:
        with open(README, "w", encoding="utf-8") as fh:
            fh.write(new)
        print("README.md updated.")
    else:
        print("README.md already up to date.")


if __name__ == "__main__":
    main()