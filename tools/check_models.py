"""READ-ONLY check: do the SQLAlchemy models match your real PostgreSQL tables?

Run from the project root:
    python tools/check_models.py
It never changes the database. It prints OK, or exactly which column/constraint differs.
"""
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
logging.disable(logging.CRITICAL)

from sqlalchemy import inspect  # noqa: E402

from backend.core.database import engine  # noqa: E402
from backend.models import Base  # noqa: E402

insp = inspect(engine)
problems = []
for table in Base.metadata.sorted_tables:
    if not insp.has_table(table.name):
        problems.append(f"{table.name}: table does not exist in the database")
        continue
    db_cols = {c["name"]: c for c in insp.get_columns(table.name)}
    for col in table.columns:
        real = db_cols.get(col.name)
        if real is None:
            problems.append(f"{table.name}.{col.name}: column missing in the database")
            continue
        if bool(real["nullable"]) != bool(col.nullable) and not col.primary_key:
            problems.append(f"{table.name}.{col.name}: nullable is {real['nullable']} in the database, "
                            f"{col.nullable} in the model")
        db_len, model_len = getattr(real["type"], "length", None), getattr(col.type, "length", None)
        if model_len and db_len and db_len != model_len:
            problems.append(f"{table.name}.{col.name}: length {db_len} in the database, {model_len} in the model")
        db_tz = getattr(real["type"], "timezone", None)
        model_tz = getattr(col.type, "timezone", None)
        if db_tz is not None and model_tz is not None and db_tz != model_tz:
            problems.append(f"{table.name}.{col.name}: time zone flag differs (database {db_tz}, model {model_tz})")
    for name in db_cols:
        if name not in table.columns:
            problems.append(f"{table.name}.{name}: exists in the database but not in the model")

if problems:
    print("Differences found:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("OK: the models match your database (tables:", ", ".join(t.name for t in Base.metadata.sorted_tables) + ")")
