# -*- coding: utf-8 -*-
from AccessControl import getSecurityManager
from DateTime.DateTime import DateTime
from Products.Five.browser import BrowserView
from Products.PortalTransforms.transforms.safe_html import SafeHTML

from bs4 import BeautifulSoup
from plone import api
from plone.base.interfaces import IFilterSchema
from plone.memoize import ram
from plone.memoize.instance import memoize
from plone.registry.interfaces import IRegistry
from repoze.catalog.catalog import Catalog
from repoze.catalog.indexes.field import CatalogFieldIndex
from souper.interfaces import ICatalogFactory
from souper.soup import NodeAttributeIndexer
from scss import Scss
from time import time
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.component import provideUtility
from zope.component import queryUtility
from zope.component.hooks import getSite
from zope.i18nmessageid import MessageFactory
from zope.interface import implementer
from zope.schema.vocabulary import SimpleTerm
from zope.schema.vocabulary import SimpleVocabulary

from genweb6.core import _
from genweb6.core import HAS_PAM
from genweb6.core.cas.utils import getCASSettings
from genweb6.core.cas.utils import login_URL
from genweb6.core.controlpanels.cintillo import ICintilloSettings
from genweb6.core.controlpanels.footer import IFooterSettings
from genweb6.core.controlpanels.header import IHeaderSettings
from genweb6.core.controlpanels.login import ILoginSettings
from genweb6.core.controlpanels.netejar_metadades import IMetadadesSettings
from genweb6.core.controlpanels.resources import IResourcesSettings
from genweb6.core.controlpanels.coloqia import IColoqiaSettings

import json
import logging
import re

logger = logging.getLogger(__name__)

PLMF = MessageFactory('plonelocales')

if HAS_PAM:
    from plone.app.multilingual.interfaces import ITranslationManager


# def genweb_config():
#     """ Funcio que retorna les configuracions del controlpanel """
#     registry = queryUtility(IRegistry)
#     return registry.forInterface(IGenwebControlPanelSettings)

def create_simple_vocabulary(terms):
    return SimpleVocabulary(
        [SimpleTerm(value=term[0], title=term[1]) for term in terms])


def havePermissionAtRoot():
    """Funcio que retorna si es Editor a l'arrel"""
    proot = portal()
    pm = api.portal.get_tool(name='portal_membership')
    sm = getSecurityManager()
    user = pm.getAuthenticatedMember()

    return sm.checkPermission('Modify portal content', proot) or \
        ('Manager' in user.getRoles()) or \
        ('Site Administrator' in user.getRoles())
    # WebMaster used to have permission here, but not anymore since uLearn
    # makes use of it
    # ('WebMaster' in user.getRoles()) or \


def portal_url():
    """Get the Plone portal URL out of thin air without importing fancy
       interfaces and doing multi adapter lookups.
    """
    return portal().absolute_url()


def portal():
    """Get the Plone portal object out of thin air without importing fancy
       interfaces and doing multi adapter lookups.
    """
    return getSite()


def pref_lang():
    """ Extracts the current language for the current user
    """
    lt = api.portal.get_tool(name='portal_languages')
    return lt.getPreferredLanguage()


def link_translations(items):
    """
        Links the translations with the declared items with the form:
        [(obj1, lang1), (obj2, lang2), ...] assuming that the first element
        is the 'canonical' (in PAM there is no such thing).
    """
    # Grab the first item object and get its canonical handler
    canonical = ITranslationManager(items[0][0])

    for obj, language in items:
        if not canonical.has_translation(language):
            canonical.register_translation(language, obj)


def json_response(func):
    """ Decorator to transform the result of the decorated function to json.
        Expect a list (collection) that it's returned as is with response 200 or
        a dict with 'data' and 'status_code' as keys that gets extracted and
        applied the response.
    """
    def decorator(*args, **kwargs):
        instance = args[0]
        request = getattr(instance, 'request', None)
        request.response.setHeader(
            'Content-Type',
            'application/json; charset=utf-8'
        )
        result = func(*args, **kwargs)
        if isinstance(result, list):
            request.response.setStatus(200)
            return json.dumps(result, indent=2, sort_keys=True)
        else:
            request.response.setStatus(result.get('status_code', 200))
            return json.dumps(result.get('data', result), indent=2, sort_keys=True)

    return decorator


def abrevia(summary, sumlenght):
    """ Retalla contingut de cadenes
    """
    bb = ''

    if sumlenght < len(summary):
        bb = summary[:sumlenght]

        lastspace = bb.rfind(' ')
        cutter = lastspace
        precut = bb[0:cutter]

        if precut.count('<b>') > precut.count('</b>'):
            cutter = summary.find('</b>', lastspace) + 4
        elif precut.count('<strong>') > precut.count('</strong>'):
            cutter = summary.find('</strong>', lastspace) + 9
        bb = summary[0:cutter]

        if bb.count('<p') > precut.count('</p'):
            bb += '...</p>'
        else:
            bb = bb + '...'
    else:
        bb = summary

    try:
        return BeautifulSoup(bb.decode('utf-8', 'ignore')).prettify()
    except:
        return BeautifulSoup(bb).prettify()


def abreviaPlainText(summary, sumlenght):
    """ Retalla contingut de cadenes
    """
    bb = ''

    if sumlenght < len(summary):
        bb = summary[:sumlenght]

        lastspace = bb.rfind(' ')
        bb = bb[0:lastspace]
    else:
        bb = summary

    return bb


def toLocalizedTime(self, time):
    plone_view = getMultiAdapter((self.context, self.request), name=u"plone")
    return plone_view.toLocalizedTime(time)


def toISODate(value):
    """Fecha en ISO 8601 para el atributo ``datetime`` de ``<time>``.

    Acepta un DateTime o un texto de fecha (``EffectiveDate()`` de un brain
    devuelve ``'None'`` si no hay fecha). Devuelve '' si no hay fecha válida.
    """
    if not value or value == 'None':
        return ''
    try:
        return DateTime(value).ISO8601()
    except Exception:
        return ''


def remove_html_tags(text):
    """Remove html tags from a string"""
    if text:
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)
    return None


def compile_css(source):
    """Compila con pyScss; si falla (p. ej. CSS con !important), devuelve el
    texto tal cual para no romper CSS válido que pyScss no soporta bien.
    """
    if isinstance(source, bytes):
        source = source.decode('utf-8')
    try:
        logging.getLogger("scss.ast").setLevel(logging.CRITICAL)
        return remove_quotes_from_var_scss(Scss().compile(source))
    except Exception:
        return remove_quotes_from_var_scss(source)


def remove_quotes_from_var_scss(text):
    """Normalitza ``var(\"...\")`` a ``var(...)``. Accepta ``str`` o ``bytes``."""
    if text is None:
        return None
    if isinstance(text, bytes):
        text = text.decode('utf-8')
    return re.sub(r'var\("([^"]*)"\)', lambda m: 'var(' + m.group(1) + ')', text)


# class GWConfig(BrowserView):

#     def render(self):
#         return genweb_config()


# @ram.cache(lambda *args: time() // (24 * 60 * 60))
def genwebCintilloConfig():
    registry = queryUtility(IRegistry)
    return registry.forInterface(ICintilloSettings)


# @ram.cache(lambda *args: time() // (24 * 60 * 60))
def genwebHeaderConfig():
    registry = queryUtility(IRegistry)
    return registry.forInterface(IHeaderSettings)


# @ram.cache(lambda *args: time() // (24 * 60 * 60))
def genwebFooterConfig():
    registry = queryUtility(IRegistry)
    return registry.forInterface(IFooterSettings)


@ram.cache(lambda *args: time() // (24 * 60 * 60))
def genwebLoginConfig():
    registry = queryUtility(IRegistry)
    return registry.forInterface(ILoginSettings)


# @ram.cache(lambda *args: time() // (24 * 60 * 60))
def genwebResourcesConfig():
    registry = queryUtility(IRegistry)
    return registry.forInterface(IResourcesSettings)


def genwebColoqiaConfig():
    registry = queryUtility(IRegistry)
    # check=False: en llocs on encara no s'han registrat els camps,
    # els valors absents retornen None (Coloq.ia desactivat) en lloc de petar.
    return registry.forInterface(IColoqiaSettings, check=False)


def genwebMetadadesConfig():
    registry = queryUtility(IRegistry)
    return registry.forInterface(IMetadadesSettings)


class LoginUtils():

    def cas_settings(self):
        return getCASSettings()

    def cas_login_URL(self):
        login_url = login_URL(self.context, self.request)

        # Si tiene el ticket en la url, quiere decir que es un usuario válido pero no tiene permisos.
        # Por tanto, redirigimos a la página de error para evitar el bucle infinito del SSO
        # En el log vemos Unauthorized(m) - zExceptions.unauthorized.Unauthorized: You are not authorized to access this resource.
        if 'ticket' in getattr(self.request, 'came_from', ''):
            return self.request.response.redirect(
                self.context.absolute_url() + '/insufficient-privileges')

        url = self.context.absolute_url()
        patterns = [
            'localhost',
            'pre.upc.edu',
            'redhood[123].upc.edu',
            r'fe([1-9]|1[0-9]|24).upc.edu',
        ]
        # Sin CAS activo o entornos de prova: URL plana (p. ex. login_form), no redirección HTTP.
        if not self.cas_settings().enabled or any(
                re.search(pattern, url) for pattern in patterns):
            return login_url
        return self.request.response.redirect(login_url)

    def change_password_url(self):
        login_settings = genwebLoginConfig()
        if login_settings.change_password_url:
            return login_settings.change_password_url
        else:
            return '{}/@@change-password'.format(portal_url())


class genwebLoginUtils(BrowserView, LoginUtils):

    @memoize
    def login_header_available(self):
        gwheader = genwebHeaderConfig()
        return not gwheader.amaga_identificacio

    def view_login(self):
        return api.user.is_anonymous() and self.login_header_available()


class genwebUtils(BrowserView):
    """ Convenience methods placeholder genweb.utils view. """

    def portal(self):
        return api.portal.get()

    def portal_url(self):
        return self.portal().absolute_url()

    def portal_url_https(self):
        """Get the Plone portal URL in https mode """
        return self.portal_url().replace('http://', 'https://')

    def genwebCintilloConfig(self):
        return genwebCintilloConfig()

    def genwebHeaderConfig(self):
        return genwebHeaderConfig()

    def genwebFooterConfig(self):
        return genwebFooterConfig()

    def genwebLoginConfig(self):
        return genwebLoginConfig()

    def genwebResourcesConfig(self):
        return genwebResourcesConfig()

    def havePermissionAtRoot(self):
        """Funcio que retorna si es Editor a l'arrel"""
        pm = api.portal.get_tool(name='portal_membership')
        proot = portal()
        sm = getSecurityManager()
        user = pm.getAuthenticatedMember()

        return sm.checkPermission('Modify portal content', proot) or \
            ('WebMaster' in user.getRoles()) or \
            ('Site Administrator' in user.getRoles())

    def pref_lang(self):
        """ Extracts the current language for the current user
        """
        lt = api.portal.get_tool('portal_languages')
        lang = lt.getPreferredLanguage()
        return lang if lang else 'ca'

    def getContentClass(self, view=None):
        plone_view = getMultiAdapter(
            (self.context, self.request), name=u'plone')
        sl = plone_view.have_portlets('plone.leftcolumn', view=view)
        sr = plone_view.have_portlets('plone.rightcolumn', view=view)

        if not sl and not sr:
            return 'col-md-12'
        if (sl and not sr) or (not sl and sr):
            return 'col-md-9'
        if sl and sr:
            return 'col-md-6'

    def getProgressBarName(self, number, view=None):
        if number == 1:
            return 'progress progress-success'
        elif number == 2:
            return 'progress progress-primary'
        elif number == 3:
            return 'progress progress-warning'
        elif number == 4:
            return 'progress progress-danger'
        return 'progress progress-info'

    def get_proper_menu_list_class(self, subMenuItem):
        """ For use only in the menus to calculate the correct class value of
            some f*cking elements
        """
        if subMenuItem['extra']['id'] == 'plone-contentmenu-settings':
            return 'actionSeparator'
        if subMenuItem['extra']['id'] != 'contextSetDefaultPage':
            return subMenuItem['extra']['separator']
        else:
            return None

    def get_state_label_class_mapping(self):
        return {
            'visible': 'label-success',
            'esborrany': 'label-success',
            'published': 'label-primary',
            'intranet': 'label-intranet',
            'private': 'label-important',
            'pending': 'label-warning',
            'restricted-to-managers': 'label-inverse',
            'convocada': 'label-convocada',
            'en_correccio': 'label-en_correccio',
            'planificada': 'label-planificada',
            'realitzada': 'label-realitzada',
            'tancada': 'label-tancada',
        }

    def pref_lang_native(self):
        """ Extracts the current language for the current user in native
        """
        lt = api.portal.get_tool(name='portal_languages')
        return lt.getAvailableLanguages()[lt.getPreferredLanguage()]['native']

    # def get_published_languages(self):
    #     return genweb_config().idiomes_publicats

    def is_ldap_upc_site(self):
        acl_users = api.portal.get_tool(name='acl_users')
        if 'ldapUPC' in acl_users:
            return True
        else:
            return False

    def redirect_to_root_always_lang_selector(self):
        return genwebHeaderConfig().languages_link_to_root

    def is_debug_mode(self):
        return api.env.debug_mode()

    def isAnonymous(self):
        return api.user.is_anonymous()

    def isEditor(self):
        if self.isAnonymous():
            return False

        current = api.user.get_current().id
        return api.user.has_permission(
            'Modify portal content', username=current, obj=self.context)

    def link_redirect_blank(self, item, isObject=False):
        ptool = api.portal.get_tool(name='portal_properties')
        mtool = api.portal.get_tool(name='portal_membership')

        redirect_links = getattr(
            ptool.site_properties,
            'redirect_links',
            False
        )

        if not isObject:
            item = item.getObject()

        can_edit = mtool.checkPermission('Modify portal content', item)

        def _url_uses_scheme(self, schemes, url=None):
            url = url or self.remoteUrl
            for scheme in schemes:
                if url.startswith(scheme):
                    return True
            return False

        redirect_links = redirect_links and not _url_uses_scheme(item, [
            'mailto:',
            'tel:',
            'callto:',
            'webdav:',
            'caldav:'
        ])

        return redirect_links and not can_edit and getattr(
            item, 'open_link_in_new_window', False)

    def get_rss_image(self, context):
        """Image metadata for RSS syndication (e.g. Xibo enclosure).

        Supports standard Plone ``image`` and migrated GenWeb ``imatge``.
        """
        if context is None:
            return None
        for field_name in ('image', 'imatge'):
            image = getattr(context, field_name, None)
            if image is None:
                continue
            content_type = getattr(image, 'contentType', None) or 'image/jpeg'
            size = 0
            get_size = getattr(image, 'getSize', None)
            if callable(get_size):
                try:
                    size = get_size() or 0
                except Exception:
                    size = 0
            return {
                'field': field_name,
                'url_suffix': '/@@images/{0}'.format(field_name),
                'content_type': content_type,
                'size': size,
            }
        return None

    def localized_time(self, date):
        local_date = DateTime(date)
        return local_date.strftime('%Y-%m-%d %X')

    def lit_open_in_new_window(self):
        return self.portal().translate(_('obrir_link_finestra_nova'))

    def remove_html_tags(self, text):
        return remove_html_tags(text)


@implementer(ICatalogFactory)
class UserPropertiesSoupCatalogFactory(object):
    def __call__(self, context):
        catalog = Catalog()
        path = NodeAttributeIndexer('path')
        catalog['path'] = CatalogFieldIndex(path)
        uuid = NodeAttributeIndexer('uuid')
        catalog['uuid'] = CatalogFieldIndex(uuid)
        return catalog


provideUtility(UserPropertiesSoupCatalogFactory(), name='uuid_preserver')


# Rate limiting utilities for password reset
_rate_limit_cache = {}


def get_client_ip(request):
    """Obtiene la IP del cliente desde el request."""
    # Intentar obtener IP real si está detrás de proxy
    forwarded_for = request.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded_for:
        return forwarded_for.split(',')[0].strip()
    return request.get('REMOTE_ADDR', 'unknown')


def check_rate_limit(ip_address, max_attempts=5, window_minutes=10):
    """Verifica si una IP ha excedido el límite de intentos.

    Args:
        ip_address: Dirección IP del cliente
        max_attempts: Número máximo de intentos permitidos (default: 5)
        window_minutes: Ventana de tiempo en minutos (default: 10)

    Returns:
        tuple: (is_allowed, remaining_attempts, reset_time)
    """
    import time
    current_time = time.time()
    window_seconds = window_minutes * 60

    # Limpiar entradas expiradas
    expired_keys = [
        key for key, (attempts, timestamp) in _rate_limit_cache.items()
        if current_time - timestamp > window_seconds
    ]
    for key in expired_keys:
        del _rate_limit_cache[key]

    # Obtener o crear entrada para esta IP
    if ip_address in _rate_limit_cache:
        attempts, timestamp = _rate_limit_cache[ip_address]
        elapsed = current_time - timestamp

        if elapsed > window_seconds:
            # Ventana expirada, resetear
            _rate_limit_cache[ip_address] = (1, current_time)
            return True, max_attempts - 1, window_seconds
        else:
            # Dentro de la ventana
            if attempts >= max_attempts:
                remaining_time = int(window_seconds - elapsed)
                return False, 0, remaining_time
            else:
                _rate_limit_cache[ip_address] = (attempts + 1, timestamp)
                return True, max_attempts - attempts - 1, int(window_seconds - elapsed)
    else:
        # Primera vez para esta IP
        _rate_limit_cache[ip_address] = (1, current_time)
        return True, max_attempts - 1, window_seconds


def reset_rate_limit(ip_address):
    """Resetea el rate limit para una IP específica."""
    if ip_address in _rate_limit_cache:
        del _rate_limit_cache[ip_address]


class _GenwebSafeHTML(SafeHTML):
    """SafeHTML con ``Cleaner.links=False``.

    Por defecto ``lxml_html_clean.Cleaner`` usa ``links=True`` y elimina *todas*
    las etiquetas ``<link>`` antes de aplicar ``allow_tags``/``valid_tags`` del
    panel de filtro. Así las ``<link>`` permitidas en IFilterSchema nunca
    llegaban a conservarse.
    """

    def cleaner_options(self):
        options = super().cleaner_options()
        options['links'] = False
        return options


def safe_html_transform(content, context=None):
    """
    Sanitiza HTML usando una subclase de SafeHTML.scrub_html() de
    Products.PortalTransforms, que respeta valid_tags, nasty_tags y
    custom_attributes del panel de Plone (@@filter-controlpanel /
    plone.registry IFilterSchema). Se desactiva Cleaner.links para que las
    etiquetas ``<link>`` puedan gobernarse por valid_tags (no se eliminan todas
    por defecto del cleaner).

    Si en el panel está marcado «Deshabilitar filtrado HTML»
    (IFilterSchema.disable_filtering), se devuelve el contenido sin modificar,
    igual que el transform safe_html estándar.

    Cuando el filtrado sí se aplica, los atributos on* (onmouseout, onclick,
    etc.) se eliminan porque safe_attrs_only=True usa lxml.html.defs.safe_attrs,
    que no los incluye.

    Devuelve el HTML filtrado. Si falla, loguea el error y devuelve el
    contenido original sin modificar.
    """
    import logging as _logging
    _logger = _logging.getLogger('genweb6.core')
    try:
        registry = getUtility(IRegistry)
        settings = registry.forInterface(IFilterSchema, prefix='plone')
        if settings.disable_filtering:
            return content
    except Exception:
        pass
    try:
        transformer = _GenwebSafeHTML()
        return transformer.scrub_html(content)
    except Exception as exc:
        path = ''
        if context is not None:
            try:
                path = context.virtual_url_path()
            except Exception:
                pass
        _logger.error('Error aplicando safe_html [%s]: %s', path, exc)
    return content


def set_pdf_metadata(pdf_path, title, language):
    """Metadatos de accesibilidad: idioma, título y bandera de etiquetado.

    «Etiquetado para accesibilidad» en visores PDF corresponde al diccionario
    MarkInfo (/Marked) en el catálogo. wkhtmltopdf no genera un árbol de
    estructura real (StructTreeRoot); solo marcamos metadatos coherentes con
    Lang y título. Un PDF plenamente PDF/UA suele requerir motor con salida
    etiquetada o post-procesado (p. ej. Acrobat «Reconocer texto» / etiquetar).
    """
    try:
        import pikepdf
        from Products.CMFPlone.utils import safe_unicode
    except ImportError as exc:
        logger.warning('set_pdf_metadata: pikepdf no disponible: %s', exc)
        return
    title = safe_unicode(title) if title is not None else u''
    language = safe_unicode(language) if language is not None else u'ca'
    if not language.strip():
        language = u'ca'
    try:
        with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
            with pdf.open_metadata() as meta:
                meta['dc:title'] = title
                meta['dc:language'] = language
            pdf.Root['/Lang'] = pikepdf.String(language)
            pdf.Root['/MarkInfo'] = pikepdf.Dictionary(
                Marked=True,
                Suspects=False,
            )
            pdf.Root['/ViewerPreferences'] = pikepdf.Dictionary(
                DisplayDocTitle=True,
            )
            pdf.save(pdf_path)
    except Exception as exc:
        logger.exception(
            'set_pdf_metadata: error escribiendo metadatos en %s: %s',
            pdf_path,
            exc,
        )
