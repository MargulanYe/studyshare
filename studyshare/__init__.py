"""StudyShare Flask application factory."""

import os
import re
from typing import Any
from flask import Flask, render_template
from markupsafe import Markup, escape
from studyshare.db import close_db, init_db_and_seed, resolve_sqlite_path
from studyshare.models import count_pending_reports
from studyshare.routes import bp as main_bp


def format_study_notes(raw_text: str) -> Markup:
    """Safely render lightweight markdown-style headings, lists, and bold text."""
    if not raw_text:
        return Markup("")

    def _inline(text: str) -> str:
        escaped = str(escape(text))
        return re.sub(r"\*\*(.+?)\*\*", r'<strong class="font-semibold text-slate-900">\1</strong>', escaped)

    html_parts: list[str] = []
    in_list = False

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            continue

        if line.startswith("## "):
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            heading = _inline(line[3:].strip())
            html_parts.append(
                f'<h3 class="text-lg font-bold text-slate-900 mt-5 mb-2 first:mt-0">{heading}</h3>'
            )
        elif line.startswith("- ") or line.startswith("* "):
            if not in_list:
                html_parts.append('<ul class="list-disc pl-5 space-y-1.5 text-slate-700 my-2">')
                in_list = True
            html_parts.append(f"<li>{_inline(line[2:].strip())}</li>")
        else:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            html_parts.append(f'<p class="text-slate-700 leading-relaxed my-2">{_inline(line)}</p>')

    if in_list:
        html_parts.append("</ul>")

    return Markup("\n".join(html_parts))


def _load_dotenv_if_present(base_dir: str) -> None:
    """Lightweight .env loader using Python's standard library (zero extra dependencies)."""
    env_path = os.path.join(base_dir, ".env")
    if not os.path.isfile(env_path):
        return
    with open(env_path, encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Create and configure the StudyShare Flask web application."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    _load_dotenv_if_present(base_dir)

    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "templates"),
        static_folder=os.path.join(base_dir, "static"),
        instance_path=os.path.join(base_dir, "instance"),
    )

    default_db_path = os.path.join(app.instance_path, "studyshare.db")
    database_path = resolve_sqlite_path(
        os.environ.get("DATABASE_URL", ""),
        default_db_path,
    )

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "studyshare-open-source-dev-key"),
        DATABASE=database_path,
    )

    if test_config is not None:
        app.config.update(test_config)
        if "DATABASE_URL" in test_config and "DATABASE" not in test_config:
            app.config["DATABASE"] = resolve_sqlite_path(
                test_config["DATABASE_URL"],
                default_db_path,
            )

    app.teardown_appcontext(close_db)
    app.register_blueprint(main_bp)
    app.jinja_env.filters["study_notes"] = format_study_notes

    @app.context_processor
    def inject_global_context() -> dict[str, Any]:
        return {
            "pending_reports_count": count_pending_reports(),
        }

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    with app.app_context():
        init_db_and_seed()

    return app
