"""Initial university study materials and collaborative tasks for first-run seeding."""

import sqlite3


INITIAL_MATERIALS = [
    {
        "title": "Algorithms & Big-O Complexity Cheat Sheet",
        "subject": "Computer Science",
        "material_type": "Cheat Sheet",
        "author": "arlan_m",
        "description": "Quick visual summary of sorting, graph traversal (BFS/DFS, Dijkstra), hash tables, and recurrence relations for midterm prep.",
        "resource_url": "https://opendsa-server.cs.vt.edu/",
        "content": (
            "## Asymptotic Growth Rates\n"
            "- **O(1)** — Direct array indexing, hash table average lookup\n"
            "- **O(log n)** — Binary search, balanced BST operations\n"
            "- **O(n log n)** — Merge sort, Heap sort, Quick sort (average)\n"
            "- **O(V + E)** — Breadth-First Search (BFS) and Depth-First Search (DFS)\n\n"
            "## Sorting Comparison\n"
            "1. **Merge Sort**: Stable, guaranteed O(n log n) time, requires O(n) auxiliary space.\n"
            "2. **Quick Sort**: In-place partitioning, O(n log n) expected time, O(n^2) worst case without randomized pivot.\n"
            "3. **Heap Sort**: In-place O(1) extra space, guaranteed O(n log n), not stable.\n\n"
            "## Exam Tip: Master Theorem\n"
            "For T(n) = a T(n/b) + f(n), compare f(n) against n^(log_b a) to classify divide-and-conquer recurrences quickly."
        ),
        "ratings": [5, 5, 4],
        "comments": [
            ("margulan_y", "Saved me right before the quiz on recurrence relations. Clear comparison of Merge vs Heap sort!"),
            ("dana_cs", "Could we also add Bellman-Ford negative cycle notes next week?"),
        ],
    },
    {
        "title": "Linear Algebra: Eigenvalues, SVD & Matrix Decompositions",
        "subject": "Mathematics",
        "material_type": "Lecture Notes",
        "author": "aina_math",
        "description": "Step-by-step worked examples covering characteristic polynomials, diagonalization, orthogonal projections, and Singular Value Decomposition.",
        "resource_url": "https://textbooks.math.gatech.edu/ila/",
        "content": (
            "## 1. Eigenvalues and Eigenvectors\n"
            "Given a square matrix A, a nonzero vector v is an eigenvector if Av = lambda * v.\n"
            "- Solve det(A - lambda * I) = 0 to find the characteristic roots.\n"
            "- Substitute each eigenvalue back into (A - lambda * I)v = 0 to find the eigenspace.\n\n"
            "## 2. Diagonalization Criterion\n"
            "An n x n matrix is diagonalizable (A = P D P^-1) if and only if the sum of geometric multiplicities equals n.\n"
            "Real symmetric matrices are always orthogonally diagonalizable: A = Q Lambda Q^T.\n\n"
            "## 3. Singular Value Decomposition (SVD)\n"
            "Every m x n matrix factors as A = U Sigma V^T where singular values sigma_i = sqrt(lambda_i(A^T A)).\n"
            "Widely used in low-rank approximation, PCA, and numerical stability."
        ),
        "ratings": [5, 5],
        "comments": [
            ("timur_k", "The note about real symmetric matrices always having orthogonal eigenvectors finally clicked for me."),
        ],
    },
    {
        "title": "Digital Public Goods, Licensing & Open Source Governance Guide",
        "subject": "Open Source",
        "material_type": "Exam Guide",
        "author": "margulan_y",
        "description": "Comprehensive study guide on permissive vs. copyleft licenses, the DPG 9-indicator standard, UN SDG 4/10 alignment, and community safety.",
        "resource_url": "https://digitalpublicgoods.net/standard/",
        "content": (
            "## Permissive vs. Copyleft Open Licenses\n"
            "- **Permissive (MIT, Apache 2.0, BSD)**: Allows reuse, modification, and redistribution with minimal restrictions as long as copyright/license notices remain intact.\n"
            "- **Copyleft (GPLv3, AGPLv3)**: Derivative works must be distributed under the same open license terms.\n\n"
            "## Digital Public Goods (DPG) Core Pillars\n"
            "1. **Relevance to Sustainable Development Goals** (e.g., SDG 4 Quality Education & SDG 10 Reduced Inequalities).\n"
            "2. **Platform Independence**: No lock-in to proprietary SaaS APIs; open data export formats (JSON, CSV).\n"
            "3. **Privacy & Do No Harm**: Data minimization, zero invasive tracking, clear Code of Conduct, and active content moderation.\n\n"
            "## Healthy Repository Checklist\n"
            "Always include README.md, LICENSE, CONTRIBUTING.md, CODE_OF_CONDUCT.md, automated dependency updates, and reproducible setup."
        ),
        "ratings": [5, 5, 5],
        "comments": [
            ("arlan_m", "Essential summary for our Introduction to Open Source Development final defense!"),
            ("ali_dev", "Love the breakdown of DPG platform independence and open data portability."),
        ],
    },
    {
        "title": "Relational Databases: SQL Joins, Normalization (1NF–BCNF) & ACID",
        "subject": "Databases",
        "material_type": "Cheat Sheet",
        "author": "sanzhar_db",
        "description": "Practical reference covering INNER/LEFT joins, functional dependencies, Boyce-Codd Normal Form, B-Tree indexing, and transaction isolation.",
        "resource_url": "https://use-the-index-luke.com/",
        "content": (
            "## Normal Forms Summary\n"
            "- **1NF**: Atomic column values; no repeating groups.\n"
            "- **2NF**: 1NF + no partial dependency of non-prime attributes on part of a candidate key.\n"
            "- **3NF**: 2NF + no transitive dependencies (every X -> A has X as superkey or A prime).\n"
            "- **BCNF**: For every nontrivial functional dependency X -> Y, X must be a superkey.\n\n"
            "## ACID Properties\n"
            "- **Atomicity**: All statements in a transaction succeed or roll back together.\n"
            "- **Consistency**: Schema constraints and foreign keys hold before and after transactions.\n"
            "- **Isolation**: Concurrent transactions do not corrupt intermediate states.\n"
            "- **Durability**: Committed writes survive crashes via write-ahead logging (WAL)."
        ),
        "ratings": [4, 5],
        "comments": [
            ("nargiz_s", "Super helpful distinction between 3NF and BCNF right before lab 6."),
        ],
    },
    {
        "title": "Machine Learning Foundations: Bias-Variance, Cross-Validation & Metrics",
        "subject": "Machine Learning",
        "material_type": "Lecture Notes",
        "author": "kamila_ml",
        "description": "Clear lecture synthesis on overfitting vs. underfitting, L1/L2 regularization, k-fold cross-validation, and Precision/Recall/F1 trade-offs.",
        "resource_url": "https://scikit-learn.org/stable/user_guide.html",
        "content": (
            "## Bias-Variance Trade-off\n"
            "Expected test error decomposes into Bias^2 + Variance + Irreducible Noise:\n"
            "- **High Bias (Underfitting)**: Model too simple; high training and validation error.\n"
            "- **High Variance (Overfitting)**: Memorizes training noise; low training error but high validation error.\n\n"
            "## Regularization\n"
            "- **Ridge (L2)**: Penalizes squared weights; shrinks correlated features smoothly.\n"
            "- **Lasso (L1)**: Penalizes absolute weights; produces sparse models via feature selection.\n\n"
            "## Evaluation Metrics for Imbalanced Data\n"
            "Never rely on raw accuracy alone when classes are skewed. Track Precision = TP/(TP+FP), Recall = TP/(TP+FN), and their harmonic mean F1."
        ),
        "ratings": [5, 4, 5],
        "comments": [
            ("daniyar_ai", "Great reminder on why accuracy misleads on imbalanced medical/fraud datasets."),
        ],
    },
    {
        "title": "Discrete Mathematics & Proof Techniques Exam Workbook",
        "subject": "Mathematics",
        "material_type": "Exam Guide",
        "author": "yerassyl_t",
        "description": "Structured templates for direct proofs, contraposition, proof by contradiction, strong mathematical induction, and modular arithmetic.",
        "resource_url": "https://discrete.openmathbooks.org/dmoi3.html",
        "content": (
            "## Core Proof Templates\n"
            "1. **Contrapositive**: To prove P => Q, assume NOT Q and derive NOT P.\n"
            "2. **Contradiction**: Assume P and NOT Q simultaneously, then derive a logical impossibility (e.g., sqrt(2) is irrational).\n"
            "3. **Strong Induction**:\n"
            "   - Base case: Verify P(n_0).\n"
            "   - Inductive step: Assume P(k) holds for all n_0 <= k <= m, then prove P(m + 1).\n\n"
            "## Modular Arithmetic Essentials\n"
            "- a === b (mod m) iff m divides (a - b).\n"
            "- Modular inverse a^-1 mod m exists if and only if gcd(a, m) = 1 (compute via Extended Euclidean Algorithm)."
        ),
        "ratings": [4, 5],
        "comments": [
            ("aina_math", "Well organized! The strong induction template matches our rubric."),
        ],
    },
]


INITIAL_TASKS = [
    {
        "title": "Review DPG 9 Indicators & Open License Compatibility",
        "course_name": "Intro to Open Source Development",
        "deadline": "2026-12-08",
        "status": "In Progress",
        "material_index": 2,
    },
    {
        "title": "Solve 10 Recurrence Relations & Graph Traversal Problems",
        "course_name": "Algorithms & Data Structures",
        "deadline": "2026-12-11",
        "status": "To Do",
        "material_index": 0,
    },
    {
        "title": "Normalize University Schema to BCNF for Group Project",
        "course_name": "Database Systems",
        "deadline": "2026-12-05",
        "status": "Done",
        "material_index": 3,
    },
    {
        "title": "Compare L1 vs L2 Regularization on Validation Split",
        "course_name": "Applied Machine Learning",
        "deadline": "2026-12-15",
        "status": "To Do",
        "material_index": 4,
    },
]


def seed_if_empty(db: sqlite3.Connection) -> None:
    """Populate initial study materials and planner tasks if the catalog is empty."""
    existing_count = db.execute("SELECT COUNT(*) FROM materials").fetchone()[0]
    if existing_count > 0:
        return

    material_ids: list[int] = []
    for item in INITIAL_MATERIALS:
        cursor = db.execute(
            """
            INSERT INTO materials (title, subject, material_type, author, description, content, resource_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["title"],
                item["subject"],
                item["material_type"],
                item["author"],
                item["description"],
                item["content"],
                item["resource_url"],
            ),
        )
        material_id = cursor.lastrowid
        material_ids.append(material_id)

        for score in item["ratings"]:
            db.execute(
                "INSERT INTO ratings (material_id, score) VALUES (?, ?)",
                (material_id, score),
            )

        for comment_author, body in item["comments"]:
            db.execute(
                "INSERT INTO comments (material_id, author, body) VALUES (?, ?, ?)",
                (material_id, comment_author, body),
            )

    for task in INITIAL_TASKS:
        linked_id = material_ids[task["material_index"]] if task["material_index"] is not None else None
        db.execute(
            """
            INSERT INTO planner_tasks (title, course_name, deadline, status, material_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                task["title"],
                task["course_name"],
                task["deadline"],
                task["status"],
                linked_id,
            ),
        )

    db.commit()
