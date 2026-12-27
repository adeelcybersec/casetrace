"""Fail when an app has more than one leaf migration (two branches added one each)."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.db.migrations.loader import MigrationLoader  # noqa: E402

conflicts = MigrationLoader(None).detect_conflicts()
for app, names in sorted(conflicts.items()):
    print(f"::error::Migration conflict in {app}: {', '.join(sorted(names))}")
sys.exit(1 if conflicts else 0)
