"""
Subject Library API for DEVANTRA AI.

Three read-only endpoints. Only VERIFIED records are ever returned.

  GET /api/library/subjects                  -> every subject with its status
  GET /api/library/subjects/{name}/topics    -> the topics (and records) of one subject
  GET /api/library/topics/{id}               -> one verified record in full

Add to app.py with:  python patch_library.py
"""

from fastapi import APIRouter, HTTPException

from knowledge_db import get_connection

router = APIRouter(prefix="/api/library")

BRANCH = "ECE"

# The ECE subject catalog. A subject is listed even before it has content;
# it only shows as "available" once it has at least one verified record.
ECE_CATALOG = [
    "Electronic Devices and Circuits",
    "Digital Electronics",
    "Network Analysis",
    "Signals and Systems",
    "Analog Communications",
    "Digital Communications",
    "Analog Circuits",
    "Microprocessors",
    "Microcontrollers",
    "Embedded Systems",
    "VLSI Design",
    "Digital Signal Processing",
    "Control Systems",
    "Electromagnetic Waves and Transmission Lines",
    "Linear and Digital IC Applications",
    "Communication Systems",
    "Antennas and Wave Propagation",
    "Computer Architecture and Organization",
]


def _rows(sql, params=()):
    cur = get_connection().execute(sql, params)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


@router.get("/subjects")
def list_subjects():
    found = {
        r["subject"]: int(r["verified"] or 0)
        for r in _rows(
            "SELECT subject, "
            "SUM(CASE WHEN verification_status = 'verified' THEN 1 ELSE 0 END) AS verified "
            "FROM knowledge_chunks GROUP BY subject"
        )
    }

    subjects = []
    for name in ECE_CATALOG:
        count = found.get(name, 0)
        subjects.append({
            "name": name,
            "branch": BRANCH,
            "verified": count,
            "status": "available" if count else "soon",
        })

    # Any other subject that already has verified records is shown too.
    for name, count in found.items():
        if name not in ECE_CATALOG and count:
            subjects.append({
                "name": name,
                "branch": BRANCH,
                "verified": count,
                "status": "available",
            })

    return {"branch": BRANCH, "subjects": subjects}


@router.get("/subjects/{name}/topics")
def subject_topics(name: str):
    rows = _rows(
        "SELECT id, topic, subtopic, title, source_title, source_page "
        "FROM knowledge_chunks "
        "WHERE subject = ? AND verification_status = 'verified' "
        "ORDER BY id",
        (name,),
    )

    known = name in ECE_CATALOG or bool(rows)
    if not known:
        raise HTTPException(status_code=404, detail="Subject not found")

    groups = []
    index = {}
    for r in rows:
        topic = r["topic"] or "General"
        if topic not in index:
            index[topic] = len(groups)
            groups.append({"topic": topic, "items": []})
        groups[index[topic]]["items"].append({
            "id": r["id"],
            "title": r["title"],
            "subtopic": r["subtopic"],
            "source_title": r["source_title"],
            "source_page": r["source_page"],
        })

    return {
        "subject": name,
        "branch": BRANCH,
        "status": "available" if rows else "soon",
        "count": len(rows),
        "topics": groups,
    }


@router.get("/topics/{chunk_id}")
def topic_detail(chunk_id: int):
    rows = _rows(
        "SELECT id, subject, branch, topic, subtopic, title, content, "
        "source_title, source_page "
        "FROM knowledge_chunks "
        "WHERE id = ? AND verification_status = 'verified'",
        (chunk_id,),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Topic not found")

    record = rows[0]
    siblings = _rows(
        "SELECT id, title FROM knowledge_chunks "
        "WHERE subject = ? AND topic = ? AND verification_status = 'verified' AND id != ? "
        "ORDER BY id",
        (record["subject"], record["topic"], chunk_id),
    )
    record["related"] = siblings
    return record
