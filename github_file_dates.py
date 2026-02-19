"""
Extract the last modified date (most recent commit) for all files
in a directory of a GitHub repository or local git clone.

Usage (GitHub):
    uv run python github_file_dates.py --repo owner/repo --dir path/to/dir [--token TOKEN] [--branch main]

Usage (local clone):
    uv run python github_file_dates.py --local /path/to/repo --dir path/to/dir [--branch main]
"""

import argparse
import csv
import os
from datetime import date
from pathlib import Path

from github import Auth, Github
from git import Repo


# --- GitHub source ---

def gh_list_files(repo, dir_path: str, branch: str, recursive: bool) -> list[str]:
    """Return a flat list of file paths under dir_path from a GitHub repo."""
    contents = repo.get_contents(dir_path, ref=branch)
    files = []
    while contents:
        item = contents.pop(0)
        if item.type == "dir":
            if recursive:
                contents.extend(repo.get_contents(item.path, ref=branch))
        else:
            files.append(item.path)
    return files


def gh_last_modified(repo, file_path: str, branch: str) -> date | None:
    """Return the date of the most recent commit that touched file_path."""
    commits = repo.get_commits(sha=branch, path=file_path)
    first = next(iter(commits), None)
    if first is None:
        return None
    return first.commit.author.date.date()


# --- Local git source ---

def local_list_files(repo_path: str, dir_path: str, recursive: bool) -> list[str]:
    """Return a flat list of file paths (relative to repo root) under dir_path."""
    base = Path(repo_path) / dir_path
    pattern = "**/*" if recursive else "*"
    return [
        str(p.relative_to(repo_path))
        for p in base.glob(pattern)
        if p.is_file()
    ]


def local_last_modified(repo: Repo, file_path: str, branch: str) -> date | None:
    """Return the date of the most recent commit that touched file_path."""
    commits = list(repo.iter_commits(rev=branch, paths=file_path, max_count=1))
    if not commits:
        return None
    return commits[0].authored_datetime.date()


# --- Main ---

def main():
    parser = argparse.ArgumentParser(
        description="Extract last-modified dates for files in a git directory."
    )

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--repo", help="GitHub repository in owner/name format, e.g. octocat/Hello-World")
    source.add_argument("--local", metavar="PATH", help="Path to a local git clone")

    parser.add_argument("--dir", required=True, help="Directory path within the repo, e.g. src/utils")
    parser.add_argument("--branch", default="main", help="Branch name (default: main)")
    parser.add_argument("--token", default=None, help="GitHub personal access token (or set GITHUB_TOKEN env var)")
    parser.add_argument("--recursive", action="store_true", help="Recurse into subdirectories")
    parser.add_argument("--output", default="file_dates.csv", help="Output CSV file path (default: file_dates.csv)")
    parser.add_argument("--output-summary", default="file_dates_by_year.csv", help="Output CSV for counts by year (default: file_dates_by_year.csv)")
    args = parser.parse_args()

    if args.repo:
        if args.token:
            g = Github(auth=Auth.Token(args.token))
        else:
            token = os.environ.get("GITHUB_TOKEN")
            g = Github(auth=Auth.Token(token)) if token else Github()

        gh_repo = g.get_repo(args.repo)
        files = gh_list_files(gh_repo, args.dir, args.branch, args.recursive)
        get_date = lambda path: gh_last_modified(gh_repo, path, args.branch)
    else:
        git_repo = Repo(args.local)
        files = local_list_files(args.local, args.dir, args.recursive)
        get_date = lambda path: local_last_modified(git_repo, path, args.branch)

    if not files:
        print("No files found in the specified directory.")
        return

    rows = []
    for path in files:
        last_modified = get_date(path)
        rows.append({
            "filename": Path(path).name,
            "last_modified": last_modified.strftime("%Y-%m-%d") if last_modified else "",
        })

    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["filename", "last_modified"])
        writer.writeheader()
        writer.writerows(rows)

    year_counts: dict[str, int] = {}
    for row in rows:
        year = row["last_modified"][:4] if row["last_modified"] else "unknown"
        year_counts[year] = year_counts.get(year, 0) + 1

    with open(args.output_summary, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "file_count"])
        writer.writeheader()
        for year, count in sorted(year_counts.items()):
            writer.writerow({"year": year, "file_count": count})

    print(f"Processed {len(rows)} file(s). Results written to {args.output} and {args.output_summary}")


if __name__ == "__main__":
    main()
