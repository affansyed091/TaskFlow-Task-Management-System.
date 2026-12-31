import os
from flask import Flask, jsonify, request, render_template_string, abort
from .db import get_db, close_db, init_db

PAGE = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>TaskFlow</title><style>
body{font:16px system-ui;max-width:760px;margin:3rem auto;padding:0 1rem;background:#f5f7fb;color:#182230}h1{color:#2457a7}.panel{background:white;padding:1.2rem;border-radius:12px;box-shadow:0 2px 12px #0001;margin:1rem 0}input,textarea{box-sizing:border-box;width:100%;padding:.7rem;margin:.35rem 0;border:1px solid #ccd3df;border-radius:7px}button{padding:.55rem .9rem;border:0;border-radius:7px;background:#2457a7;color:white;cursor:pointer}.task{display:flex;gap:1rem;align-items:center;border-bottom:1px solid #eee;padding:.8rem 0}.done{text-decoration:line-through;color:#687386}.muted{color:#687386;font-size:.9rem}
</style></head><body><h1>TaskFlow</h1><p class="muted">A simple task manager — create, complete, and remove tasks.</p><section class="panel"><h2>Add a task</h2><form method="post" action="/tasks"><input name="title" placeholder="Task title" required maxlength="120"><textarea name="description" placeholder="Description (optional)" maxlength="500"></textarea><button type="submit">Create task</button></form></section><section class="panel"><h2>Your tasks</h2>{% for task in tasks %}<div class="task"><div style="flex:1"><strong class="{{'done' if task.completed else ''}}">{{task.title}}</strong><div class="muted">{{task.description}}</div></div><form method="post" action="/tasks/{{task.id}}/toggle"><button>{{'Reopen' if task.completed else 'Complete'}}</button></form><form method="post" action="/tasks/{{task.id}}/delete"><button style="background:#a83232">Delete</button></form></div>{% else %}<p>No tasks yet. Add your first task above.</p>{% endfor %}</section><p class="muted">API: GET /api/tasks · POST /api/tasks · PATCH /api/tasks/&lt;id&gt; · DELETE /api/tasks/&lt;id&gt; · GET /health</p></body></html>'''


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE=os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "taskflow.sqlite")))
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

    @app.get("/")
    def index():
        tasks = get_db().execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
        return render_template_string(PAGE, tasks=tasks)

    @app.get("/health")
    def health():
        try:
            get_db().execute("SELECT 1").fetchone()
            return jsonify(status="healthy", service="taskflow"), 200
        except Exception:
            app.logger.exception("Health check failed")
            return jsonify(status="unhealthy"), 503

    @app.get("/api/tasks")
    def list_tasks():
        rows = get_db().execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
        return jsonify([dict(row) for row in rows])

    @app.post("/tasks")
    @app.post("/api/tasks")
    def create_task():
        data = request.get_json(silent=True) if request.is_json else request.form
        data = data or {}
        title = str(data.get("title", "")).strip()
        description = str(data.get("description", "")).strip()
        if not title or len(title) > 120 or len(description) > 500:
            if request.path.startswith("/api/") or request.is_json:
                return jsonify(error="Title is required (max 120 chars); description max 500 chars."), 400
            abort(400, "Invalid title or description")
        db = get_db()
        cur = db.execute("INSERT INTO tasks(title, description) VALUES (?, ?)", (title, description))
        db.commit()
        if request.path.startswith("/api/") or request.is_json:
            row = db.execute("SELECT * FROM tasks WHERE id=?", (cur.lastrowid,)).fetchone()
            return jsonify(dict(row)), 201
        return index_redirect()

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        data = request.get_json(silent=True) or {}
        if "completed" not in data or not isinstance(data["completed"], bool):
            return jsonify(error="Provide completed as a boolean."), 400
        db = get_db()
        cur = db.execute("UPDATE tasks SET completed=? WHERE id=?", (int(data["completed"]), task_id))
        db.commit()
        if cur.rowcount == 0:
            return jsonify(error="Task not found."), 404
        return jsonify(dict(db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()))

    @app.post("/tasks/<int:task_id>/toggle")
    def toggle_task(task_id):
        db = get_db()
        cur = db.execute("UPDATE tasks SET completed=1-completed WHERE id=?", (task_id,))
        db.commit()
        if cur.rowcount == 0:
            abort(404)
        return index_redirect()

    @app.delete("/api/tasks/<int:task_id>")
    @app.post("/tasks/<int:task_id>/delete")
    def delete_task(task_id):
        db = get_db()
        cur = db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        db.commit()
        if cur.rowcount == 0:
            if request.path.startswith("/api/"):
                return jsonify(error="Task not found."), 404
            abort(404)
        if request.path.startswith("/api/"):
            return jsonify(message="Task deleted."), 200
        return index_redirect()

    def index_redirect():
        from flask import redirect, url_for
        return redirect(url_for("index"))

    return app
