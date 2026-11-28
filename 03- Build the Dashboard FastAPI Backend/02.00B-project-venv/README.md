# 02.00B · One virtual environment for the whole project

This lecture adds the project files to the **project root**:

| File | Purpose |
|---|---|
| `.python-version` | Python 3.14.0 for this project |
| `pyproject.toml` | The course's Python packages: one list for every lecture |
| `uv.lock` | The exact package versions |
| `.vscode/` | Uses `.venv` as the interpreter and adds the debug configurations |
| `.gitignore` | Keeps `.venv`, `node_modules` and `.env` out of Git |

From the project root:

```sh
uv sync --locked
```

That creates `.venv`, used by every lecture. Then run the check, with `.venv` active:

```sh
python "03- Build the Dashboard FastAPI Backend/02.00B-project-venv/code/check_python.py"
```

Expect Python 3.14.0, a path inside `.venv`, and `Virtual environment: True`.

`code/check_python.py` is the file you write in the lecture. Diagram: [`diagrams/python-environment-title-only.png`](diagrams/python-environment-title-only.png).
