"Rebuild the solutions table in README.md from the folders in solutions/."

import json
import os
import re
import shutil
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOLUTIONS_DIR = os.path.join(ROOT, "solutions")
README = os.path.join(ROOT, "README.md")
CACHE = os.path.join(ROOT, "scripts", "problems.json")
START, END = "<!-- SOLUTIONS-TABLE:START -->", "<!-- SOLUTIONS-TABLE:END -->"

LANGS = {
    ".py": "Python", ".java": "Java", ".cpp": "C++", ".c": "C", ".js": "JavaScript",
    ".ts": "TypeScript", ".go": "Go", ".rs": "Rust", ".kt": "Kotlin", ".swift": "Swift",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".scala": "Scala", ".dart": "Dart",
    ".sql": "SQL", ".sh": "Bash",
}

QUERY = """query q($titleSlug: String!) {
  question(titleSlug: $titleSlug) { questionFrontendId title difficulty }
}"""


def fetch_problem(slug):
    body = json.dumps({"query": QUERY, "variables": {"titleSlug": slug}}).encode()
    req = urllib.request.Request(
        "https://leetcode.com/graphql/",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Referer": f"https://leetcode.com/problems/{slug}/",
            "User-Agent": "Mozilla/5.0 (leetcode-readme-script)",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        q = json.load(resp)["data"]["question"]
    if not q:
        raise ValueError("problem not found")
    return {"number": int(q["questionFrontendId"]), "title": q["title"],
            "difficulty": q["difficulty"]}


def load_cache():
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def save_cache(cache):
    with open(CACHE, "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(cache.items())), fh, indent=2)
        fh.write("\n")


def merge_into(src, dst):
    """Move a newer sync's files into the already renamed folder, replacing old copies."""
    for name in os.listdir(src):
        os.replace(os.path.join(src, name), os.path.join(dst, name))
    os.rmdir(src)


def fix_folders(cache, fetch=fetch_problem):
    if not os.path.isdir(SOLUTIONS_DIR):
        return
    for folder in sorted(os.listdir(SOLUTIONS_DIR)):
        path = os.path.join(SOLUTIONS_DIR, folder)
        if not os.path.isdir(path):
            continue
        m = re.match(r"^\d+[-_.](.+)$", folder)
        slug = m.group(1) if m else folder
        if slug not in cache:
            try:
                cache[slug] = fetch(slug)
                print(f"Looked up {slug}: #{cache[slug]['number']}")
            except Exception as exc:  # network error, blocked, renamed problem...
                print(f"Could not look up {slug}: {exc}")
                continue
        target = f"{cache[slug]['number']:04d}-{slug}"
        if folder == target:
            continue
        dst = os.path.join(SOLUTIONS_DIR, target)
        if os.path.exists(dst):
            merge_into(path, dst)  # a newer sync of a problem that was already renamed
        else:
            os.rename(path, dst)
        print(f"Renamed {folder} -> {target}")


def find_problems(cache):
    problems = []
    if not os.path.isdir(SOLUTIONS_DIR):
        return problems
    for dirpath, _, files in os.walk(SOLUTIONS_DIR):
        code = sorted(f for f in files if os.path.splitext(f)[1].lower() in LANGS)
        if not code:
            continue
        folder = os.path.basename(dirpath)
        m = re.match(r"^\d+[-_.](.+)$", folder)
        slug = m.group(1) if m else folder
        info = cache.get(slug, {})
        problems.append((info.get("number"), slug, info, dirpath, code))
    problems.sort(key=lambda p: (p[0] is None, p[0] or 0, p[1]))
    return problems


def build_table(problems):
    if not problems:
        return "No solutions yet. The first one will show up here after the next sync."
    rows = ["| # | Problem | Difficulty | Solution | Language |", "|---|---|---|---|---|"]
    for number, slug, info, dirpath, code in problems:
        title = info.get("title") or slug.replace("-", " ").title()
        links, langs = [], []
        for f in code:
            rel = os.path.relpath(os.path.join(dirpath, f), ROOT).replace(os.sep, "/")
            links.append(f"[{f}]({rel})")
            lang = LANGS[os.path.splitext(f)[1].lower()]
            if lang not in langs:
                langs.append(lang)
        rows.append(
            f"| {number if number is not None else '-'} "
            f"| [{title}](https://leetcode.com/problems/{slug}/) "
            f"| {info.get('difficulty', '-')} "
            f"| {'<br>'.join(links)} | {', '.join(langs)} |"
        )
    return f"Solved so far: **{len(problems)}**\n\n" + "\n".join(rows)


def main():
    cache = load_cache()
    fix_folders(cache)
    save_cache(cache)

    with open(README, encoding="utf-8") as fh:
        text = fh.read()
    if START not in text or END not in text:
        sys.exit("README.md is missing the SOLUTIONS-TABLE markers.")
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    new = f"{before}{START}\n{build_table(find_problems(cache))}\n{END}{after}"
    if new != text:
        with open(README, "w", encoding="utf-8") as fh:
            fh.write(new)
        print("README.md updated.")
    else:
        print("README.md already up to date.")


if __name__ == "__main__":
    main()