# -*- coding: utf-8 -*-
"""
Cerca filtrada de continguts (search_filtered_content_pretty).

En una col·lecció, els resultats són ContentListingObject: Title, Description
i Subject són mètodes. En una carpeta són brains: són atributs. El filtre de
text ha de funcionar amb tots dos.
"""
import unittest

from genweb6.core.browser.views import FilteredContentsSearchView


class Brain(object):

    def __init__(self, title, description=u'', subject=()):
        self.Title = title
        self.Description = description
        self.Subject = subject


class ListingObject(object):

    def __init__(self, title, description=u'', subject=()):
        self._title = title
        self._description = description
        self._subject = subject

    def Title(self):
        return self._title

    def Description(self):
        return self._description

    def Subject(self):
        return self._subject


class Request(object):

    def __init__(self, **form):
        self.form = form


def view(q=u'', t=u''):
    return FilteredContentsSearchView(None, Request(q=q, t=t))


class FilteredContentsSearchUnitTest(unittest.TestCase):

    def test_valor_d_un_brain_i_d_un_element_de_col_leccio(self):
        v = view()
        self.assertEqual(v.get_item_value(Brain(u'Prova'), 'Title'), u'Prova')
        self.assertEqual(v.get_item_value(ListingObject(u'Prova'), 'Title'), u'Prova')
        self.assertEqual(v.get_item_value(Brain(u'Prova', None), 'Description'), u'')
        self.assertEqual(v.get_item_value(object(), 'Title'), u'')

    def test_cerca_en_col_leccio(self):
        item = ListingObject(u'Exercici de prova', u'Descripció', (u'Formació',))
        self.assertTrue(view(q=u'exercici').item_matches_query(item))
        self.assertTrue(view(q=u'prova descripció').item_matches_query(item))
        self.assertTrue(view(q=u'formació').item_matches_query(item))
        self.assertFalse(view(q=u'altre').item_matches_query(item))

    def test_cerca_en_carpeta(self):
        item = Brain(u'Exercici de prova', u'Descripció', (u'Formació',))
        self.assertTrue(view(q=u'exercici').item_matches_query(item))
        self.assertFalse(view(q=u'altre').item_matches_query(item))

    def test_no_distingeix_majuscules(self):
        item = ListingObject(u'Exercici de prova')
        self.assertTrue(view(q=u'EXERCICI').item_matches_query(item))
