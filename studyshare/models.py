"""Data access functions (models layer) for StudyShare materials, moderation, and planner."""

from datetime import datetime, timezone
from typing import Any
from studyshare.db import SUBJECTS, TASK_STATUSES, get_db


def list_materials(search_query: str = "", subject: str = "") -> list[dict[str, Any]]:
    """Fetch study materials with optional keyword search and subject filtering."""
    db = get_db()
    sql = """
        SELECT
            m.id,
            m.title,
            m.subject,
            m.material_type,
            m.author,
            m.description,
            m.content,
            m.resource_url,
            m.created_at,
            ROUND(COALESCE(r_stats.avg_rating, 0), 1) AS avg_rating,
            COALESCE(r_stats.rating_count, 0) AS rating_count,
            COALESCE(c_stats.comment_count, 0) AS comment_count
        FROM materials m
        LEFT JOIN (
            SELECT material_id, AVG(score) AS avg_rating, COUNT(*) AS rating_count
            FROM ratings
            GROUP BY material_id
        ) r_stats ON r_stats.material_id = m.id
        LEFT JOIN (
            SELECT material_id, COUNT(*) AS comment_count
            FROM comments
            GROUP BY material_id
        ) c_stats ON c_stats.material_id = m.id
        WHERE 1 = 1
    """
    params: list[Any] = []

    if subject:
        sql += " AND LOWER(m.subject) = LOWER(?)"
        params.append(subject.strip())

    if search_query:
        like_term = f"%{search_query.strip()}%"
        sql += """
            AND (
                m.title LIKE ?
                OR m.description LIKE ?
                OR m.content LIKE ?
                OR m.author LIKE ?
                OR m.subject LIKE ?
            )
        """
        params.extend([like_term] * 5)

    sql += " ORDER BY m.id DESC"
    rows = db.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def get_available_subjects() -> list[str]:
    """Return canonical subjects plus any additional subjects submitted by users."""
    db = get_db()
    rows = db.execute("SELECT DISTINCT subject FROM materials ORDER BY subject ASC").fetchall()
    ordered = list(SUBJECTS)
    seen = {s.lower() for s in ordered}
    for row in rows:
        subj = row["subject"].strip()
        if subj and subj.lower() not in seen:
            ordered.append(subj)
            seen.add(subj.lower())
    return ordered


def get_material(material_id: int) -> dict[str, Any] | None:
    """Fetch a single study material with aggregated rating and comment metrics."""
    db = get_db()
    row = db.execute(
        """
        SELECT
            m.id,
            m.title,
            m.subject,
            m.material_type,
            m.author,
            m.description,
            m.content,
            m.resource_url,
            m.created_at,
            ROUND(COALESCE(r_stats.avg_rating, 0), 1) AS avg_rating,
            COALESCE(r_stats.rating_count, 0) AS rating_count,
            COALESCE(c_stats.comment_count, 0) AS comment_count
        FROM materials m
        LEFT JOIN (
            SELECT material_id, AVG(score) AS avg_rating, COUNT(*) AS rating_count
            FROM ratings
            GROUP BY material_id
        ) r_stats ON r_stats.material_id = m.id
        LEFT JOIN (
            SELECT material_id, COUNT(*) AS comment_count
            FROM comments
            GROUP BY material_id
        ) c_stats ON c_stats.material_id = m.id
        WHERE m.id = ?
        """,
        (material_id,),
    ).fetchone()
    return dict(row) if row else None


def get_comments(material_id: int) -> list[dict[str, Any]]:
    """Return comments for a study material ordered newest first."""
    db = get_db()
    rows = db.execute(
        """
        SELECT id, material_id, author, body, created_at
        FROM comments
        WHERE material_id = ?
        ORDER BY id DESC
        """,
        (material_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def create_material(
    title: str,
    subject: str,
    material_type: str,
    author: str,
    description: str,
    content: str,
    resource_url: str = "",
) -> int:
    """Insert a new study material into SQLite and return its ID."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO materials (title, subject, material_type, author, description, content, resource_url)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, subject, material_type, author, description, content, resource_url),
    )
    db.commit()
    return int(cursor.lastrowid)


def delete_material(material_id: int) -> bool:
    """Delete a study material along with its ratings, comments, and reports."""
    db = get_db()
    db.execute("DELETE FROM reports WHERE material_id = ?", (material_id,))
    db.execute("DELETE FROM ratings WHERE material_id = ?", (material_id,))
    db.execute("DELETE FROM comments WHERE material_id = ?", (material_id,))
    cursor = db.execute("DELETE FROM materials WHERE id = ?", (material_id,))
    db.commit()
    return cursor.rowcount > 0


def add_rating(material_id: int, score: int) -> None:
    """Save a 1-5 star rating for a material."""
    db = get_db()
    db.execute(
        "INSERT INTO ratings (material_id, score) VALUES (?, ?)",
        (material_id, score),
    )
    db.commit()


def add_comment(material_id: int, author: str, body: str) -> None:
    """Save a student comment on a material."""
    db = get_db()
    db.execute(
        "INSERT INTO comments (material_id, author, body) VALUES (?, ?, ?)",
        (material_id, author, body),
    )
    db.commit()


def create_report(
    material_id: int,
    material_title: str,
    reason: str,
    details: str = "",
    reporter: str = "Anonymous Student",
) -> None:
    """Flag a study material for moderator review."""
    db = get_db()
    db.execute(
        """
        INSERT INTO reports (material_id, material_title, reason, details, reporter, status)
        VALUES (?, ?, ?, ?, ?, 'pending')
        """,
        (material_id, material_title, reason, details, reporter),
    )
    db.commit()


def count_pending_reports() -> int:
    """Return the count of unresolved moderation reports."""
    db = get_db()
    row = db.execute("SELECT COUNT(*) AS cnt FROM reports WHERE status = 'pending'").fetchone()
    return int(row["cnt"]) if row else 0


def list_reports() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (pending_reports, resolved_reports) for the moderation dashboard."""
    db = get_db()
    pending_rows = db.execute(
        """
        SELECT
            r.id,
            r.material_id,
            r.material_title,
            r.reason,
            r.details,
            r.reporter,
            r.status,
            r.created_at,
            m.author AS material_author,
            m.subject AS material_subject
        FROM reports r
        LEFT JOIN materials m ON m.id = r.material_id
        WHERE r.status = 'pending'
        ORDER BY r.id DESC
        """
    ).fetchall()

    resolved_rows = db.execute(
        """
        SELECT
            id,
            material_id,
            material_title,
            reason,
            details,
            reporter,
            status,
            created_at,
            resolved_at
        FROM reports
        WHERE status != 'pending'
        ORDER BY id DESC
        LIMIT 20
        """
    ).fetchall()

    return [dict(r) for r in pending_rows], [dict(r) for r in resolved_rows]


def dismiss_report(report_id: int) -> bool:
    """Dismiss a flagged report without removing the study material."""
    db = get_db()
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    cursor = db.execute(
        """
        UPDATE reports
        SET status = 'dismissed', resolved_at = ?
        WHERE id = ? AND status = 'pending'
        """,
        (now_str, report_id),
    )
    db.commit()
    return cursor.rowcount > 0


def remove_reported_material(report_id: int) -> bool:
    """Remove the flagged study material and mark associated reports as removed."""
    db = get_db()
    report = db.execute(
        "SELECT id, material_id FROM reports WHERE id = ?",
        (report_id,),
    ).fetchone()
    if not report:
        return False

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    material_id = report["material_id"]

    if material_id is not None:
        db.execute(
            """
            UPDATE reports
            SET status = 'removed', resolved_at = ?
            WHERE material_id = ? AND status = 'pending'
            """,
            (now_str, material_id),
        )
        db.execute("DELETE FROM materials WHERE id = ?", (material_id,))
    else:
        db.execute(
            "UPDATE reports SET status = 'removed', resolved_at = ? WHERE id = ?",
            (now_str, report_id),
        )

    db.commit()
    return True


def list_planner_tasks(status_filter: str = "") -> list[dict[str, Any]]:
    """Fetch collaborative study tasks with optional status filtering."""
    db = get_db()
    sql = """
        SELECT
            t.id,
            t.title,
            t.course_name,
            t.deadline,
            t.status,
            t.material_id,
            t.created_at,
            m.title AS material_title,
            m.subject AS material_subject
        FROM planner_tasks t
        LEFT JOIN materials m ON m.id = t.material_id
    """
    params: list[Any] = []
    if status_filter in TASK_STATUSES:
        sql += " WHERE t.status = ?"
        params.append(status_filter)

    sql += """
        ORDER BY
            CASE t.status
                WHEN 'In Progress' THEN 1
                WHEN 'To Do' THEN 2
                WHEN 'Done' THEN 3
                ELSE 4
            END,
            t.deadline ASC,
            t.id DESC
    """
    rows = db.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def get_planner_counts() -> dict[str, int]:
    """Return task counts grouped by status for planner filter tabs."""
    db = get_db()
    rows = db.execute(
        "SELECT status, COUNT(*) AS cnt FROM planner_tasks GROUP BY status"
    ).fetchall()
    counts = {"All": 0, "To Do": 0, "In Progress": 0, "Done": 0}
    for row in rows:
        st = row["status"]
        cnt = int(row["cnt"])
        counts["All"] += cnt
        if st in counts:
            counts[st] = cnt
    return counts


def create_planner_task(
    title: str,
    course_name: str,
    deadline: str,
    status: str,
    material_id: int | None = None,
) -> int:
    """Create a new shared study task/milestone."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO planner_tasks (title, course_name, deadline, status, material_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, course_name, deadline, status, material_id),
    )
    db.commit()
    return int(cursor.lastrowid)


def update_planner_task_status(task_id: int, new_status: str | None = None) -> bool:
    """Set a task status directly, or cycle To Do -> In Progress -> Done -> To Do."""
    db = get_db()
    row = db.execute(
        "SELECT id, status FROM planner_tasks WHERE id = ?",
        (task_id,),
    ).fetchone()
    if not row:
        return False

    if new_status in TASK_STATUSES:
        target_status = new_status
    else:
        cycle = {"To Do": "In Progress", "In Progress": "Done", "Done": "To Do"}
        target_status = cycle.get(row["status"], "To Do")

    db.execute(
        "UPDATE planner_tasks SET status = ? WHERE id = ?",
        (target_status, task_id),
    )
    db.commit()
    return True


def delete_planner_task(task_id: int) -> bool:
    """Delete a planner task by ID."""
    db = get_db()
    cursor = db.execute("DELETE FROM planner_tasks WHERE id = ?", (task_id,))
    db.commit()
    return cursor.rowcount > 0


def build_export_data() -> dict[str, Any]:
    """Collect all study materials and planner tasks in a portable open structure."""
    materials = list_materials()
    for mat in materials:
        mat["comments"] = get_comments(mat["id"])

    tasks = list_planner_tasks()
    return {
        "project": "StudyShare",
        "license": "MIT",
        "sdg_alignment": [
            "UN SDG 4: Quality Education",
            "UN SDG 10: Reduced Inequalities",
        ],
        "exported_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "materials": len(materials),
            "planner_tasks": len(tasks),
        },
        "materials": materials,
        "planner_tasks": tasks,
    }
