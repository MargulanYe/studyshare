# StudyShare

[![CI](https://github.com/MargulanYe/studyshare/actions/workflows/ci.yml/badge.svg)](https://github.com/MargulanYe/studyshare/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Status:** Working MVP prototype (educational project)

## Project Description

**StudyShare** is a free, open-source web platform where university students find, share, review and plan around study materials. Students can publish lecture notes, cheat sheets and exam guides, rate and comment on them, and organise shared study milestones in a collaborative planner. A community moderation queue keeps content safe, and all data can be exported in open formats.

**Who it is for:** university students, especially those who cannot afford paid study platforms, and student groups who want a simple tool they can host themselves.

## Problem & Solution

**Problem.** Good study materials are scattered across chats, private drives and paid platforms. Students with fewer financial resources or weaker networks often lose access to them, and existing tools lock their data into proprietary services.

**Solution.** StudyShare offers one free, self-hostable place for:
- a searchable **Study Materials Hub** (filter by subject, keyword search);
- **ratings and peer comments** so quality materials rise to the top;
- a **Collaborative Study Planner** linking deadlines to materials;
- **moderation** (report, review, dismiss or remove content);
- **open data export** (JSON and CSV) so nobody is locked in.

## UN SDG Alignment

- **SDG 4: Quality Education.** Target **4.5** (equal access to education for vulnerable groups) and target **4.c** (more qualified teachers and better learning support): free access to peer-made learning resources.
- **SDG 10: Reduced Inequalities.** Lowers the financial barrier to study materials so access does not depend on income.

## Digital Public Good (DPG) Principles

| DPG principle | How StudyShare addresses it |
|---|---|
| Relevance to SDGs | Directly supports SDG 4 and SDG 10 (see above) |
| Open license | [MIT License](LICENSE), OSI-approved |
| Platform independence | Plain Flask + SQLite, no proprietary APIs; runs anywhere via Docker or Python |
| Open data / standards | Full export as JSON and CSV |
| Documentation | Installation guide, privacy notes, contributing guide |
| Privacy | Data minimisation: no accounts, no tracking, no third-party analytics ([docs/privacy.md](docs/privacy.md)) |
| Do no harm | [Code of Conduct](CODE_OF_CONDUCT.md) plus a built-in report and moderation workflow |
| Community / ownership | Public repo, contribution guide, issue and pull request workflow |

## Key Features

- **Study Materials Hub**: upload notes with simple formatting, search and filter by subject
- **Ratings and comments** on every material
- **Collaborative Study Planner**: shared tasks with course, deadline, status (To Do / In Progress / Done) and optional linked material
- **Moderation queue**: report spam, harmful content or plagiarism; maintainers dismiss or remove
- **JSON / CSV export** at `/export/json` and `/export/csv`
- **Privacy page** at `/privacy`

## Quick Start

### Option A: Docker (any OS)

```bash
git clone https://github.com/MargulanYe/studyshare.git
cd studyshare
docker compose up --build
```

Open <http://localhost:8000>. Data is stored in a Docker volume and survives restarts.

### Option B: Local Python

```bash
git clone https://github.com/MargulanYe/studyshare.git
cd studyshare
python -m venv venv
# Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open <http://localhost:8000>. The database is created and filled with demo data on first run.

### Run tests

```bash
pip install -r requirements-dev.txt
pytest
```

Full details: [docs/installation.md](docs/installation.md).

## Prototype Screenshots

<!-- Replace the placeholders below with real screenshots (put images in docs/images/) -->
| Study Materials Hub | Collaborative Study Planner | Moderation Queue |
|---|---|---|
| _screenshot_ | _screenshot_ | _screenshot_ |

## Documentation

- [Installation guide](docs/installation.md)
- [Privacy and data security](docs/privacy.md)
- [Contributing](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## Market and Competitor Analysis

### SWOT

| | Helpful | Harmful |
|---|---|---|
| **Internal** | **Strengths:** free and open source; self-hostable; no account or tracking; open JSON/CSV export; built-in moderation; planner linked to materials | **Weaknesses:** small MVP; no user accounts or login; moderation page is not access-protected yet; SQLite limits large-scale use; small team |
| **External** | **Opportunities:** universities and student clubs want free tools; growing interest in open education resources; easy to extend with contributors | **Threats:** established platforms with large user bases; risk of low-quality or copyrighted uploads; sustainability depends on volunteers |

### Positioning vs. alternatives

| Tool | What it does well | Where StudyShare differs |
|---|---|---|
| Google Drive / shared folders | Easy file sharing | No ratings, search by subject, planner or moderation; data stays in a proprietary service |
| Notion | Flexible notes and planning | Proprietary and account-based; not a public, reviewable study catalog |
| Quizlet | Popular flashcards and study sets | Proprietary; many features depend on paid plans; no open data export |
| Paywalled study-document sites | Large document libraries | Access often depends on payment or uploads; StudyShare is free and open |

**Positioning:** StudyShare is the **free, open and self-hostable** study-sharing tool that puts students and data portability first.

## How to Contribute

1. Open or pick an **Issue** describing the change.
2. Create a branch: `git checkout -b feature/short-description`.
3. Make small, clear commits and run `pytest`.
4. Push and open a **Pull Request** that references the issue (for example `Closes #3`).
5. A teammate reviews, CI must pass, then the PR is merged into `main`.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) and follow the [Code of Conduct](CODE_OF_CONDUCT.md). Dependabot automatically proposes dependency updates (pip, Docker, GitHub Actions).

## License Explanation

StudyShare is released under the **MIT License**. We chose it because it is:
- **permissive**: anyone can use, copy, modify and redistribute the code, including in other projects and institutions;
- **OSI-approved** and accepted for Digital Public Goods;
- **simple and well understood**, which lowers the barrier for new contributors;
- compatible with our goal of platform independence and wide reuse, unlike copyleft licenses (GPL/AGPL), which would require derivative works to stay open under the same terms.

The only condition is keeping the copyright and license notice. See [LICENSE](LICENSE).

## Team Roles & Contributions ("No Aura Club")

| Member | Role and contributions |
|---|---|
| **Maximov Arlan** | Core MVP prototype: Flask backend, SQLite models, Study Materials hub, Collaborative Study Planner, moderation and JSON/CSV export UI; DPG and concept analysis |
| **Yezhekhan Margulan** | Repository setup and architecture; Docker and docker-compose; Dependabot and GitHub Actions CI; automated tests; open-source governance docs (LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, privacy and installation docs, README) |

## AI Usage Disclosure

AI tools were used in this project:
- **Google Antigravity / Gemini**: scaffolding parts of the prototype code, refining documentation wording and structuring project files.
- **Claude (Anthropic)**: drafting the Docker, CI, Dependabot and pytest configuration, and drafting README and installation documentation, plus explaining GitHub workflow steps.

All AI output was reviewed, tested and adjusted by the team. Architectural choices, code review, running the tests and CI, and the DPG analysis were done by the team members.
