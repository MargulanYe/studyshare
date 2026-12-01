"""HTTP routes and view controllers for StudyShare."""

import csv
import io
import json
from urllib.parse import urlparse
from flask import (
    Blueprint,
    Response,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from studyshare.db import MATERIAL_TYPES, REPORT_REASONS, SUBJECTS, TASK_STATUSES
from studyshare.models import (
    add_comment,
    add_rating,
    build_export_data,
    create_material,
    create_planner_task,
    create_report,
    delete_material,
    delete_planner_task,
    dismiss_report,
    get_available_subjects,
    get_comments,
    get_material,
    get_planner_counts,
    list_materials,
    list_planner_tasks,
    list_reports,
    remove_reported_material,
    update_planner_task_status,
)

bp = Blueprint("main", __name__)


def _is_safe_http_url(url: str) -> bool:
    """Allow only empty URLs or valid http/https links to prevent unsafe schemes."""
    if not url:
        return True
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


@bp.route("/")
def index():
    """Study Materials Hub: browse, search by keyword, and filter by subject."""
    search_query = request.args.get("q", "").strip()
    selected_subject = request.args.get("subject", "").strip()
    materials = list_materials(search_query=search_query, subject=selected_subject)
    subjects = get_available_subjects()
    return render_template(
        "index.html",
        materials=materials,
        subjects=subjects,
        search_query=search_query,
        selected_subject=selected_subject,
    )


@bp.route("/materials/<int:material_id>")
def material_detail(material_id: int):
    """View full study material notes, ratings, comments, and reporting controls."""
    material = get_material(material_id)
    if material is None:
        abort(404)
    comments = get_comments(material_id)
    return render_template(
        "material_detail.html",
        material=material,
        comments=comments,
        report_reasons=REPORT_REASONS,
    )


@bp.route("/materials/<int:material_id>/rate", methods=["POST"])
def rate_material(material_id: int):
    """Submit a 1-5 star rating on a study material."""
    material = get_material(material_id)
    if material is None:
        abort(404)

    raw_score = request.form.get("score", "").strip()
    try:
        score = int(raw_score)
    except ValueError:
        score = 0

    if 1 <= score <= 5:
        add_rating(material_id, score)
        flash(f"Thank you! Your {score}-star rating was recorded.", "success")
    else:
        flash("Please choose a valid rating between 1 and 5 stars.", "error")

    return redirect(url_for("main.material_detail", material_id=material_id))


@bp.route("/materials/<int:material_id>/comment", methods=["POST"])
def comment_material(material_id: int):
    """Post a peer review or study comment on a material."""
    material = get_material(material_id)
    if material is None:
        abort(404)

    author = request.form.get("author", "").strip() or "Anonymous Student"
    body = request.form.get("body", "").strip()

    if not body:
        flash("Comment text cannot be empty.", "error")
    elif len(body) > 2000:
        flash("Comment must be 2,000 characters or fewer.", "error")
    else:
        add_comment(material_id, author[:60], body)
        flash("Your comment has been posted.", "success")

    return redirect(url_for("main.material_detail", material_id=material_id))


@bp.route("/materials/<int:material_id>/report", methods=["POST"])
def report_material(material_id: int):
    """Flag a material for moderator review under our 'Do No Harm' policy."""
    material = get_material(material_id)
    if material is None:
        abort(404)

    valid_reason_keys = {key for key, _label in REPORT_REASONS}
    reason = request.form.get("reason", "").strip()
    details = request.form.get("details", "").strip()
    reporter = request.form.get("reporter", "").strip() or "Anonymous Student"

    if reason not in valid_reason_keys:
        flash("Please select a valid report reason.", "error")
        return redirect(url_for("main.material_detail", material_id=material_id))

    create_report(
        material_id=material_id,
        material_title=material["title"],
        reason=reason,
        details=details[:1000],
        reporter=reporter[:60],
    )
    flash(
        "Content flagged for moderator review. Thank you for helping keep StudyShare safe.",
        "warning",
    )
    return redirect(url_for("main.material_detail", material_id=material_id))


@bp.route("/materials/<int:material_id>/delete", methods=["POST"])
def remove_material(material_id: int):
    """Delete a study material and redirect back to the Materials Hub."""
    if not delete_material(material_id):
        abort(404)
    flash("Study material deleted.", "success")
    return redirect(url_for("main.index"))


@bp.route("/upload", methods=["GET", "POST"])
def upload():
    """Form to share a new study material with the student community."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subject = request.form.get("subject", "").strip()
        material_type = request.form.get("material_type", "Lecture Notes").strip()
        author = request.form.get("author", "").strip()
        description = request.form.get("description", "").strip()
        resource_url = request.form.get("resource_url", "").strip()
        content = request.form.get("content", "").strip()

        if material_type not in MATERIAL_TYPES:
            material_type = "Lecture Notes"

        # Allow uploading with either detailed notes, a resource link, or both
        if not content and resource_url:
            content = f"External study resource shared by {author or 'student'}: {resource_url}"

        errors: list[str] = []
        if not title:
            errors.append("Title is required.")
        if not subject:
            errors.append("Subject is required.")
        if not author:
            errors.append("Author nickname is required.")
        if not description:
            errors.append("Short description is required.")
        if not content and not resource_url:
            errors.append("Please provide study notes or an external resource URL.")
        if not _is_safe_http_url(resource_url):
            errors.append("Resource link must start with http:// or https://.")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template(
                "upload.html",
                subjects=SUBJECTS,
                material_types=MATERIAL_TYPES,
                form_data=request.form,
            )

        new_id = create_material(
            title=title[:150],
            subject=subject[:60],
            material_type=material_type,
            author=author[:60],
            description=description[:400],
            content=content,
            resource_url=resource_url[:500],
        )
        flash("Study material published! It is now live in the catalog.", "success")
        return redirect(url_for("main.material_detail", material_id=new_id))

    return render_template(
        "upload.html",
        subjects=SUBJECTS,
        material_types=MATERIAL_TYPES,
        form_data={},
    )


@bp.route("/planner", methods=["GET", "POST"])
def planner():
    """Collaborative Study Planner for shared course milestones and linked materials."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        course_name = request.form.get("course_name", "").strip()
        deadline = request.form.get("deadline", "").strip()
        status = request.form.get("status", "To Do").strip()
        raw_material_id = request.form.get("material_id", "").strip()

        if status not in TASK_STATUSES:
            status = "To Do"

        material_id: int | None = None
        if raw_material_id:
            try:
                candidate_id = int(raw_material_id)
                if get_material(candidate_id) is not None:
                    material_id = candidate_id
            except ValueError:
                material_id = None

        if not title or not course_name or not deadline:
            flash("Task title, course name, and deadline date are required.", "error")
        else:
            create_planner_task(
                title=title[:150],
                course_name=course_name[:100],
                deadline=deadline[:30],
                status=status,
                material_id=material_id,
            )
            flash("Study milestone added to the shared planner.", "success")
            return redirect(url_for("main.planner"))

    status_filter = request.args.get("status", "").strip()
    if status_filter not in TASK_STATUSES:
        status_filter = ""

    tasks = list_planner_tasks(status_filter=status_filter)
    counts = get_planner_counts()
    materials = list_materials()
    return render_template(
        "planner.html",
        tasks=tasks,
        counts=counts,
        materials=materials,
        statuses=TASK_STATUSES,
        status_filter=status_filter,
    )


@bp.route("/planner/<int:task_id>/status", methods=["POST"])
def change_task_status(task_id: int):
    """Toggle or set a planner task status."""
    new_status = request.form.get("status", "").strip() or None
    current_filter = request.form.get("current_filter", "").strip()
    updated = update_planner_task_status(task_id, new_status=new_status)
    if updated:
        flash("Task status updated.", "success")
    else:
        flash("Planner task not found.", "error")

    if current_filter in TASK_STATUSES:
        return redirect(url_for("main.planner", status=current_filter))
    return redirect(url_for("main.planner"))


@bp.route("/planner/<int:task_id>/delete", methods=["POST"])
def remove_task(task_id: int):
    """Delete a study task from the planner."""
    current_filter = request.form.get("current_filter", "").strip()
    if delete_planner_task(task_id):
        flash("Study task removed.", "success")
    else:
        flash("Planner task not found.", "error")

    if current_filter in TASK_STATUSES:
        return redirect(url_for("main.planner", status=current_filter))
    return redirect(url_for("main.planner"))


@bp.route("/moderation")
def moderation():
    """Maintainer moderation queue ('Do No Harm' & Code of Conduct enforcement)."""
    pending_reports, resolved_reports = list_reports()
    return render_template(
        "moderation.html",
        pending_reports=pending_reports,
        resolved_reports=resolved_reports,
    )


@bp.route("/moderation/<int:report_id>/dismiss", methods=["POST"])
def moderation_dismiss(report_id: int):
    """Dismiss a content report and keep the material published."""
    if dismiss_report(report_id):
        flash("Report dismissed. The study material remains in the catalog.", "success")
    else:
        flash("Report not found or already resolved.", "error")
    return redirect(url_for("main.moderation"))


@bp.route("/moderation/<int:report_id>/remove", methods=["POST"])
def moderation_remove(report_id: int):
    """Remove a flagged material from the platform."""
    if remove_reported_material(report_id):
        flash("Flagged material has been removed from StudyShare.", "warning")
    else:
        flash("Report not found.", "error")
    return redirect(url_for("main.moderation"))


@bp.route("/privacy")
def privacy():
    """Display privacy, data minimization, and open-data portability summary."""
    return render_template("privacy.html")


@bp.route("/export/json")
def export_json():
    """Download all study materials and planner tasks as open JSON."""
    payload = build_export_data()
    json_bytes = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
    return Response(
        json_bytes,
        status=200,
        mimetype="application/json",
        headers={
            "Content-Disposition": 'attachment; filename="studyshare_export.json"'
        },
    )


@bp.route("/export/csv")
def export_csv():
    """Download all study materials and planner tasks as open CSV."""
    payload = build_export_data()
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "record_type",
            "id",
            "title",
            "subject_or_course",
            "author",
            "type_or_status",
            "deadline",
            "avg_rating",
            "comment_count",
            "description",
            "resource_url",
            "linked_material",
            "created_at",
        ]
    )

    for mat in payload["materials"]:
        writer.writerow(
            [
                "material",
                mat["id"],
                mat["title"],
                mat["subject"],
                mat["author"],
                mat["material_type"],
                "",
                mat["avg_rating"],
                mat["comment_count"],
                mat["description"],
                mat["resource_url"],
                "",
                mat["created_at"],
            ]
        )

    for task in payload["planner_tasks"]:
        writer.writerow(
            [
                "planner_task",
                task["id"],
                task["title"],
                task["course_name"],
                "",
                task["status"],
                task["deadline"],
                "",
                "",
                "",
                "",
                task.get("material_title") or "",
                task["created_at"],
            ]
        )

    csv_bytes = buffer.getvalue().encode("utf-8")
    return Response(
        csv_bytes,
        status=200,
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="studyshare_export.csv"'
        },
    )
