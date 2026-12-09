"""Run the feature tests against a temporary copy of the real DB (bakerydemodb).

Usage:  python manage.py test tests --testrunner=tests.runner.CopyDBRunner
"""
import os
import shutil
import tempfile

from django.conf import settings
from django.db import connections
from django.test.runner import DiscoverRunner


class CopyDBRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        self._tmpdir = tempfile.mkdtemp()
        copy = os.path.join(self._tmpdir, 'bakerydemodb')
        shutil.copyfile(settings.DATABASES['default']['NAME'], copy)
        connections['default'].close()
        connections['default'].settings_dict['NAME'] = copy
        settings.DATABASES['default']['NAME'] = copy
        return None

    def teardown_databases(self, old_config, **kwargs):
        connections['default'].close()
        shutil.rmtree(self._tmpdir, ignore_errors=True)
