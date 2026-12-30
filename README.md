# Forward Deployed Engineer: Build Real AI Apps with LangChain

The code of the Udemy course. You build one AI application for one customer, from the first conversation to a version running online.

**Northstar Distribution** has orders that can't be delivered, and nobody can say why. The app checks the stock, explains the problem, answers questions from the company's own procedures, and proposes a stock transfer. A person approves it.

![The Northstar dashboard: open order lines on the left, the stock evidence of one line on the right](docs/images/dashboard.png)

## What the app does

| The AI explains the shortage | The chatbot proposes, a person decides |
|:---:|:---:|
| <img src="docs/images/ai-panel.png" alt="The AI panel explains order 1058 and lists its sources" width="400"> | <img src="docs/images/chat-and-approval.png" alt="The chatbot explains the shortage and proposes moving 5 units, with Approve and Reject buttons" width="400"> |

- **Python does the numbers, the AI writes the words.** Stock and shortages are calculated in Python, never by the model.
- **Every answer shows its sources:** the parts of the procedures it used.
- **No action without a person.** The AI proposes a transfer, Python checks it, and a person approves or rejects it. It's a simulation: no stock is moved.
- **One set of tools for other AI apps too:** an MCP server shares the order findings with Claude Desktop or your own agent.

## How it works

```mermaid
flowchart LR
    U([Operations team]) --> R[React dashboard]
    R --> A[FastAPI backend]
    A --> D[(PostgreSQL + pgvector)]
    A --> L[LangChain]
    L --> M[Ollama, Gemini or Claude]
    C([Claude Desktop or your agent]) --> S[MCP server]
    S --> D
```

| Part | Built with |
|---|---|
| Backend | Python 3.14, FastAPI, Pydantic |
| Database | PostgreSQL 18 with pgvector, in Docker |
| Dashboard | React, TypeScript, Tailwind CSS, Vite |
| AI | LangChain, RAG, tool calling, agents, LangSmith |
| Models | Ollama on your computer, or Gemini and Claude online |
| Online | Neon, Render, Firebase Hosting |

## Get the code

```sh
git clone https://github.com/hadikachmar3/fde-zero-to-hero.git
cd fde-zero-to-hero
```

Open the `fde-zero-to-hero` folder in VS Code. It's the **project root**.

Then create the one Python environment that every lecture uses. You need [uv](https://docs.astral.sh/uv/) (lectures 02.00A and 02.00B):

```sh
uv sync --locked
```

Never create an environment inside a lecture folder.

## Jump to any lecture

Every lecture with code has a tag: the project exactly as it is at the end of that lecture.

```sh
# List the lecture tags.
git tag

# First time: create your own branch at the end of lecture 02.01A.
git switch -c my-02.01A lecture-02.01A

# Back to the finished app.
git switch main

# Later: return to your branch. No -c, because it already exists.
git switch my-02.01A
```

No Git? Download a lecture as a zip, and replace the lecture number: `https://github.com/hadikachmar3/fde-zero-to-hero/archive/refs/tags/lecture-02.01A.zip`

| Lectures | What you build |
|---|---|
| `02.xx` | The backend: FastAPI, PostgreSQL, the data and the shortage rules |
| `03.xx` | The React dashboard, connected to the API |
| `05.xx` | AI foundations with LangChain: prompts, structured output, embeddings, RAG, tools and agents |
| `06.xx` | The AI in the app: the explanation panel and the chatbot |
| `07.xx` | The AI proposes, a person approves |
| `08.xx` | The app online |
| `08A.xx` | The MCP server |

## Run the finished app

You need Docker Desktop, uv, Node.js 22 and a [Gemini API key](https://aistudio.google.com/apikey) (the procedures are searched with Gemini embeddings).

**1. Settings.** In `northstar-code/.env`, put your own key in `GOOGLE_API_KEY`. No LangSmith account? Set `LANGSMITH_TRACING=false`. Prefer a model on your own computer? Use the two Ollama lines instead of the two Gemini ones.

> [!WARNING]
> `northstar-code/.env` is part of this repository, so you can start quickly. Never commit it with a real key inside.

**2. Database**, from `northstar-code/`:

```sh
docker compose up -d --wait
```

**3. Activate the environment**, from the project root:

```sh
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS
source .venv/bin/activate
```

**4. Tables, sample data and procedures**, from `northstar-code/backend/`, once:

```sh
python -m app.migrate
python -m app.importer
python -m app.save_procedures
```

**5. API**, from `northstar-code/backend/`:

```sh
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**6. Dashboard**, in a second terminal, from `northstar-code/frontend/`:

```sh
npm ci
npm run dev
```

Open <http://127.0.0.1:5173>, choose **View evidence** on order 1058, then **Explain next steps**. The API documentation is at <http://127.0.0.1:8000/docs>:

![The API documentation in Swagger](docs/images/api.png)

## Folders

```text
fde-zero-to-hero/
├── northstar-code/          the app: it grows lecture by lecture
│   ├── backend/             FastAPI, the AI code, the MCP server, data and migrations
│   ├── frontend/            the React dashboard
│   ├── AI Foundations …/    the numbered practice files of the 05.xx lectures
│   ├── compose.yaml         PostgreSQL with pgvector
│   └── .env                 local settings
├── 03- Build the Dashboard …/   small examples and diagrams of the setup lectures
├── docs/images/             the pictures on this page
├── pyproject.toml, uv.lock  the course's Python packages
└── .vscode/                 interpreter and debugger settings
```

The app's code isn't copied per lecture: use the tags to see it at the end of any lecture.

## Stuck?

Ask in the Q&A under the lecture on Udemy, or in the free [Discord server](https://discord.gg/A2t8TbKVtU). Say which lecture you're in, what you ran, and the full error message. Remove any API key first.

Works on Windows and macOS. The customer, the orders and the stock are made up for the course.
