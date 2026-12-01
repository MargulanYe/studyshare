"""Automated tests for the StudyShare Flask application."""

import csv
import io
import json

import pytest

from studyshare import create_app
from studyshare.models import count_pending_reports, get_material, list_materials


@pytest.fixture()
def app(tmp_path):
    """Create an app that uses a temporary SQLite file (auto-seeded with demo data)."""
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test_studyshare.db"),
        }
    )


@pytest.fixture()
def client(app):
    return app.test_client()


def test_homepage_loads(client):
    response = client.get("/")
    assert response.status_code == 200


def test_planner_loads(client):
    response = client.get("/planner")
    assert response.status_code == 200


def test_moderation_and_privacy_pages_load(client):
    assert client.get("/moderation").status_code == 200
    assert client.get("/privacy").status_code == 200


def test_unknown_material_returns_404(client):
    response = client.get("/materials/99999")
    assert response.status_code == 404


def test_export_json_is_valid(client):
    response = client.get("/export/json")
    assert response.status_code == 200
    assert response.mimetype == "application/json"

    data = json.loads(response.data)
    assert data["project"] == "StudyShare"
    assert data["license"] == "MIT"
    assert data["counts"]["materials"] == len(data["materials"])
    assert data["counts"]["planner_tasks"] == len(data["planner_tasks"])
    assert len(data["materials"]) > 0


def test_export_csv_has_header_and_rows(client):
    response = client.get("/export/csv")
    assert response.status_code == 200
    assert response.mimetype == "text/csv"

    rows = list(csv.reader(io.StringIO(response.data.decode("utf-8"))))
    assert rows[0][0] == "record_type"
    assert any(row[0] == "material" for row in rows[1:])
    assert any(row[0] == "planner_task" for row in rows[1:])


def test_create_material(client, app):
    response = client.post(
        "/upload",
        data={
            "title": "Pytest Study Notes",
            "subject": "Computer Science",
            "material_type": "Cheat Sheet",
            "author": "tester",
            "description": "Notes created by an automated test.",
            "content": "## Testing\n- Tests keep the project healthy",
        },
    )
    # Successful upload redirects to the new material page
    assert response.status_code == 302
    assert "/materials/" in response.headers["Location"]

    with app.app_context():
        found = list_materials(search_query="Pytest Study Notes")
    assert len(found) == 1
    assert found[0]["author"] == "tester"


def test_upload_rejects_unsafe_url(client, app):
    response = client.post(
        "/upload",
        data={
            "title": "Bad Link Material",
            "subject": "Open Source",
            "material_type": "Lecture Notes",
            "author": "tester",
            "description": "Should be rejected.",
            "resource_url": "javascript:alert(1)",
        },
    )
    # Validation error re-renders the form instead of redirecting
    assert response.status_code == 200

    with app.app_context():
        assert list_materials(search_query="Bad Link Material") == []


def test_report_material_creates_pending_report(client, app):
    with app.app_context():
        before = count_pending_reports()
        material_id = list_materials()[0]["id"]

    response = client.post(
        f"/materials/{material_id}/report",
        data={"reason": "spam", "details": "Automated test report"},
    )
    assert response.status_code == 302

    with app.app_context():
        assert count_pending_reports() == before + 1


def test_report_with_invalid_reason_is_ignored(client, app):
    with app.app_context():
        before = count_pending_reports()
        material_id = list_materials()[0]["id"]

    client.post(f"/materials/{material_id}/report", data={"reason": "nonsense"})

    with app.app_context():
        assert count_pending_reports() == before


def test_planner_task_can_be_created(client):
    response = client.post(
        "/planner",
        data={
            "title": "Write pytest tests",
            "course_name": "Intro to Open Source Development",
            "deadline": "2026-12-20",
            "status": "To Do",
        },
    )
    assert response.status_code == 302

    page = client.get("/planner")
    assert b"Write pytest tests" in page.data


def test_delete_material_removes_from_db_and_returns_404_afterward(client, app):
    with app.app_context():
        material_id = list_materials()[0]["id"]

    # Add a report on this material to verify related rows are cleaned up cleanly
    client.post(
        f"/materials/{material_id}/report",
        data={"reason": "spam", "details": "Report before deletion"},
    )

    response = client.post(f"/materials/{material_id}/delete")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with app.app_context():
        assert get_material(material_id) is None
        assert count_pending_reports() == 0

    assert client.get(f"/materials/{material_id}").status_code == 404
    assert client.post(f"/materials/{material_id}/delete").status_code == 404
