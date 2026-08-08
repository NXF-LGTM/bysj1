#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check imported data in the database."""
import os
import sys
import django

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/apps/scripts
APPS_ROOT = os.path.dirname(SCRIPT_DIR)                  # backend/apps
sys.path.insert(0, APPS_ROOT)                            # Django 能找到 core, modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from modules.dataset.models import Dataset

print(f'Total records: {Dataset.objects.count()}')
print(f'Unique typhoons: {Dataset.objects.values("SID").distinct().count()}')
