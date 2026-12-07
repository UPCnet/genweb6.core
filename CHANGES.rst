Changelog
=========

1.116 (unreleased)
------------------

- Nothing changed yet.


1.115 (2026-12-07)
------------------

* [UPD] Añadir genweb6.leia en reinstalables [Iago López]

1.114 (2026-12-04)
------------------

* [FIX] Cerca filtrada en col·leccions (search_filtered_content_pretty): error
  TypeError en cercar per text, perquè Title i Description hi són mètodes. Ara
  tampoc distingeix majúscules quan es combina amb etiquetes. [Iago López]


1.113 (2026-11-18)
------------------

* [ADD] Coloq.ia: restringir el widget a grupos (LDAP y locales) [Iago López]
  - Nuevo campo coloqia_groups en el panel de control: si tiene grupos, el
  widget (script o enlace) solo se muestra a los usuarios que pertenecen a
  alguno; vacío, se muestra a todo el mundo como hasta ahora.
  - Vocabulario genweb6.core.ColoqiaGroups: busca en LDAP por cn=*texto* (sin
  la caché por id exacto del plugin) y en los grupos locales por id y título.
  Mínimo 3 caracteres, ordena exacto/empieza por/contiene y devuelve 10.
  - Solo se pueden guardar grupos existentes (Choice validado contra acl_users).
  - Nueva vista @@coloqia-update-registry para registrar/actualizar los campos
  del registry sin reinstalar el paquete.

1.112 (2026-11-16)
------------------

* [UPD] Analytics: webstats_js al footer y nuevo tocador move_webstats_js_to_head [Iago López]
  Plone 6.0.11 añadió el campo webstats_head_js (cabecera); webstats_js
  queda para el footer. Los sites tenían el gtag en webstats_js, que genweb
  pintaba en el head (commit 5610650).
  - Nuevo tocador @@move_webstats_js_to_head: mueve webstats_js a
  webstats_head_js, vacía webstats_js y muestra los viewlets plone.analytics
  y plone.analytics.head. Acepta dry_run=1 y se puede relanzar.
  - Se deshace 5610650: resources.pt ya no pinta webstats_js en el head y
  plone.analytics vuelve a ser visible en el footer (viewlets.xml).
  Hay que lanzar el tocador en cada site después de desplegar.

1.111 (2026-11-16)
------------------

* [FIX] bulk_change_creator: permitir relanzarlo cuando ya no es creator [Iago López]
  - list_creators incluye también usuarios con rol local Owner o que son _owner,
  para poder seleccionar al antiguo usuario aunque ya no figure en creators.
  - Procesar también objetos donde el antiguo usuario sigue siendo _owner.
* [FIX] Gestión de portlets: guardar col-md con la URL absoluta del contexto [Iago López]
  El JS de @@manage-homeportlets / @@manage-subhome llamaba a @@set-portlethomemanager-span con una URL relativa construida con el id del objeto. Desde .../objeto/@@manage-homeportlets resolvía a .../objeto/objeto/@@set-portlethomemanager-span, que antes funcionaba por adquisición y con Plone 6.0.15 (CMFCore 3.7, explicitacquisition) da 404. Las plantillas pasan data-context-url y el JS usa esa URL absoluta.
* [ADD] Panel de control Coloq.ia en Connexions [Iago López]
  Nuevo controlpanel @@coloqia-controlpanel (solo Managers) con activar/desactivar, modo script o pestaña nueva, coloqia_script y coloqia_url. Viewlet solo en vistas de visualización y con Coloq.ia activo. Helper @@setup_coloqia para registrar campos y configlet en sitios existentes. Traducciones ca/es/en.
* [UPD] EasyForm: activar el campo Likert en allowedFields [Iago López]
* [UPD] Ocultar el aviso de Plone sin soporte de mantenimiento en overview-controlpanel [Iago López]
  Plone 6.0.15 muestra siempre el aviso 'out of maintenance support', que confunde a los usuarios. Se parchea plone_maintenance_warning para devolver False; el aviso de soporte de seguridad se mantiene.
* [FIX] bulk_change_creator: quitar el rol local Owner al antiguo creador [Iago López]
  changeOwnership solo cambiaba _owner; el usuario antiguo conservaba el rol
  local Owner (y user:<antiguo> en allowedRolesAndUsers), por lo que seguía
  pudiendo editar el contenido aunque perdiera sus permisos globales.
  - Quitar Owner al antiguo creador y asignarlo al nuevo (como changeOwnershipOf).
  - Procesar también objetos donde el antiguo tiene Owner sin figurar en creators.
  - reindexObjectSecurity del subárbol al final (roles locales heredados).
  - Pasar el usuario y no el MemberData a changeOwnership.
* Update regex pattern for login URL validation [Iago López Fernández]
* Update regex pattern for URL matching [Iago López Fernández]
* Add 'genweb6.guni' to LIST_PRODUCTS [Iago López Fernández]

1.110 (2026-11-02)
------------------

* [FIX] Dependabot: subir pip 26.2.2, setuptools 79.0.1 y wheel 0.48.0 [Iago López]
*  [Iago López]
* setuptools se queda en 79.x: desde la 80.x zc.buildout 4.1.4 no encuentra [Iago López]
* setuptools.package_index y desde la 82 desaparece pkg_resources (Plone 6.0.15). [Iago López]

1.109 (2026-11-02)
------------------

* Merge remote-tracking branch 'origin/plone_6_0_15' [pmarinas]
* Merge remote-tracking branch 'origin/develop' [pmarinas]
* [FIX] carousel: make image clickable and use target URL for Link items [Clàudia Andreu]

1.108 (2026-10-21)
------------------

* [ADD] helper setup_new_cas_url [Iago López]

1.107 (2026-09-10)
------------------

* Merge remote-tracking branch 'origin/develop' [Iago López]
* [UPD] download_file - que puedan usarlo los webmasters [Iago López]
* [ADD] Sobrescribir pagina resolveuid para que en vez de dar error si el resolveuid no existe reedirija a 404 [Iago López]
* [FIX] download_files PDF export for TinyMCE picture-variant images [Clàudia Andreu]

1.106 (2026-07-15)
------------------

* [UPD] Improve tabular listing markup for responsive column styling. [Clàudia Andreu]
*  [Clàudia Andreu]
* Replace text-nowrap with semantic listing-tabular field classes so title and description columns can wrap and scale correctly. [Clàudia Andreu]
* [FIX] Identify language changes in UI fragments for WCAG 3.1.2 [Clàudia Andreu]
*  [Clàudia Andreu]
* Add lang attributes to language selector labels and the genweb UPC brand, [Clàudia Andreu]
* and translate hardcoded English UI strings (carousel controls, close buttons, [Clàudia Andreu]
* footer navigation) so screen readers use the correct language. [Clàudia Andreu]
* [FIX] Add accessible names to image-only and empty links (WCAG 1.12) [Clàudia Andreu]
*  [Clàudia Andreu]
* Ensure links in header, hero, carousels, portlets and listings expose [Clàudia Andreu]
* descriptive text via visually-hidden spans instead of relying on empty [Clàudia Andreu]
* anchors or icon-only controls. [Clàudia Andreu]
* [FIX] Use unique desktop/mobile IDs for nav submenu opener labels [Clàudia Andreu]
*  [Clàudia Andreu]
* Fix WCAG 1.9 explicit label association by scoping opener ids per nav render and avoiding duplicate for/id pairs across header instances. [Clàudia Andreu]
* [FIX] Associate nav submenu opener checkboxes with their labels [Clàudia Andreu]
*  [Clàudia Andreu]
* Fix WCAG 1.9 by adding matching id/for on opener inputs and unique IDs per desktop/mobile nav render. [Clàudia Andreu]
* [FIX] Omit empty portlet lists when there are no items [Clàudia Andreu]
*  [Clàudia Andreu]
* Hide ul.list-group-flush markup unless collection or RSS portlets [Clàudia Andreu]
* have items, per accessibility audit requirement 1.3. [Clàudia Andreu]
* [UPD] Quitar campos obligatorios controlpanel metadades [Iago López]
* [FIX] Add li children to livesearch results ul in searchBox [Clàudia Andreu]

1.105 (2026-06-30)
------------------

* [FIX] Corregir envío del correo de exportación async en el worker Huey. [Iago López]
*  [Iago López]
* Delegar en MailHost.send() para serializar con CRLF y evitar el error SMTP [Iago López]
* "Bare linefeed (LF) not allowed" en servidores estrictos. [Iago López]
*  [Iago López]
* Co-authored-by: Cursor <cursoragent@cursor.com> [Iago López]

1.104 (2026-06-26)
------------------

* [UPD] Cambiar literal portlet static [Iago López]

1.103 (2026-06-25)
------------------

* [UPD] Mejora traduccion download_files [Iago López]

1.102 (2026-06-25)
------------------

* [FIX] metadades log [Clàudia Andreu]

1.101 (2026-06-25)
------------------

* [UPD] metadades log [Clàudia Andreu]

1.100 (2026-06-23)
------------------

* Merge remote-tracking branch 'origin/develop' [Iago López]
* [ADD] extended log to neteja-metadades [Clàudia Andreu]
* [ADD] download_files async [Iago López]
* [ADD] Sobrescribir portlet static para añadir nuevo campo para esconder titulo [Iago López]

1.99 (2026-06-16)
-----------------



1.98 (2026-06-11)
-----------------

* [ADD] images to RSS 2.0 feed [Clàudia Andreu]
* [DEL] uninstall registry [Iago López]

1.97 (2026-05-12)
-----------------

* [UPD] netejar_metadades - Añadir nuevos grupos y gestionar mensaje de error [Iago López]
* Revert f3bf98cb022fc01a091ae16f5d1356893ace03dd [ADD] weglot control panel [Iago López]
* [UPD] No mostrar logs de scss.ast [Iago López]
* [UPD] Livesearch a partir del tercer caracter [Iago López]
* [FIX] Permisos workflows Webmaster [Iago López]
* FIX: bug on last_data_update, and return domains [Rubén Padilla Mateu]
* FIX: retrieve real last_data_update from genwebStats [Rubén Padilla Mateu]
* [UPD] Añadir genweb6.rrhh a reinstall_all_genweb_products [Iago López]

1.96 (2026-04-21)
-----------------

* [UPD] Personalizar mensaje de test @@site-controlpanel [Iago López]

1.95 (2026-04-21)
-----------------

* [UPD] Registrar iconos que se usan en los tipos de contenido creados [Iago López]
* [UPD] Mejora resources css [Iago López]
* [UPD] genweb_stats tener en cuenta los ficheros js o css [Iago López]
* [UPD] Retirar cambio de filtrar como el Tiny contenido existentes [Iago López]
* FIX last date update on instances [Rubén Padilla Mateu]
* [UPD] Sin CAS activo no hacemos login automatico [Iago López]
* ADD custom_css and custom_js to genweb_stats view [Rubén Padilla Mateu]
* [UPD] literal servei metadades [Clàudia Andreu]

1.94 (2026-04-07)
-----------------

* [UPD] Añadir logs al clean_pdfs [Iago López]
* [UPD] Mejorar accesibilidad de los pdf generados [Iago López]
* [UPD] Cambiar logo al de la UPC en los meta og:image y similares cuando no hay imagen [Iago López]
* UPD genweb_stats view with info about url being in [Rubén Padilla Mateu]
* cache domains and site having custom css [Rubén Padilla Mateu]
* [UPD] Porlet multicollection, en random no fijar el limit a 1 si no se pone valor [Iago López]
* [UPD] Contenidos existentes añadir filtro de safe_html_transform, ahora se tiene en cuenta la configuracion de filter-controlpanel [Iago López]
* [ADD] Añadir vista export-group-permissions para exportar grupos con permisos asignados en un JSON [Iago López]
* Merge remote-tracking branch 'origin/master' into develop [Rubén Padilla Mateu]
* UPD genwebStats view [Rubén Padilla Mateu]
* [UPD] Mejoras download_files [Iago López]
* [ADD] weglot control panel [Clàudia Andreu]

1.93 (2026-03-02)
-----------------

* [ADD] Añadir vista force_seo_noindexnofollow [Iago López]
* [UPD] SEO noindex, nofollow solo es añadido en el momento de creacion de un contenido dentro de shared o media, el usuario puede modificar el valor durante este proceso [Iago López]
* [UPD] seo behavior for shared and media folders [Clàudia Andreu]
* [UPD] SEO behavior for shared and media folders [Clàudia Andreu]
* [FIX] SEO settings for shared folders [Clàudia Andreu]
* [ADD] checkbox to SEO settings to inherit SEO [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [UPD] SEO noindex inheritance from parent folders [Clàudia Andreu]
* class txt por content-txt [Iago López]
* [FIX] Solucionar error modificar fixStart por fixEnd [pmarinas]
* perf(navtree): cache por request y path en GlobalSectionsViewlet [RENDIMIENTO] Sustituir @memoize por cache a nivel de request keyed por navtree_path: varias instancias del viewlet (header, footer, etc.) comparten un solo cálculo por path en lugar de una por instancia; reduce 5+ navtree a 1-2por request y evita 15k+ cargas ZODB repetidas. [pmarinas]

1.92 (2026-02-12)
-----------------

* [ADD] Añadir vista force_seo_noindexnofollow [Iago López]
* [UPD] SEO noindex, nofollow solo es añadido en el momento de creacion de un contenido dentro de shared o media, el usuario puede modificar el valor durante este proceso [Iago López]
* [UPD] seo behavior for shared and media folders [Clàudia Andreu]
* [UPD] SEO behavior for shared and media folders [Clàudia Andreu]
* [FIX] SEO settings for shared folders [Clàudia Andreu]
* [ADD] checkbox to SEO settings to inherit SEO [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [UPD] SEO noindex inheritance from parent folders [Clàudia Andreu]
* class txt por content-txt [Iago López]
* [FIX] Solucionar error modificar fixStart por fixEnd [pmarinas]
* perf(navtree): cache por request y path en GlobalSectionsViewlet [RENDIMIENTO] Sustituir @memoize por cache a nivel de request keyed por navtree_path: varias instancias del viewlet (header, footer, etc.) comparten un solo cálculo por path en lugar de una por instancia; reduce 5+ navtree a 1-2por request y evita 15k+ cargas ZODB repetidas. [pmarinas]

1.91 (2026-02-11)
-----------------

* Merge remote-tracking branch 'origin/develop' [pmarinas]
* [RENDIMIENTO] Añadir lazy loading en las imagenes [pmarinas]
* [RENDIMIENTO] Optimización del menú de navegación [pmarinas]
* [RENDIMIENTO] Optimización del selector de idiomas [pmarinas]
* [UPD] Mejora viewlet resources [Iago López]
* [ADD] images to RSS [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]

1.90 (2026-02-05)
-----------------

* Merge branch 'develop' [Clàudia Andreu]
* [ADD] skip to content button [Clàudia Andreu]
* [UPD] Comentar cache getCASSettings [Iago López]
* [UPD] Que no pete el viewlet de resources si los css estan mal [Iago López]

1.89 (2026-01-29)
-----------------

* [UPD] filtered collection view [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [ADD] filtered search view [Clàudia Andreu]
* [UPD] Poder tener varios tabs en una misma pantalla [Iago López]
* [UPD] unify event and news behavior [Clàudia Andreu]

1.88 (2026-01-27)
-----------------

* [FIX] Cambiar classes de portlets (img, txt) para evitar conflictos [Iago López]

1.87 (2026-01-26)
-----------------

* [FIX] metadades service [Clàudia Andreu]

1.86 (2026-01-26)
-----------------

* [UPD] multiviewcollection portlet behavior [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [UPD] multiviewcollection events portlet behavior [Clàudia Andreu]
* [UPD] Mejora vista album [Iago López]
* [ADD] encrypted pdfs warning [Clàudia Andreu]
* [ADD] encrypted pdfs warnings [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [ADD] checkbox to disable news image [Clàudia Andreu]
* [UPD] Nuevo campo accordion [Iago López]

1.85 (2026-01-21)
-----------------

* [UPD] neteja metadades form behavior [Clàudia Andreu]
* [UPD] spinner style [Clàudia Andreu]
* [ADD] alert to neteja metadades + [UPD] spinner behavior [Clàudia Andreu]
* [ADD] alert to neteja metadades [Clàudia Andreu]
* [UPD] spinner mesures [Clàudia Andreu]
* [ADD] checkbox to disable event image [Clàudia Andreu]
* [ADD] accordion items expanded checkbox [Clàudia Andreu]
* [FIX] Limpiar URLs de vistas de archivos binarios (@@display-file, @@download) para que funcione el SSO [pilar.marinas]
* Update login URL patterns for redhood subdomains [Iago López Fernández]
* Update URL pattern [Iago López Fernández]
* [RENDIMIENTO] Mejorar cache de grupos [Pilar Marinas]

1.84 (2025-12-09)
-----------------

* feat(ldap-cache): implementar cache híbrido para LDAP [Pilar Marinas]
*  [Pilar Marinas]
* - getUserByAttr: Cache por request (seguro para CSRF) [Pilar Marinas]
* - Se limpia automáticamente al finalizar el request [Pilar Marinas]
* - Evita 2000+ queries LDAP por request [Pilar Marinas]
* - Cada usuario tiene su propio cache aislado [Pilar Marinas]
*  [Pilar Marinas]
* - getGroups: Cache global 60s (seguro porque no afecta CSRF) [Pilar Marinas]
* - Grupos cambian poco y no identifican usuarios [Pilar Marinas]
* - Mejora significativa en queries LDAP repetidas [Pilar Marinas]
* - Thread-safe con lock para multi-Zope [Pilar Marinas]
*  [Pilar Marinas]
* Beneficios: [Pilar Marinas]
* - Performance: reduce queries LDAP drásticamente [Pilar Marinas]
* - Seguridad: no causa problemas de CSRF Token [Pilar Marinas]
* - Multi-Zope: funciona correctamente en zc1-zc4 [Pilar Marinas]

1.83 (2025-12-01)
-----------------

* [RENDIMIENTO]cache ldap instance.memoize por request [Pilar Marinas]
* [UPD] download_files view permissions [Clàudia Andreu]

1.82 (2025-11-18)
-----------------

* [FIX] Traduccion Imatge [Iago López]

1.81 (2025-11-14)
-----------------

* [UPD] URLs que pueden hacer login [Iago López]

1.80 (2025-11-14)
-----------------

* [FIX] Add .DS_Store a gitignore [Pilar Marinas]
* [PENTEST] Solucionar vulnerabilidades password reset [Pilar Marinas]
* [PENTEST] Que no puedan subir codigo malicioso en el portrait del usuario solo permitir jpg, png y webp [Pilar Marinas]
* refactor: mover imports de validación junto a changeMemberPortrait [Pilar Marinas]
*  [Pilar Marinas]
* - Imports específicos movidos justo antes de la función [Pilar Marinas]
* - Facilita eliminación futura si se remueve la función [Pilar Marinas]
* - Mantiene convención de patches.py [Pilar Marinas]
* feat: añadir prints informativos a tests de portrait validation [Pilar Marinas]
*  [Pilar Marinas]
* - Prints con emojis para mejor visibilidad [Pilar Marinas]
* - Estructura jerárquica descriptiva en cada test [Pilar Marinas]
* - Test resumen (test_zzz_summary) con estadísticas completas [Pilar Marinas]
* - 18 tests totales con seguimiento visual del progreso [Pilar Marinas]
* - Conforme a las convenciones de plone6-testing.mdc [Pilar Marinas]
* test(security): añade tests unitarios e integración para portrait validation [Pilar Marinas]
*  [Pilar Marinas]
* - 14 tests unitarios de validación por magic bytes [Pilar Marinas]
* - 3 tests de integración con el sistema completo [Pilar Marinas]
* - Tests de escenarios de seguridad reales [Pilar Marinas]
* - Verifica rechazo de PHP, shell scripts y otros maliciosos [Pilar Marinas]
* - Verifica aceptación solo de JPG, PNG, WEBP [Pilar Marinas]
*  [Pilar Marinas]
* Todos los tests pasaron: 17/17 [Pilar Marinas]
* fix(security): validación robusta de portrait upload por contenido real [Pilar Marinas]
*  [Pilar Marinas]
* Implementa validación de seguridad para prevenir subida de archivos maliciosos [Pilar Marinas]
* en el campo portrait del perfil de usuario. [Pilar Marinas]
*  [Pilar Marinas]
* Cambios: [Pilar Marinas]
* - Añade validación por magic bytes en validations.py [Pilar Marinas]
* - Actualiza PortraitUploadAdapter para validar antes de procesar [Pilar Marinas]
* - Mejora manejo de errores en changeMemberPortrait patch [Pilar Marinas]
* - Añade mensajes de error traducidos (ca, es, en) [Pilar Marinas]
* - Implementa whitelist estricta: solo JPG, PNG, WEBP [Pilar Marinas]
*  [Pilar Marinas]
* Seguridad: [Pilar Marinas]
* - Valida contenido real del archivo (magic bytes), no extensión [Pilar Marinas]
* - Rechaza archivos antes de guardarlos [Pilar Marinas]
* - Añade logs de auditoría para intentos maliciosos [Pilar Marinas]
* - Previene upload de PHP, scripts y otros archivos peligrosos [Pilar Marinas]
*  [Pilar Marinas]
* Closes: Vulnerabilidad de upload de shell.php en portrait [Pilar Marinas]
* [UPD] purge_varnish_paths - Comprobar que esta marcado purgingEnabled [Iago López]
* [FIX] Que se vea siempre la descripción del campo en edición aunque lo tengas en readonly [Pilar Marinas]
* [UPD] purge_varnish_paths - obtener request de otra forma si no lo tiene [Iago López]
* [FIX] footer translation [Iago López]

1.80 (unreleased)
-----------------

* [MERGE] develop [Iago López]
* [RENDIMIENTO]cache ldap instance.memoize por request [Pilar Marinas]
* feat(performance): añadir @ram.cache 60s a getUserByAttr y getGroups [Pilar Marinas]
*  [Pilar Marinas]
* - Implementación con plone.memoize.ram para cache compartida entre ZEO clients [Pilar Marinas]
* - Cache key basada en time() // 60 para expiración automática cada 60s [Pilar Marinas]
* - getUserByAttr: cachea por (name, value, has_pwd) [Pilar Marinas]
* - getGroups: cachea por (dn, attr, has_pwd) [Pilar Marinas]
* - Ventaja vs cache local: compartida entre todos los workers/ZEO clients [Pilar Marinas]
* - Compatible con multi-ZEO (no requiere invalidación manual) [Pilar Marinas]
* - Para testing en PRE antes de decidir vs cache local conservadora [Pilar Marinas]
* [UPD] download_files view permissions [Clàudia Andreu]

1.79 (2025-10-14)
-----------------

* [FIX] *.po [Iago López]

1.78 (2025-10-14)
-----------------

* [FIX] translations [Clàudia Andreu]
* [UPD] Mejorar visualizacion vista album con filtros [Iago López]

1.77 (2025-09-23)
-----------------

* [UPD] Metadades API variable name [Clàudia Andreu]
* [UPD] Mejorar vista filtered_contents_search_album [Iago López]
* [ADD] helper reinstall_all_genweb_products [Iago López]
* [ADD] helper fix_cas_controlpanel [Iago López]
* [FIX] CAS setup [Iago López]

1.76 (2025-09-15)
-----------------

* [DEL] ipdb [Iago López]

1.75 (2025-09-15)
-----------------

* [UPD] Mover controlpanel de metadades + [ADD] Toucher para cargar datos al controlpanel de metadades [Iago López]
* [UPD] control panel description [Clàudia Andreu]
* Merge branch 'api-test' into develop [Clàudia Andreu]
* [ADD] indicadors to Portal Neteja de Metadades [Clàudia Andreu]

1.74 (2025-09-10)
-----------------

* [FIX] Solve merge [Iago López]
* [UPD] Portal Metadades description [Clàudia Andreu]
* Merge branch 'api-test' of github.com:UPCnet/genweb6.core into api-test [Clàudia Andreu]
* [UPD] Portal Metadades view [Clàudia Andreu]
* [UPD] Add governpre.upc.edu normal login [Iago López]
* Merge branch 'api-test' of github.com:UPCnet/genweb6.core into api-test [Clàudia Andreu]
* [UPD] netejar metadades [Clàudia Andreu]
* [ADD] PyPDF2 package required [Iago López]
* [UPD] metadades xmls [Clàudia Andreu]
* [UPD] metadades control panel [Clàudia Andreu]
* [ADD] first version of Neteja de Metadades [Clàudia Andreu]
* [UPD] Nueva vista: filtered_contents_search_album_view [Iago López]
* [ADD] Nueva vista: filtered_contents_search_album_view [Iago López]

1.73 (2025-07-01)
-----------------

* [FIX] socialtoolsViewlet - eventos recurrentes [«Iago]
* [UPD] No cambiar valores de CAS si ya estan configurados [«Iago]
* [UPD] Modificar portlet banners para que pille solo los portlets de la carpeta banners-ca/es/en [«Iago]
* [FIX] Modificar version artifact para que no de error ci [Pilar Marinas]
* [FIX] Modificar versions paquete para que no de error ci [Pilar Marinas]

1.72 (2025-06-18)
-----------------

* [UPD] Subir timeout de 2 a 5 en los contenidos existentes [«Iago]

1.71 (2025-06-03)
-----------------

* [FIX] plone.app.event.browser.event_listing.pt - Cerrar bien span [«Iago]
* [FIX] Continguts existents - donde llamamos el BeautifulSoup [«Iago]
* [FIX] logger query_index [«Iago]
* [FIX] Arreglar cuando no carga bien el menu de cabecera porque el contenido no tiene bien puesto el idioma [«Iago]
* [UPD] Traducciones contenido existente [«Iago]
* [UPD] Content rules: Manage rules - Añadir webmaster al permiso [«Iago]
* [UPD] reduced timeout and [ADD] user feedback for empty response [Clàudia Andreu]
* [FIX] Sobreescribir query_index para que no de error si no hay record.keys in range max [pilar.marinas]

1.70 (2025-05-20)
-----------------



1.69 (2025-05-20)
-----------------

* [UPD] monkey patches for album views [«Iago]
* [DEL] unused function [Clàudia Andreu]
* [ADD] monkey patches for album views [Clàudia Andreu]

1.68 (2025-05-20)
-----------------

* [UPD] Modificar template correo formularios [Iago López Fernández]
* [UPD] Cambiar como llamamos a las macros [«Iago]
* [FIX] macro calls when it cannot be found on the context [Alberto Durán]
* [ADD] new template for mail body [Clàudia Andreu]
* [FIX] Quitar llamada a js no existente - document_image.min.js [Iago López]
* [FIX] social tools concurrent events bug [Clàudia Andreu]
* [FIX] events leadimage [Clàudia Andreu]
* [FIX] show lead image [Iago López]
* [FIX] show lead image [Clàudia Andreu]
* [UPD] carousel template [Clàudia Andreu]
* [ADD] Patch - Sobreescribir cal_data para que funcione el portlet de calendario con colecciones [Iago López]
* [UPD] Action Documentacion - Cambiar permisos [Iago López]
* [ADD] new button linked to genweb documentation [Clàudia Andreu]

1.67 (2025-04-09)
-----------------

* [UPD] new event collection portlet [Iago López]
* [ADD] new carousel with links [Clàudia Andreu]
* [FIX] new events collection portlet [Clàudia Andreu]
* [UPD] new event collection portlet [Iago López]
* [ADD] new event collection portlet [Clàudia Andreu]
* [FIX] SEO title y description [Iago López]

1.66 (2025-03-26)
-----------------

* [UPD] Cambio literal [Iago López]

1.65 (2025-03-25)
-----------------

* [ADD] links to default view [Clàudia Andreu]
* [ADD] Añadir campos de SEO - titulo y descripcion | Añadirlo behavior SEO a LRF [Iago López]

1.64 (2025-03-10)
-----------------

* [FIX] Solucionar error TOO_MANY_REDIRECTS SSO in portlet [Iago López]
* [FIX] Solucionar error TOO_MANY_REDIRECTS SSO [Iago López]
* [UPD] Cambio de literal Title line [Iago López]
* [FIX] Header viewlet [Iago López]

1.63 (2025-03-07)
-----------------

* [UPD] Añadir icono al nuevo contenido existing content [Iago López]
* [FIX] Solucionar error TOO_MANY_REDIRECTS SSO [Pilar Marinas]
* [UPD] Añadir nuevos directorios en el robots.txt [Iago López]
* [UPD] Cambios controlpanel cabecera [Iago López]
* [UPD] Quitar collective.behavior.seo [Iago López]
* [UPD] Cambios controlpanel cabecera [Iago López]
* [ADD] new tiny format for headers [Clàudia Andreu]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [UPD] fields in header-controlpanel [Clàudia Andreu]
* [UPD] Quitar collective.behavior.seo y traer funcionalidad necesaria en el paquete [Iago López]
* [UPD] Quitar twitter del compartir [Iago López]
* [FIX] way of scan paths in linkchecker_intranet [Alberto Durán]
* [FIX] linkchecker intranet view to be more verbose [Alberto Durán]
* Merge branch 'develop' of github.com:UPCnet/genweb6.core into develop [Clàudia Andreu]
* [ADD] New content type- existing content [Clàudia Andreu]

1.62 (2025-02-18)
-----------------

* [FIX] linkchecker_intranet - Quitar salto de linea que provoca error [Iago López Fernández]
* [UPD] linkchecker intranet objects view [Alberto Durán]

1.61 (2025-02-18)
-----------------

* [ADD] linkchecker intranet objects view [Alberto Durán]
* [FIX] monkey patch get_base_path [Clàudia Andreu]
* [ADD] new inline format for tiny [Clàudia Andreu]
* [UPD] removed author from search template [Clàudia Andreu]
* [UPD] monkey patch for get_base_path [Clàudia Andreu]

1.60 (2025-02-10)
-----------------

* [UPD] monkey patch for x-default hreflang [Alberto Durán]
* [UPD] format logger to get more info about instance [Alberto Durán]
* [WIP] x-default hreflang [Clàudia Andreu]

1.59 (2025-02-03)
-----------------

* REMOVE oidc and use cas [ruben.padilla.mateu]

1.58 (2025-02-03)
-----------------

* [FIX] hreflang default [Clàudia Andreu]
* [ADD] override hreflang x-default [Clàudia Andreu]
* [FIX] Portlet new_existing_content - Revisar correctamente si podemos ver el contenido [Iago López]
* [UPD] Controlpanel resources - Mostrar error si los css puestos no son correctos [Iago López]
* [FIX] way of load Document(Page) in existing content - INTERNAL [root]
* [FIX] way of calculate customize_tab [root]
* [UPD] Comparteix - afegir bluesky [Iago López]
* TEST OIDC in replacement of CAS [ruben.padilla.mateu]
* Merge branch 'master' of github.com:UPCnet/genweb6.core [ruben.padilla.mateu]
* TEST OIDC addition in replacement of CAS [ruben.padilla.mateu]
* [FIX] Field image not required [Iago López]

1.57 (2024-12-11)
-----------------

* [UPD] Añadir opciones para el SEO [Iago López]

1.56 (2024-12-10)
-----------------

* [ADD] Behavior imagen para los enlaces [Iago López]
* [ADD] SEO behavior [Iago López]
* [UPD] Portlet banner - Aumentar limite a 10 y personalizar mensaje de error [Iago López]
* [UPD] Añadir nueva vista a las colecciones - event_listing [Iago López]
* [UPD] Literal etiquetas del buscador [Iago López]

1.55 (2024-10-08)
-----------------

* [ADD] toucher fix_icon_field_banners [Iago López]
* [UPD] No abrir login en modal [Iago López]

1.54 (2024-09-26)
-----------------

* [UPD] Cambios en el login [Iago López]

1.53 (2024-09-25)
-----------------

* Merge remote-tracking branch 'origin/feature/build_from_JSON' [Iago López]

1.52 (2024-09-25)
-----------------

* [FIX] Solucionar error que no genera bien el menu de cabecera [Iago López]
* [UPD] Literal [Iago López]
* [UPD] Literal [Iago López]
* [FIX] SSO login en ficheros o imagenes [Iago López]
* [UPD] news_listing - No mostrar expirados [Iago López]
* [FIX] Solucionar error que no genera bien el menu de cabecera [Iago López]

1.51 (2024-07-30)
-----------------

* [ADD] Depedency package xmltodict [Iago López]
* Merge remote-tracking branch 'origin/feature/build_from_JSON' [Iago López]

1.50 (2024-07-30)
-----------------

* Make max_size field as int field [ruben.padilla.mateu]
* Added easyform max size behavior and validator [ruben.padilla.mateu]

1.49 (2024-07-17)
-----------------

* [Deshacer] 1ab94e [Iago López]
* [UPD] Añadir Linkedin en las redes sociales para compartir [Iago López]
* [UPD] TinyMCE quitar autosave [Iago López]
* [UPD] Webmaster tambien puede editar el campo de esconder el login de la cabecera [Iago López]
* [UPDATE] agregar permisos al editor para administrar portlets [Clàudia Andreu]
* Added editors permission to purge cache [ruben.padilla.mateu]

1.48 (2024-06-19)
-----------------

* [UPD] TinyMCE añadir autosave [Iago López]
* Merge branch 'master' of github.com:UPCnet/genweb6.core [ruben.padilla.mateu]
* Added inline style colors for tinymce [ruben.padilla.mateu]
* [ADD] Añadir documento con imagen como vista por defecto de las carpetas [Iago López]
* FIX hero estandar image showing alt message [ruben.padilla.mateu]
* [UPD] Quitar text-truncate-2 de los titulares de los elementos de los portlets [Iago López]
* [ADD] Indexer searchabletext para documentimage [Iago López]
* [UPD] Añadir timeout de 12 horas en el setup [Iago López]

1.47 (2024-05-29)
-----------------

* [ADD] Helper update_session_timeout [Iago López]
* [UPD] Viewlet genweb.newsdate - Que lo vea todo el mundo [Iago López]
* [ADD] Comentario [Iago López]

1.46 (2024-05-15)
-----------------

* [FIX] Portlet navegación, problema con los enlaces [Iago López]
* [UPD] Permitir a Editor ver contenido caducado en el folder_contents [Iago López]
* Merge branch 'master' of github.com:UPCnet/genweb6.core [ruben.padilla.mateu]
* FIX disconnect translations - added modify_translations override [ruben.padilla.mateu]

1.45 (2024-05-07)
-----------------

* [UPD] linters and dependencies for tests [Alberto Durán]
* [FIX] genweb_stats view for sites with huge amount of users [Alberto Durán]
* [UPD] Patches RelationChoice y RelationList permitir buscar contenidos en cualquier idioma [Iago López]
* [ADD] Update last login time in memberdata tool after login [Alberto Durán]
* [UPD] Permitir a Webmaster ver contenido caducado en el folder_contents [Iago López]

1.44 (2024-04-23)
-----------------

* Arreglar colecciones rotas criterios migrador [Pilar Marinas]

1.43 (2024-04-18)
-----------------

* [FIX] Error cuando no hay css personalizado al entrar dentro del tiny [Iago López]

1.42 (2024-04-08)
-----------------

* [ADD] Añadir packet a plone.default_page_types [Iago López]

1.41 (2024-04-02)
-----------------

* [UPD] Traducciones [Iago López]
* [UPD] viewlet socialtools, añadir literal de compartir [Iago López]
* [UPD] Cambios cabecera [Iago López]

1.40 (2024-04-02)
-----------------

* [UPD] Traducciones [Iago López]
* [UPD] Nuevos estilos de cabecera [Iago López]
* [FIX] Portlet fullnews y multiviewcollection [Iago López]
* [UPD] Mostrar contenidos en Esborrany y otros estados si realmente puedes verlos con permisos [Iago López]
* [ADD] Permitir que la vista author funcione sobre un idioma [Iago López]
* [FIX] Actions URL [Iago López]
* [ADD] Añadir configuracion treu_icones_xarxes_socials [Iago López]

1.39 (2024-03-18)
-----------------

* [UPD] Tocador configure_urls_site_cache [Iago López]
* [ADD] Helper disable_easyform_fieldsets_view_mode - Deshabilita les pestañes en mode visualització [Iago López]

1.38 (2024-03-13)
-----------------

* [UPD] Hacer generico el JS del carousel pause [Iago López]
* [ADD] Añadir estilos custom del GW al tiny [Iago López]
* [UPD] robots.txt añadir */plantilles/* [Iago López]
* [FIX] Portlet new_existing_content - No pillaba bien el elemento seleccionado [Iago López]
* [Add] Añadir tocadores exclude_from_nav_images y exclude_from_nav_files [Iago López]
* [ADD] Añadir behaviors plone.locking y plone.translatable [Iago López]
* [FIX] EasyForm - corregir los campos de tipo richtext en el envio del mensaje [Iago López]
* [FIX] login_URL con came_from [Iago López]
* [UPD] Portlets esdeveniments, añadir descripcion [Iago López]
* [ADD] Traducciones varias [Iago López]

1.37 (2024-03-07)
-----------------

* [ADD] Permission WebMaster Manage Keywords [Pilar Marinas]
* [ADD] Products.PloneKeywordManager [Pilar Marinas]

1.36 (2024-03-07)
-----------------

* Moficada tile formulari existent para que solo permita seleccionar formularios [Pilar Marinas]
* [UPD] Hacer que toda la tile de destacat principal sea clicable [Iago López]
* [ADD] Añadir posibilidad de buscar por las etiquetas en la vista de search [Iago López]
* [ADD] Permisos para gestionar el borrado de fieldsets del EasyForm [Iago López]
* [ADD] Traducciones nombres de vista [Iago López]
* [UPD] Mostrar contenidos File y Image en la navegación [Iago López]
* [FIX] Quitar ticket de la url del login del CAS [Iago López]
* [UPD] Añadir selectores permitidos iconos tiny [Iago López]
* [UPD] Añadir mejora a los css compilados [Iago López]
* Que a webmaster le aparezca error si ha borrado el contenido interno en un portlet [Pilar Marinas]
* [UPD] Añadir permisos al Editor sobre el Easyform [Iago López]
* Solucionar bugs portlet new_existing_content solo lo muestra si lo puedes ver [Pilar Marinas]
* [UPD] Cambiar posicion contentleadimage + nuevo diseño [Iago López]
* [UPD] Añadir descripcion campo carousel [Iago López]
* [UPD] Carousel pause [Iago López]
* [ADD] Traducción not_show_image [Iago López]

1.35 (2024-02-21)
-----------------

* Borrado parche No mostrar excluidos de la navegación en colecciones [Pilar Marinas]

1.34 (2024-02-20)
-----------------

* [ADD] helper disable_viewlet [Iago López]
* [ADD] helper enable_viewlet [Iago López]

1.33 (2024-02-20)
-----------------

* [UPD] genweb.get.dxdocument.text.tinymce - Añadir salto de línea al final [Iago López]
* [FIX] genweb.get.dxdocument.text.tinymce - Que no pete si dejan una página vacía [Iago López]
* [UPD] Mejorar gestión plantillas propias del tinymce [Iago López]
* [FIX] migrationfixtemplates add  div class=mceTmpl in templates [Pilar Marinas]

1.32 (2024-02-19)
-----------------

* [FIX] configure_urls_site_cache [Iago López]
* configure_urls_site_cache [Pilar Marinas]
* configure_urls_site_cache [Pilar Marinas]
* [UPD] Eliminar opciones de vistas en contenido LRF [Iago López]
* [UPD] Carousel 4 imagenes añadir enlace en las imagenes [Iago López]
* Remove tile twitter [Pilar Marinas]
* [UPD] Add valid tags and attributes [Iago López]

1.31 (2024-02-13)
-----------------

* [FIX] Document.xml add mosaic properties [Iago López]
* [FIX] ADD marmoset para no eliminar imagenes data:... [Iago López]
* [FIX] No se podia subir imagenes al perfil [Iago López]
* [UPD] Añadir restriccion de carpetas shared en el robots.txt [Iago López]
* Traducciones [Iago López]

1.30 (2024-02-07)
-----------------

* [FIX] purge_all de todos los dominis visibles externamente [Pilar Marinas]

1.29 (2024-02-05)
-----------------

* [ADD] Enlaces en nueva pestaña en portlet de navegación [Iago López]

1.28 (2024-02-02)
-----------------

* [FIX] Link: Generar correctamente el enlace [Iago López]

1.27 (2024-01-31)
-----------------

* [FIX] Solucionar error que no genera bien el menu de cabecera [Iago López]
* [FIX] Open link in new window [Alberto Durán]
* [UPD] Añadir permisos al WebMaster par las acciones del EasyForm [Iago López]
* [UPD] Añadir permisos al WebMaster par las acciones del EasyForm [Iago López]
* [ADD] Patches RelationChoice y RelationList permitir buscar contenidos en cualquier idioma [Iago López]
* [UPD] Modificar visualización del portlet de agenda [Iago López]
* [ADD] Traducciones vista tabular [Iago López]
* [FIX] Tradiccoón portlet multi vista [Iago López]

1.26 (2024-01-15)
-----------------

* [FIX] Error viewlet socialtools not filename [Iago López]

1.25 (2024-01-12)
-----------------

* Traducciones workflows [Iago López]
* Add IDexteritySchema a nuestros contenidos para que si hay imagen haga del plone.app.caching.purge.py el purge class ScalesPurgePaths [Pilar Marinas]
* [FIX] Solve URL in domain UPC [Iago López]
* [UPD] registry purge false [Iago López]
* [DEL] ipdb [Iago López]

1.24 (2024-01-09)
-----------------

* Añadir nuevos estilos al tinymce [Iago López]
* [FIX] Bug permission sharing [Pilar Marinas]

1.23 (2023-12-15)
-----------------

* Modificar traducció purge [Pilar Marinas]

1.22 (2023-12-14)
-----------------

* [UPD] Recaptcha setup [Iago López]
* Traduccions purge [Pilar Marinas]
* Button purge varnish [Pilar Marinas]
* [ADD] No mostrar elementos excluidos de la navegación en colecciones [Iago López]
* [ADD] No mostrar elementos excluidos de la navegación en carpetas [Iago López]
* [FIX] setuphandlers.py, no cambiar logo si ya esta puesto [Iago López]
* [ADD] marmoset fix events_listing view [Iago López]
* [UPD] Traducciones [Iago López]
* [UPD] Traducciones [Iago López]

1.21 (2023-12-05)
-----------------

* [UPD] Evitar que peten los contenidos existentes mal configurados [Iago López]
* [UPD] Helper change_modify_view_template_permission_news_events parte de los eventos [Iago López]

1.20 (2023-12-04)
-----------------

* Comentar ram.cache porque la hace por zcX y el resto tiene datos incorrectos y añadir purge_all varnish [Pilar Marinas]

1.19 (2023-12-01)
-----------------

* Purge [Pilar Marinas]

1.18 (2023-11-30)
-----------------

* purge cache varnish si esta configurado [Pilar Marinas]
* [DEL] gw-css [Iago López]
* [UPD] View news_listing [Iago López]
* Purge varnish resources controlpanel [Pilar Marinas]
* [UPD] Cambiar vista coleccion eventos por event_listing [Iago López]
* Purge varnish header controlpanel [Pilar Marinas]
* Purge varnish paths [Pilar Marinas]
* [UPD] Cambiar vista coleccion eventos por event_listing [Iago López]
* [UPD] Invertir orden colecciones aggregator [Iago López]
* [UPD] No permitir que los usuarios editen la vista de las noticias y eventos [Iago López]
* [FIX] Evitar error menu cabecera cuando tenemos un enlace interno apuntando a un objeto no publico [Iago López]
* Purge varnish [Pilar Marinas]
* Purge varnish header controlpanel [Pilar Marinas]
* Purge varnish [Pilar Marinas]
* Purge varnish [Pilar Marinas]
* Purge varnish [Pilar Marinas]
* Purge varnish controlpanel header [Pilar Marinas]

1.17 (2023-11-24)
-----------------

* [FIX] Mover bloque de analitycs en el head, plone lo tiene abajo dentro del body [Iago López]

1.16 (2023-11-23)
-----------------

* [ADD] Helper setup_defaultpage_aggregator [Iago López]
* [FIX] setup-view eliminacion carpeta recursos de plone [Iago López]
* [FIX] setup robots.txt [Iago López]
* [DEL] commit eee7924 [Iago López]
* [FIX] Permission controlpanel resources a webmaster [Iago López]

1.15 (2023-11-23)
-----------------

* [ADD] setup robots.txt [Iago López]
* [DEL] commit eee7924 [Iago López]

1.14 (2023-11-23)
-----------------

* [UPD] Traduccion event_listing [Iago López]
* [FIX] Template event_listing [Iago López]
* [UPD] Condición news_events_listing [Iago López]
* [UPD] Cambiar template event_listing [Iago López]
* [UPD] Revisión de las cache [Iago López]
* [FIX] Viewlet important - Los mensajes se mostraban con la condición al reves [Iago López]
* [FIX] Portlets fullnews cambiar orden [Iago López]
* Posición viewlet genweb.important [Iago López]

1.13 (2023-11-20)
-----------------

* Parches para solucionar problemas de formularios antiguos sin algun dato [Pilar Marinas]

1.12 (2023-11-13)
-----------------

* [ADD] Hide creators field in /++api++/ [Alberto Durán]
* Viewlet important [Iago López]

1.11 (2023-10-30)
-----------------

* RSS visible [Pilar Marinas]

1.10 (2023-10-27)
-----------------

* Activar viewlet plone.analytics [Pilar Marinas]

1.9 (2023-10-26)
----------------

* Añadir traducciones estándar [Ruben Padilla Mateu]
* Permiso webmaster [Iago López]
* [UPD] Quitar <p> sobrante en los contenidos de ejemplo del setup-view [Iago López]

1.8 (2023-10-19)
----------------

* [FIX] subhome [Iago López]

1.7 (2023-10-19)
----------------

* [FIX] Ver descripcion portlets fullnews y multiviewcollection [Iago López]
* Quitar imagenes por defecto [Iago López]

1.6 (2023-10-19)
----------------

* Desactivar menu del footer por defecto [Iago López]
* Remove old imports from gw4 and become fix_record helper view more userfriendly [Alberto Durán]
* [FIX] Que no pete si no se informa bien un enlace del pie [Iago López]
* Fix homepage [Iago López]
* Traducción [Iago López]

1.5 (2023-10-10)
----------------

* Permisos webmaster portlets [Iago López]
* Fix multiviewcollection [Iago López]
* Permisos workflows Webmaster [Iago López]
* Permisos Webmaster [Iago López]
* Modificar enlace setup [Iago López]
* En movil siempre se ve el menú de enlaces [Iago López]
* Fix traducción [Iago López]
* No mostrar link login por defecto [Iago López]
* Enable sitemap.xml.gz [Iago López]

1.4 (2023-09-21)
----------------

* setuphandlers [Iago López]
* Tile 4 destacats esdeveniments [Iago López]

1.3 (2023-09-20)
----------------

* [UPD] setuphandlers [Iago López]
* Dar soporte scss en los estilos personalizados [Iago López]

1.2 (2023-09-14)
----------------

* Añadir full como tamaño de imagen [Iago López]

1.1 (2023-09-14)
----------------

* Twitter X [Iago López]
* Si tenemos una url con resolveuid la cambiamos por la url del objeto [Iago López]
* Cambiar logo twitter a X [Iago López]

1.0 (2023-09-07)
----------------

* Twitter X [Iago López]
* Si tenemos una url con resolveuid la cambiamos por la url del objeto [Iago López]
* Cambiar logo twitter a X [Iago López]

1.0 (2023-09-07)
----------------

- Initial release.
  [pilar.marinas@upcnet.es]
