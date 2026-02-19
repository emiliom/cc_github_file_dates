# README - github_file_dates

Extract the last-modified date (most recent commit) for all files in a directory of a GitHub repository or local git clone. Export those results to a CSV file. Also count files by year when last modified and export those results to another CSV file.

**Created with Claude Code.**

## Installation

Requires [uv](https://docs.astral.sh/uv/).

```bash
cd github_file_dates
uv sync
```

## Usage

```
uv run python github_file_dates.py --repo|-local PATH --dir DIR [options]
```

### Source (required, mutually exclusive)

| Argument | Description |
|---|---|
| `--repo owner/name` | GitHub repository, e.g. `octocat/Hello-World` |
| `--local PATH` | Path to a local git clone |

### Options

| Argument | Default | Description |
|---|---|---|
| `--dir DIR` | *(required)* | Directory path within the repo, e.g. `src/utils` |
| `--branch NAME` | `main` | Branch name |
| `--token TOKEN` | `$GITHUB_TOKEN` | GitHub personal access token (GitHub source only) |
| `--recursive` | off | Recurse into subdirectories |
| `--output FILE` | `file_dates.csv` | CSV output for per-file dates |
| `--output-summary FILE` | `file_dates_by_year.csv` | CSV output for file counts by year |

### GitHub authentication

For GitHub repos, provide a token via `--token` or the `GITHUB_TOKEN` environment variable. Without a token, requests are unauthenticated and limited to 60/hour.

## Examples

```bash
# GitHub repo
uv run python github_file_dates.py --repo octocat/Hello-World --dir src --token ghp_xxx

# GitHub repo, recursive, custom output files
uv run python github_file_dates.py --repo owner/repo --dir docs --recursive \
  --output dates.csv --output-summary summary.csv

# Local clone
uv run python github_file_dates.py --local /path/to/repo --dir src

# Local clone on a non-default branch
uv run python github_file_dates.py --local /path/to/repo --dir src --branch develop
```

## Output

**`file_dates.csv`** — one row per file:

```
filename,last_modified
main.py,2024-11-03
utils.py,2024-10-15
README.md,2024-09-01
```

**`file_dates_by_year.csv`** — file count per year:

```
year,file_count
2023,5
2024,18
```
