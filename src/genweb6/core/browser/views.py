# -*- coding: utf-8 -*-
from Acquisition import aq_inner
from DateTime.DateTime import DateTime
from Products.CMFCore.utils import getToolByName
from Products.CMFPlone.browser.login.login import LoginForm
from Products.Five.browser import BrowserView
from Products.statusmessages.interfaces import IStatusMessage

from bs4 import BeautifulSoup
from plone import api
from plone.app.contenttypes.interfaces import ICollection
from plone.app.event.base import get_events
from plone.app.event.base import localized_now
from plone.app.event.base import spell_date
from plone.app.layout.navigation.interfaces import INavigationRoot
from plone.base.interfaces import ILoginForm
from plone.batching import Batch
from plone.formwidget.namedfile.converter import b64decode_file
from plone.memoize.view import memoize
from plone.namedfile.file import NamedFile
from plone.portlets.interfaces import IPortletManager
from plone.portlets.interfaces import IPortletManagerRenderer
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.component import queryMultiAdapter
from zope.component import queryUtility
from zope.component.hooks import getSite
from zope.contentprovider import interfaces
from zope.i18nmessageid import MessageFactory
from zope.interface import implementer

from genweb6.core import _
from genweb6.core.adapters import IImportant
from genweb6.core.interfaces import IEventFolder
from genweb6.core.interfaces import IHomePage
from genweb6.core.portlets.manage_portlets.manager import ISpanStorage
from genweb6.core.utils import genwebResourcesConfig
from genweb6.core.utils import json_response
from genweb6.core.utils import pref_lang
from genweb6.core.utils import compile_css
from genweb6.theme.theme.tinymce_templates.templates import templates

from genweb6.core.purge import purge_varnish_paths
from zope.ramcache import ram

import unicodedata

PLMF = MessageFactory('plonelocales')
import time
import logging

LOGGER = logging.getLogger("genweb6.core")


def _flatten_picture_elements_for_pdf(html):
    """Replace ``<picture>`` tags with their inner ``<img>`` for wkhtmltopdf.

    wkhtmltopdf uses an old WebKit that does not render responsive
    ``<picture>``/``srcset`` markup reliably, even when the fallback ``<img>``
    has a valid absolute ``src``.
    """
    if not html or '<picture' not in html:
        return html
    soup = BeautifulSoup(html, 'html.parser')
    for picture in soup.find_all('picture'):
        img = picture.find('img')
        if img is None:
            continue
        img.attrs.pop('loading', None)
        picture.replace_with(img)
    return str(soup)


class GetDXDocumentText(BrowserView):

    def __call__(self):
        return self.context.text.output


class GetDXDocumentTextStyle(BrowserView):

    ALLOWED_PORTAL_TYPES = ('Document', 'Event', 'News Item', 'genweb.upc.documentimage')

    def __call__(self):
        if self.context.portal_type not in self.ALLOWED_PORTAL_TYPES:
            from zExceptions import NotFound
            raise NotFound('Aquesta vista només és per a Document, Notícia, Esdeveniment o Pàgina amb imatge.')
        return super().__call__()

    def textOutput(self):
        return self.context.text.output

    def event_start_spelled(self):
        """Per a esdeveniments: retorna el diccionari de spell_date (month_name, day, wkday_name)."""
        if self.context.portal_type != 'Event' or not getattr(self.context, 'start', None):
            return None
        return spell_date(self.context.start, self.context)


class GetDXDocumentTextCompleteStyle(GetDXDocumentTextStyle):
    """Vista per a exportació PDF (wkhtmltopdf via download_files)."""

    def textOutput(self):
        return _flatten_picture_elements_for_pdf(self.context.text.output)


class GetDXDocumentTextTinyMCE(BrowserView):

    def __call__(self):
        if self.context.text:
            soup = BeautifulSoup(self.context.text.output, "html.parser")
            for mce in soup.find_all('div', class_="mceTmpl"):
                classes = mce.get("class", [])
                classes.remove("mceTmpl")
            return '<div class="mceTmpl">' + soup.decode() + '<p> </p></div>'
        else:
            return '<div class="mceTmpl"><p> </p></div>'


class TemplateList(BrowserView):

    @json_response
    def __call__(self):
        default_templates = templates.copy()
        portal = api.portal.get()
        portal_url = portal.absolute_url()

        lang = pref_lang()
        if lang not in ['ca', 'es', 'en']:
            lang = 'ca'

        results = []
        for template in default_templates:
            results.append({'title': template.get('title-' + lang, 'Error title'),
                            'description': template.get('description-' + lang, ''),
                            'url': portal_url + '/' + template.get('url', '')})

        pc = api.portal.get_tool(name='portal_catalog')
        plantilles = pc.searchResults(portal_type='Document',
                                      review_state=['published', 'intranet'],
                                      sort_on='getObjPositionInParent',
                                      path='/'.join(portal.getPhysicalPath()) + '/plantilles')

        for plantilla in plantilles:
            results.append({'title': plantilla.Title,
                            'description': plantilla.Description,
                            'url': plantilla.getURL() + '/genweb.get.dxdocument.text.tinymce'})

        return results


class gwToggleIsImportant(BrowserView):

    def __call__(self):
        context = aq_inner(self.context)
        is_important = IImportant(context).is_important
        if is_important:
            IImportant(context).is_important = False
            confirm = _(u'L\'element s\'ha desmarcat com important')
        else:
            IImportant(context).is_important = True
            confirm = _(u'L\'element s\'ha marcat com important')

        IStatusMessage(self.request).addStatusMessage(confirm, type='info')
        self.request.response.redirect(self.context.absolute_url())


class HomePageBase(BrowserView):

    """
    Base methods for ease the extension of the genweb homePage view. Just
    define a new class inheriting from this one and redefine the basic
    grokkers like:

    Overriding the one in this module (homePage) with a more specific
    interface.
    """

    def __init__(self, context, request):
        self.context = context
        self.request = request
        self.portlet_container = None

    def getPortletContainer(self):
        # inicio = time.time()
        context = aq_inner(self.context)
        container = context

        # Portlet container will be in the context,
        # Except in the portal root, when we look for an alternative
        if INavigationRoot.providedBy(self.context):
            pc = api.portal.get_tool(name='portal_catalog')
            # Add the use case of mixin types of IHomepages. The main ones of a
            # non PAM-enabled site and the possible inner ones.
            result = pc.searchResults(object_provides=IHomePage.__identifier__,
                                      portal_type='Document',
                                      Language=pref_lang())
            if result:
                # Return the object without forcing a getObject()
                container = getattr(context, result[0].id, context)
        # elapsed_fin= time.time() - inicio
        # LOGGER.error("Tiempo /genweb6/core/browser/views.py getPortletContainer Elapsed time: %0.10f seconds." % elapsed_fin)
        self.portlet_container = container

    def renderProviderByName(self, provider_name):
        #ini_render = time.time()
        provider = queryMultiAdapter(
            (self.portlet_container, self.request, self),
            interfaces.IContentProvider, provider_name)
        provider.update()
        valor = provider.render()
        #elapsed_fin_render= time.time() - ini_render
        #LOGGER.error("Tiempo /genweb6/core/browser/views.py renderProviderByName Elapsed time: %0.10f seconds." % elapsed_fin_render)

        return valor

    def getColValueForManager(self, manager):
        #ini_getcol = time.time()
        portletManager = getUtility(IPortletManager, manager)
        spanstorage = getMultiAdapter(
            (self.portlet_container, portletManager),
            ISpanStorage)
        span = spanstorage.span
        #elapsed_fin_getcol= time.time() - ini_getcol
        #LOGGER.error("Tiempo /genweb6/core/browser/views.py getColValueForManager Elapsed time: %0.10f seconds." % elapsed_fin_getcol)
        if span:
            return span
        else:
            return '4'

    def have_portlets(self, manager_name, view=None):
        """Determine whether a column should be shown. The left column is called
        plone.leftcolumn; the right column is called plone.rightcolumn.
        """
        #ini_havep = time.time()
        force_disable = self.request.get('disable_' + manager_name, None)
        if force_disable is not None:
            return not bool(force_disable)

        context = self.portlet_container
        if view is None:
            view = self

        manager = queryUtility(IPortletManager, name=manager_name)
        if manager is None:
            return False

        renderer = queryMultiAdapter(
            (context, self.request, view, manager),
            IPortletManagerRenderer)
        if renderer is None:
            renderer = getMultiAdapter(
                (context, self.request, self, manager),
                IPortletManagerRenderer)
        #elapsed_fin_havep= time.time() - ini_havep
        #LOGGER.error("Tiempo /genweb6/core/browser/views.py have_portlets Elapsed time: %0.10f seconds." % elapsed_fin_havep)
        return renderer.visible

    def is_visible(self):
        """ This method lookup for the physical welcome page and checks if the
            user has the permission to view it. If it doesn't raises an
            unauthorized (login)
        """
        #ini_visible = time.time()
        portal = api.portal.get()
        pc = api.portal.get_tool('portal_catalog')
        result = pc.unrestrictedSearchResults(object_provides=IHomePage.__identifier__,
                                              Language=pref_lang())
        #elapsed_fin_visible= time.time() - ini_visible
        #LOGGER.error("Tiempo /genweb6/core/browser/views.py is_visible Elapsed time: %0.10f seconds." % elapsed_fin_visible)
        if result:
            portal.restrictedTraverse(result[0].getPath())
            return True
        else:
            return False


@implementer(IHomePage)
class homePage(HomePageBase):
    """ This is the special view for the homepage containing support for the
        portlet managers provided by the package genweb.portlets.
        It's restrained to IGenwebTheme layer to prevent it will interfere with
        the one defined in the Genweb legacy theme (v3.5).
    """
    pass


@implementer(IHomePage)
class subHomePage(HomePageBase):
    """ This is the special view for the subhomepage containing support for the
        portlet managers provided by the package genweb.portlets.
        This is the PAM aware default LRF homepage view.
        It is also used in IFolderish (DX and AT) content for use in inner landing
        pages.
    """
    pass


@implementer(IHomePage)
class SubhomeView(HomePageBase):
    """ This is the special view for the subhomepage containing support for the
        portlet managers provided by the package genweb.portlets.
        This is the PAM aware default LRF homepage view.
        It is also used in IFolderish (DX and AT) content for use in inner landing
        pages.
    """
    pass


class PortletEventsView(BrowserView):

    def published_events(self):
        return self._data()

    def published_events_expanded(self):
        """
        Return expanded ongoing events, i.e. taking into account their
        occurrences in case they are recurrent events.
        """
        return [self.event_to_view_obj(event) for event in get_events(
            self.context,
            ret_mode=2,
            start=localized_now(),
            expand=True,
            sort='start',
            limit=5 if 'limit' not in self.request.form else self.request.form['limit'],
            review_state='published')]

    def event_to_view_obj(self, event):
        local_start = DateTime(event.start)
        local_start_str = local_start.strftime('%d/%m/%Y')
        local_end = DateTime(event.end)
        local_end_str = local_end.strftime('%d/%m/%Y')
        is_same_day = local_start_str == local_end_str
        return dict(
            class_li='' if is_same_day else 'multidate',
            class_a='' if is_same_day else 'multidate-before',
            date_start=local_start_str,
            date_end=local_end_str,
            day_start=int(local_start.strftime('%d')),
            day_end=int(local_end.strftime('%d')),
            is_multidate=not is_same_day,
            month_start=self.get_month_name(local_start.strftime('%m')),
            month_start_abbr=self.get_month_name(
                local_start.strftime('%m'), month_format='a'),
            month_end=self.get_month_name(local_end.strftime('%m')),
            month_end_abbr=self.get_month_name(
                local_end.strftime('%m'), month_format='a'),
            title=event.Title,
            url=event.absolute_url(),
        )

    def get_month_name(self, month, month_format=''):
        context = aq_inner(self.context)
        self._ts = getToolByName(context, 'translation_service')
        return PLMF(self._ts.month_msgid(int(month), format=month_format),
                    default=self._ts.month_english(int(month)))

    def all_events_link(self):
        pc = api.portal.get_tool('portal_catalog')
        events_folder = pc.searchResults(
            object_provides=IEventFolder.__identifier__, Language=pref_lang())

        if events_folder:
            return '%s' % events_folder[0].getURL()
        else:
            return ''


class FilteredContentsSearchView(BrowserView):
    """ Filtered content search view for folders and collections. """

    def __init__(self, context, request):
        self.context = context
        self.request = request

        self.query = self.request.form.get('q', '')
        if self.request.form.get('t', ''):
            self.tags = [v for v in self.request.form.get('t').split(',')]
        else:
            self.tags = []

    def is_collection(self):
        """Check if context is a Collection"""
        return ICollection.providedBy(self.context)

    def get_collection_results(self):
        """Get results from a Collection"""
        if self.is_collection():
            # Collections have a results() method that returns the items
            return self.context.results(batch=False)
        return []

    def get_item_subjects(self, item):
        """Get Subject from an item (brain or object)
        Subject can be a method or a property depending on the object type
        """
        if not hasattr(item, 'Subject'):
            return []
        subject = item.Subject() if callable(item.Subject) else item.Subject
        return subject if subject else []

    def get_item_value(self, item, name):
        """Title, Description... d'un brain (atribut) o d'un element de
        col·lecció (ContentListingObject, on són mètodes)."""
        value = getattr(item, name, None)
        if callable(value):
            value = value()
        return value or ''

    def item_matches_query(self, item):
        """Si totes les paraules de la cerca són al títol, la descripció o
        les etiquetes de l'element (sense distingir majúscules)."""
        text = (unicodedata.normalize(
                    'NFKD', self.get_item_value(item, 'Title') + " " +
                    self.get_item_value(item, 'Description')).lower() + " " +
                unicodedata.normalize(
                    'NFKD', ' '.join(self.get_item_subjects(item))).lower())
        return all(unicodedata.normalize('NFKD', x).lower() in text
                   for x in self.query.split())

    def getTags(self):
        portal = getSite()
        pc = getToolByName(portal, "portal_catalog")
        tags = []
        
        if self.is_collection():
            # For collections, get tags from collection results
            results = self.get_collection_results()
        else:
            # For folders, get tags from items in the folder
            results = pc.searchResults(
                path={'query': '/'.join(self.context.getPhysicalPath()),
                      'depth': 1},
                exclude_from_nav=False)
        
        for recurs in results:
            subject = self.get_item_subjects(recurs)
            if subject:
                tags += list(set(subject))

        listTags = list(dict.fromkeys(tags))
        listTags.sort(key=lambda key: unicodedata.normalize(
            'NFKD', key).encode('ascii', errors='ignore'))

        return listTags

    def get_batched_contenttags(self, query=None, batch=True, b_size=10, b_start=0):
        pc = getToolByName(self.context, "portal_catalog")
        path = self.context.getPhysicalPath()
        path = "/".join(path)
        r_results = pc.searchResults(path={'query': path, 'depth': 1},
                                     exclude_from_nav=False)
        batch = Batch(r_results, b_size, b_start)
        return batch

    def get_contenttags_by_query(self):
        pc = getToolByName(self.context, "portal_catalog")

        def quotestring(s):
            return '"%s"' % s

        def quote_bad_chars(s):
            bad_chars = ["(", ")"]
            for char in bad_chars:
                s = s.replace(char, quotestring(char))
            return s

        if not self.query and not self.tags:
            return self.getContent()

        # Get base results depending on context type
        if self.is_collection():
            # For collections, start with collection results
            base_results = self.get_collection_results()
        else:
            # For folders, we'll search in catalog with path restriction
            path = self.context.getPhysicalPath()
            path = "/".join(path)
            base_results = None  # Will be populated in catalog searches below

        if not self.query == '':
            multispace = u'　'
            for char in ('?', '-', '+', '*', multispace):
                self.query = self.query.replace(char, ' ')

            query = self.query.split()
            query = " AND ".join(query)
            query = quote_bad_chars(query) + '*'

            if self.tags:
                if self.is_collection():
                    # For collections, filter base results by tags AND text
                    tmp_results = []
                    for item in base_results:
                        # Check if all selected tags are present in the item
                        subjects = self.get_item_subjects(item)
                        item_subjects = [unicodedata.normalize('NFKD', s).lower() 
                                        for s in subjects]
                        normalized_tags = [unicodedata.normalize('NFKD', t).lower() 
                                          for t in self.tags]
                        
                        if all(tag in item_subjects for tag in normalized_tags):
                            tmp_results.append(item)
                else:
                    # For folders, search in catalog
                    path = self.context.getPhysicalPath()
                    path = "/".join(path)
                    tmp_results = pc.searchResults(
                        path={'query': path, 'depth': 1},
                        exclude_from_nav=False, SearchableText=query,
                        Subject={'query': self.tags, 'operator': 'and'},
                        sort_on='getObjPositionInParent')

                # BUSCAR PER ETIQUETES (apply text filter)
                r_results = [item for item in tmp_results
                             if self.item_matches_query(item)]
            else:
                if self.is_collection():
                    # For collections, filter by text query
                    tmp_results = base_results
                else:
                    # For folders, search in catalog
                    path = self.context.getPhysicalPath()
                    path = "/".join(path)
                    tmp_results = pc.searchResults(path={'query': path, 'depth': 1},
                                                   exclude_from_nav=False,
                                                   SearchableText=query,
                                                   sort_on='getObjPositionInParent')

                r_results = [item for item in tmp_results
                             if self.item_matches_query(item)]

            return r_results
        else:
            # Only tags filter, no text query
            if self.is_collection():
                # For collections, filter by tags
                r_results = []
                for item in base_results:
                    # Check if all selected tags are present in the item
                    subjects = self.get_item_subjects(item)
                    item_subjects = [unicodedata.normalize('NFKD', s).lower() 
                                    for s in subjects]
                    normalized_tags = [unicodedata.normalize('NFKD', t).lower() 
                                      for t in self.tags]
                    
                    if all(tag in item_subjects for tag in normalized_tags):
                        r_results.append(item)
            else:
                # For folders, search in catalog
                path = self.context.getPhysicalPath()
                path = "/".join(path)
                r_results = pc.searchResults(
                    path={'query': path, 'depth': 1},
                    exclude_from_nav=False, Subject={'query': self.tags, 'operator': 'and'},
                    sort_on='getObjPositionInParent')

            return r_results

    def get_tags_by_query(self):
        pc = getToolByName(self.context, "portal_catalog")

        def quotestring(s):
            return '"%s"' % s

        def quote_bad_chars(s):
            bad_chars = ["(", ")"]
            for char in bad_chars:
                s = s.replace(char, quotestring(char))
            return s

        if not self.query == '':
            multispace = u'　'
            for char in ('?', '-', '+', '*', multispace):
                self.query = self.query.replace(char, ' ')

            query = self.query.split()
            query = " AND ".join(query)
            query = quote_bad_chars(query)
            path = self.context.absolute_url_path()

            r_results = pc.searchResults(path=path,
                                         Subject=query)

            return r_results
        else:
            return self.get_batched_contenttags(
                query=None, batch=True, b_size=10, b_start=0)

    def get_container_path(self):
        return self.context.absolute_url() + '/search_filtered_content_pretty'

    def getContent(self):
        if self.is_collection():
            # For collections, return the collection results
            return self.get_collection_results()
        else:
            # For folders, search items in the folder
            portal = api.portal.get()
            catalog = getToolByName(portal, 'portal_catalog')
            path = self.context.getPhysicalPath()
            path = "/".join(path)

            items = catalog.searchResults(path={'query': path, 'depth': 1},
                                          exclude_from_nav=False,
                                          sort_on='getObjPositionInParent')

            return items



class FilteredContentsSearchAlbumView(FilteredContentsSearchView):

    def get_container_path(self):
        return self.context.absolute_url() + '/search_album_filtered_content_pretty'


class FilteredContentsSearchCompleteView(FilteredContentsSearchView):
    """ Filtered content search view for folders and collections. """

    def get_contenttags_by_query(self):
        pc = getToolByName(self.context, "portal_catalog")

        def quotestring(s):
            return '"%s"' % s

        def quote_bad_chars(s):
            bad_chars = ["(", ")"]
            for char in bad_chars:
                s = s.replace(char, quotestring(char))
            return s

        if not self.query and not self.tags:
            return self.getContent()

        results = []
        
        # Get base results depending on context type
        if self.is_collection():
            base_results = self.get_collection_results()
        
        if not self.query == '':
            multispace = u'　'
            for char in ('?', '-', '+', '*', multispace):
                self.query = self.query.replace(char, ' ')

            query = self.query.split()
            query = " AND ".join(query)
            query = quote_bad_chars(query) + '*'

            if self.is_collection():
                # For collections, filter base results by text and tags
                results = []
                for item in base_results:
                    # Apply tags filter if present
                    if self.tags:
                        subjects = self.get_item_subjects(item)
                        item_subjects = [unicodedata.normalize('NFKD', s).lower() 
                                        for s in subjects]
                        normalized_tags = [unicodedata.normalize('NFKD', t).lower() 
                                          for t in self.tags]
                        
                        if all(tag in item_subjects for tag in normalized_tags):
                            results.append(item)
                    else:
                        results.append(item)
                # Additional text filtering would require loading full objects
            else:
                # For folders, use catalog search
                path = self.context.getPhysicalPath()
                path = "/".join(path)
                
                if self.tags:
                    results = pc.searchResults(
                        path={'query': path, 'depth': 1},
                        exclude_from_nav=False, SearchableText=query,
                        Subject={'query': self.tags, 'operator': 'and'},
                        sort_on='getObjPositionInParent')
                else:
                    results = pc.searchResults(path={'query': path, 'depth': 1},
                                               exclude_from_nav=False,
                                               SearchableText=query,
                                               sort_on='getObjPositionInParent')

        else:
            # Only tags filter
            if self.is_collection():
                results = []
                for item in base_results:
                    # Check if all selected tags are present in the item
                    subjects = self.get_item_subjects(item)
                    item_subjects = [unicodedata.normalize('NFKD', s).lower() 
                                    for s in subjects]
                    normalized_tags = [unicodedata.normalize('NFKD', t).lower() 
                                      for t in self.tags]
                    
                    if all(tag in item_subjects for tag in normalized_tags):
                        results.append(item)
            else:
                path = self.context.getPhysicalPath()
                path = "/".join(path)
                results = pc.searchResults(path={'query': path, 'depth': 1},
                                           exclude_from_nav=False,
                                           Subject={'query': self.tags, 'operator': 'and'},
                                           sort_on='getObjPositionInParent')

        return results

    def get_container_path(self):
        return self.context.absolute_url() + '/search_complete_filtered_content_pretty'


class FolderIndexView(BrowserView):
    """ Render the title of items and its children
    """

    # number of levels to show, if greater than 3 should modify template
    MAX_LEVEL = 3

    def update(self):
        self.theme = 'Genweb'

    def genwebTheme(self):
        return self.theme == 'Genweb'

    def upcTheme(self):
        return self.theme == 'UPC'

    def items(self):
        return self._data()

    @memoize
    def _data(self):
        context = aq_inner(self.context)
        self.catalog = getToolByName(context, 'portal_catalog')
        folder_path = '/'.join(context.getPhysicalPath())
        results = self.find_items_in_path(folder_path, 1)

        return results

    def find_items_in_path(self, folder_path, level):
        # find items in folder sorted manually by user
        query_results = self.catalog(
            path={'query': folder_path, 'depth': 1},
            sort_on='getObjPositionInParent')
        # list of objects (brain, results2) results2 only has value if item is a Folder
        results = []
        for item in query_results:
            results2 = []
            if level < FolderIndexView.MAX_LEVEL:
                if item.Type == 'Folder':  # find its children
                    folder_path_2 = folder_path + '/' + item.id
                    results2 = self.find_items_in_path(folder_path_2, level + 1)
            result = FolderIndexItem(item, results2, self)

            results.append(result)
        return results


class FolderIndexItem():
    """ Brain and its children
    """

    def __init__(self, brain, children, context):
        self.brain = brain
        self.children = children
        self.context = context

    def getChildren(self):
        return self.children

    def getClass(self):
        if self.isFolder():
            return 'span4'
        else:
            return 'span12'

    def hasImg(self):
        pathImg = self.brain.getPath() + '-img'
        if self.context.catalog.searchResults(path=pathImg):
            return True
        else:
            return False

    def getDescription(self):
        return self.brain.Description

    def getPath(self):
        return self.brain.getURL()

    def getPathImg(self):
        return self.brain.getURL() + '-img'

    def getTitle(self):
        return self.brain.Title

    def isLink(self):
        return self.brain.Type == "Link"

    def isFolder(self):
        return self.brain.Type == "Folder"

    def isVisible(self):
        # test if excluded from nav and has valid title
        return not self.brain.exclude_from_nav and len(self.brain.Title) > 0


@implementer(ILoginForm)
class GWLoginForm(LoginForm):
    pass


class GWPurgeCacheVarnish(BrowserView):

    def __call__(self):

        ram.caches.clear()
        paths = []
        paths.append('/_purge_all')

        purge_varnish_paths(self, paths)

        message = _(u'Purged')

        IStatusMessage(self.request).addStatusMessage(message, type='info')
        return self.request.response.redirect(self.context.absolute_url())


class TinyMCECustomCSS(BrowserView):

    def __call__(self):
        resources_config = genwebResourcesConfig()
        self.request.response.setHeader('Content-Type', 'text/css')

        if resources_config.upload_files:
            if getattr(resources_config, 'file_css', False):
                filename, data = b64decode_file(resources_config.file_css)
                data = NamedFile(data=data, filename=filename)
                return compile_css(data._data._data)
        else:
            if resources_config.text_css:
                return compile_css(resources_config.text_css)