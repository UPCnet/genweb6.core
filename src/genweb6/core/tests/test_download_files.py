# -*- coding: utf-8 -*-
"""Tests de la exportación de ficheros (download_files)."""
from io import BytesIO
from unittest import mock
from zipfile import ZipFile

import unittest

from plone import api
from plone.app.testing import TEST_USER_ID
from plone.app.testing import setRoles
from plone.base.interfaces.constrains import ISelectableConstrainTypes
from plone.dexterity.utils import createContentInContainer
from plone.namedfile import NamedBlobFile

from genweb6.core.browser.download_files import build_export_zip
from genweb6.core.testing import GENWEB_INTEGRATION_TESTING

ACQUIRE = -1
ENABLED = 1


class TestBuildExportZip(unittest.TestCase):

    layer = GENWEB_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer['portal']
        setRoles(self.portal, TEST_USER_ID, ['Manager'])
        # La raíz de Genweb no admite carpetas: se crea sin comprobarlo.
        self.parent = createContentInContainer(
            self.portal, 'Folder', checkConstraints=False,
            id='historic', title='Històric')
        self.folder = api.content.create(
            self.parent, 'Folder', 'noticies-2024-2025', title='Notícies')
        api.content.create(
            self.folder, 'File', 'doc.txt', title='Doc',
            file=NamedBlobFile(data=b'hola', filename='doc.txt'))

    def _restrict(self, folder):
        constrains = ISelectableConstrainTypes(folder)
        constrains.setConstrainTypesMode(ENABLED)
        constrains.setLocallyAllowedTypes(['Folder', 'Image'])
        constrains.setImmediatelyAddableTypes(['Folder', 'Image'])

    def _export(self):
        # El commit real ensuciaría la base de datos de la capa de tests.
        with mock.patch(
                'genweb6.core.browser.download_files.transaction.commit'):
            return build_export_zip(self.folder, ['File'])

    def _assert_exported(self, zip_file):
        self.assertEqual(zip_file.getId(), 'export-noticies-2024-2025')
        self.assertEqual(zip_file.portal_type, 'File')
        with ZipFile(BytesIO(zip_file.file.data)) as zf:
            names = [n for n in zf.namelist() if n.endswith('/doc.txt')]
        self.assertEqual(len(names), 1)
        self.assertEqual(
            len(api.content.find(self.folder, id=zip_file.getId())), 1)

    def test_restriccion_heredada_del_padre(self):
        self._restrict(self.parent)
        ISelectableConstrainTypes(self.folder).setConstrainTypesMode(ACQUIRE)
        self.assertNotIn(
            'File', [t.getId() for t in self.folder.allowedContentTypes()])
        self._assert_exported(self._export())

    def test_restriccion_local_no_se_modifica(self):
        self._restrict(self.folder)
        self._assert_exported(self._export())
        self.assertEqual(
            self.folder.locally_allowed_types, ['Folder', 'Image'])

    def test_reexportar_sustituye_el_zip(self):
        self._restrict(self.folder)
        self._export()
        self._assert_exported(self._export())
        self.assertEqual(
            sorted(self.folder.objectIds()),
            ['doc.txt', 'export-noticies-2024-2025'])
