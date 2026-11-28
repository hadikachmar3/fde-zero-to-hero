# 02.01A Code layout

Complete step sequence (Udemy lecture resources) · Run guide and interpreter (Udemy lecture resources)

For the build-along workflow, Hadi adds files himself. Use the lecture's recording flow for the explanation order; each source file starts with its purpose and explains its imported packages. Existing code is a reference to read while building.

This checkpoint demonstrates one connection: **browser → API → PostgreSQL → response**. Follow the startup and Swagger instructions (Udemy lecture resources) to run the API and send a request. The lecture notes also cover database setup and frontend startup.

## Files to open while explaining

| File | Its responsibility |
|---|---|
| `frontend/src/styles.css` | Import Tailwind and set the shared page defaults. |
| `frontend/vite.config.ts` | Enable React and Tailwind, and forward API requests during development. |
| `frontend/src/main.tsx` | Attach React to the HTML page. |
| `frontend/src/App.tsx` | Lay out the screen and display the hook's results. |
| `frontend/src/components/ServiceCard.tsx` | Display one service indicator from its props. |
| `frontend/src/hooks/useEnvironmentStatus.ts` | Own loading state, refresh, results, and cleanup when a request is replaced or the screen unmounts. |
| `frontend/src/api/environment.ts` | Send the HTTP request and check the response. |
| `frontend/src/types/environment.ts` | Describe the service indicator data shared by the hook and card. |
| `backend/app/main.py` | Create FastAPI and attach the router. |
| `backend/app/routes.py` | Connect `GET /api/health` to the application task and choose its HTTP response. |
| `backend/app/services.py` | Coordinate the task: load settings and ask the database module to execute its query. |
| `backend/app/db.py` | Open the PostgreSQL connection, execute `SELECT 1`, and close it. |
| `backend/app/config.py` | Load and validate local database settings. |
| `backend/app/schemas.py` | Define the response fields and allowed values using Pydantic. |
| `compose.yaml` | Define the local PostgreSQL container, port, and data volume. |

## Route, service, and schema

A **route** associates an HTTP method and path with a function. `prefix="/api"` plus `@router.get("/health")` means FastAPI calls `health()` when the browser sends `GET /api/health`.

A **service** performs an application task. In this example, `can_query_database()` coordinates configuration and SQL access and returns a boolean. It does not render a page or choose an HTTP status.

A **schema** describes the data returned to the caller. `HealthResponse` inherits Pydantic's `BaseModel`. `Literal` restricts a field to the listed strings. The fields have no defaults, so the route supplies both explicitly.

The route returns `200` with `{"status":"ok","database":"connected"}` after a successful query, or `503` with `{"status":"not_ready","database":"unavailable"}` if the connection check fails. The browser can show that the API answered even when the database is unavailable.

## Reading order

Follow one request through **App → hook → API client → route → service → db**, then follow the result back through the response schema to the page. Only the database module executes SQL. Only the route chooses HTTP codes. The UI displays the result.

One endpoint is enough for this lesson. These few responsibilities give us a clear structure to extend when we add orders and stock.

## View ServiceCard while teaching

Run the main page at `http://127.0.0.1:5173` beside `src/components/ServiceCard.tsx` in VS Code. Saving a component updates the page through Vite. A separate preview entry point is not needed.

## Styling with Tailwind

Components use Tailwind utilities directly in `className`. For example, `rounded-2xl border border-slate-200 bg-white p-6` gives a card rounded corners, a light border, a white background, and padding. `grid grid-cols-1 md:grid-cols-3 gap-5` stacks cards on small screens and shows three columns on wider screens.

`ServiceCard.tsx` keeps each status color as a complete class name so Tailwind can detect it. Shared defaults live in `src/styles.css`; the Vite plugin generates the component CSS. There is no additional UI component library.

[Tailwind's Vite integration](https://tailwindcss.com/docs/installation/using-vite)

## Comment highlights

We use `// *` in TypeScript and `# *` in Python for important teaching points. `// !` and `# !` mark real cautions, such as keeping connection details private. Ordinary explanations stay unmarked.

The [Better Comments extension](https://marketplace.visualstudio.com/items?itemName=aaron-bond.better-comments) provides colors for these tags in VS Code. The markers remain readable comments without it.

## Explain Python with the debugger

**Python:** use the shared environment, `fde-zero-to-hero/.venv` with Python 3.14.0, set up once in 02.00B (Udemy lecture resources). Keep it active and run `python` commands from this lesson's folder; don't create an environment here.

1. Start the database with `docker compose up -d --wait` from `code/`.
2. Stop a backend already running on port 8000 using Ctrl+C in its terminal.
3. Set a breakpoint on `if services.can_query_database()` in `backend/app/routes.py`.
4. In Run and Debug, choose **Northstar: debug the API** and press F5. The configuration runs Uvicorn without reload so a single Python process handles the request.
5. Open `http://127.0.0.1:8000/docs`, expand `GET /api/health`, then select **Try it out → Execute**.
6. When the breakpoint pauses, use F11 to step into our service, or F10 to step over a call. Inspect local values in Variables or Watch, then use F5 to continue. On some keyboards, use Fn with the function keys.

While paused, the HTTP request waits for you to continue. Use Swagger directly during this walkthrough; the frontend's five-second timeout can expire while you explain.

The request starts at the route, enters `services.py`, and reaches the SQL call in `db.py`. Setting a breakpoint on the `connection.execute` line lets you explain that step separately.

## Prints, logging, and request tools

- **Breakpoints:** pause to explain execution and inspect values.
- **Debug Console or logpoints:** inspect a value or display a message during a debugging session without editing the application.
- **Python logging:** follow execution in the terminal without pausing. `main.py` configures the built-in logger once; `services.py` logs the start, success, or failure of the check. A separate logger class is unnecessary here.
- **print():** useful for a quick temporary experiment; remove it after explaining the value.
- **Swagger at `/docs`:** send the request and show its schema and response in this lesson.
- **Postman:** optional later for saved requests or longer API demonstrations; it calls the same endpoints and does not step through Python code.

Show the successful result in Swagger. The logger reports a database connection failure without printing settings or credentials.

[VS Code Python debugging](https://code.visualstudio.com/docs/python/debugging) · [Python logging guide](https://docs.python.org/3/howto/logging.html)
