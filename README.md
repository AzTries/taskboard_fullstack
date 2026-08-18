# TaskFlow — Task Board Application

A lightweight, full-stack task board inspired by Trello. Built with React + FastAPI + SQLite.

**Live Demo:** 
[Frontend](https://shiny-rotary-phone-9v77vpxr4g73pv6-5173.app.github.dev)
[Backend API](https://shiny-rotary-phone-9v77vpxr4g73pv6-8000.app.github.dev/api/health)

---

## Features

- ✅ **View tasks** organized in columns (To Do, In Progress, Done)
- ✅ **Create, edit, delete** tasks with title, description, priority
- ✅ **Move tasks** between columns (drag-and-drop or via edit)
- ✅ **Filter by priority** (High, Medium, Low)
- ✅ **Search tasks** by title
- ✅ **Persistent storage** — all changes saved to database
- ✅ **Error handling** — user-friendly error messages on API failures

---

## Tech Stack

**Frontend:**
- React 18 (Vite)
- Vanilla CSS (no frameworks)
- Fetch API for backend communication

**Backend:**
- FastAPI (Python)
- SQLAlchemy ORM
- SQLite database
- Pydantic for validation

**Database:**
- SQLite (file-based, no server required)

---

## Setup & Installation

### Prerequisites
- Node.js 16+ (for frontend)
- Python 3.9+ (for backend)
- Git

### Clone the Repository

```bash
git clone https://github.com/AzTries/taskboard_fullstack.git
cd taskboard_fullstack
```

---

## Running Locally

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Start the server
bash run.sh
# Or: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will run on `http://localhost:8000`

**Test it:** Visit `http://localhost:8000/api/health` — should return `{"status":"ok"}`

---

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env
# Update VITE_API_URL in .env if needed (default: http://localhost:8000)

# Start the dev server
npm run dev
```

Frontend will run on `http://localhost:5173`

**Visit:** Open browser to `http://localhost:5173`

---

## API Endpoints

### Boards
- `GET /api/boards/` — List all boards
- `GET /api/boards/{board_id}` — Get board with columns and tasks
- `POST /api/boards/` — Create board
- `DELETE /api/boards/{board_id}` — Delete board

### Tasks
- `GET /api/tasks/{task_id}` — Get single task
- `POST /api/tasks/` — Create task
  ```json
  {
    "title": "Task name",
    "description": "Optional description",
    "priority": "High|Medium|Low",
    "column_id": 1
  }
  ```
- `PUT /api/tasks/{task_id}` — Update task
- `DELETE /api/tasks/{task_id}` — Delete task
- `POST /api/tasks/{task_id}/move?column_id=2` — Move task to column

### Filtering & Queries
- `GET /api/tasks/board/{board_id}/all?priority=High` — Get tasks with optional priority filter
- `GET /api/tasks/board/{board_id}/summary` — **Complex Query #1:** Count tasks per column (uses SQL GROUP BY)
- `GET /api/tasks/board/{board_id}/by-priority` — **Complex Query #2:** Tasks grouped by priority, newest first

---

## Database Schema

The SQLite schema includes:

**board** table
- `id` (Primary Key)
- `name` (Unique, Required)
- `created_at` (Timestamp)

**column** table
- `id` (Primary Key)
- `board_id` (Foreign Key → board)
- `name` (Required)
- `position` (Order on board)
- `created_at` (Timestamp)
- Unique constraint on (board_id, name)

**task** table
- `id` (Primary Key)
- `column_id` (Foreign Key → column)
- `title` (Required, NOT NULL)
- `description` (Optional)
- `priority` (Check constraint: Low/Medium/High)
- `created_at`, `updated_at` (Timestamps)

See `backend/schema.sql` for raw SQL.

---

## Testing

Run backend tests:

```bash
cd backend
pytest tests/test_tasks.py -v
```

**3 Required Tests:**
1. **Validation:** Creating task with empty title fails ✅
2. **Movement:** Moving task updates column correctly ✅
3. **Complex Queries:** Task count per column + priority grouping return correct results ✅

---

## Deployment

### Backend → Render

1. Push code to GitHub
2. Go to [render.com](https://render.com)
3. Create new Web Service
4. Connect GitHub repo
5. Set build command: `pip install -r backend/requirements.txt`
6. Set start command: `cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`
7. Add environment variables:
   - `DATABASE_URL=sqlite:///./taskflow.db`
   - `FRONTEND_URL=<your-vercel-url>`
8. Deploy

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com)
2. Import GitHub repo
3. Set root directory: `frontend`
4. Add environment variable:
   - `VITE_API_URL=<your-render-url>`
5. Deploy

---

## Design Decisions & Assumptions

### Decisions Made

1. **SQLite over Postgres:** Simpler deployment, no server required. Good enough for small boards.

2. **Dropdown/Button for task movement:** Drag-and-drop works but takes more time to polish. Dropdown is reliable and works on mobile.

3. **Vanilla CSS over Tailwind:** Smaller bundle, more control, clearer for reviewers to see styling decisions.

4. **In-memory database for tests:** Isolates tests, no need to clean up between runs.

5. **Column ID 1 = "To Do" (position 0):** Explicit ordering via `position` field to handle API response order variability.

6. **Github Codespace instead of Locally:** Instead of implementing the project locally like always, chose to use Github Codespace to prevent 'it works on my machine' problems. Then, deployed on Render and Vercel 

### Assumptions

- Only one board exists (ID=1) — this is seeded on startup
- No user authentication — all tasks are public
- Database persists across server restarts (SQLite file)
- CORS is configured to allow frontend origin (Codespaces URLs + localhost + Vercel deployment)

---

## What I'd Improve (With More Time)

1. **User authentication** — Login/signup, multiple users, team permissions
2. **Task details page** — Full modal with edit history, comments, attachments
3. **Sorting options** — Sort tasks by due date, creation date
4. **Keyboard shortcuts** — Quick create, quick move, quick delete
5. **Dark/light theme toggle** — Currently just dark mode
6. **Batch operations** — Multi-select, bulk move, bulk delete
7. **Undo/redo** — Track changes, allow reverting
8. **Database indices** — Optimize queries for larger datasets

---

## Time Spent

- Database design + models: ~30 min
- FastAPI backend setup + endpoints: ~60 min
- React components + styling: ~90 min
- Testing (3 required tests): ~30 min
- Bug fixes (CORS, column ordering): ~30 min
- Deployment : ~45 min
- **Total: ~5.5 hours**

---

## Something Interesting I Learned

**Column ordering gotcha:** The API was returning columns in database insertion order, not by their `position` field. React was displaying them in that wrong order, causing new tasks to appear in the wrong column. This taught me to always sort collections by an explicit field rather than relying on query order — especially when building UIs.
**Python version:** Render assumes Python latest version for its runs, giving explicit environment variable with python stable version 3.11 resolves this issue.

---

## Project Structure

```
taskboard_fullstack/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI app entry
│   │   ├── database.py           # SQLAlchemy setup
│   │   ├── models.py             # ORM models
│   │   ├── schemas.py            # Pydantic schemas
│   │   ├── api/
│   │   │   ├── boards.py
│   │   │   ├── columns.py
│   │   │   └── tasks.py          # Main endpoints + complex queries
│   │   └── utils/
│   │       └── seed.py           # Database seeding
│   ├── tests/
│   │   ├── conftest.py           # Pytest fixtures
│   │   └── test_tasks.py         # 3 required tests
│   ├── schema.sql                # Raw SQL schema
│   ├── requirements.txt
│   ├── .env.example
│   └── run.sh                    # Start script
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Board.jsx         # Main board layout
│   │   │   ├── Column.jsx        # Column component
│   │   │   ├── TaskCard.jsx      # Individual task
│   │   │   ├── TaskForm.jsx      # Create/edit modal
│   │   │   └── FilterBar.jsx     # Priority filter
│   │   ├── api/
│   │   │   └── client.js         # API client
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   ├── .env.example
│   └── index.html
│
└── README.md (this file)
```

---

## Troubleshooting

**"Failed to load board" error:**
- Check browser DevTools Console for CORS errors
- Verify `VITE_API_URL` in `frontend/.env` matches your backend URL
- Make sure backend is running and `/api/health` returns `{"status":"ok"}`

**"Could not open requirements.txt" when running backend:**
- Make sure you're in the `backend/` directory
- Run `bash run.sh` from inside `backend/`, not from root

**Tasks appearing in wrong column:**
- Refresh the page
- Check database columns have correct `position` values (0, 1, 2)

---

## License

MIT

---

## Author

Built by [Azz](https://github.com/AzTries) for TaskFlow assignment.
