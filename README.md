# Forward Deployed Engineer: Zero to Hero with LangChain

The code for the course. You build one project step by step: a shortage dashboard for **Northstar Distribution** (FastAPI, PostgreSQL, React), then add AI with LangChain. Lecture notes and guides are in the Udemy lecture resources.

## Get the code

```sh
git clone https://github.com/hadikachmar3/fde-zero-to-hero.git
cd fde-zero-to-hero
```

Open the `fde-zero-to-hero` folder in VS Code. It's the **project root**.

## Set up once

1. Install VS Code, uv and Python 3.14.0 (lecture 02.00A).
2. From the project root, create the one environment every lecture uses (lecture 02.00B):

```sh
uv sync --locked
```

Never create an environment inside a lecture folder.

## Jump to a lecture

Each lecture with code has a tag: the project exactly as it is at the end of that lecture.

```sh
# List the lecture tags.
git tag
```

```sh
# First time: create a branch at the end of lecture 02.01A.
git switch -c my-02.01A lecture-02.01A
```

```sh
# Back to the latest version.
git switch main
```

```sh
# Later: return to your branch. No -c, because it already exists.
git switch my-02.01A
```

No Git? Download a lecture as a zip: `https://github.com/hadikachmar3/fde-zero-to-hero/archive/refs/tags/lecture-02.01A.zip`, replacing the lecture number.

## Folder layout

```text
fde-zero-to-hero/
├── .python-version      ← Python 3.14.0
├── pyproject.toml       ← the course's Python packages
├── uv.lock              ← exact versions
├── .vscode/             ← interpreter and debugger settings
├── northstar-code/      ← THE APP: grows lecture by lecture
│   ├── compose.yaml     ← PostgreSQL container (starts with Docker Desktop)
│   ├── .env             ← local settings
│   └── backend/         ← FastAPI
└── 03- Build the Dashboard FastAPI Backend/
    └── <lecture>/
        ├── README.md    ← what the lecture covers
        ├── code/        ← only for small standalone examples (setup lectures)
        └── diagrams/    ← the lecture's diagrams (PNG)
```

The app's code is not copied per lecture: use the lecture tags to see it at the end of any lecture.

Works on Windows and macOS.
