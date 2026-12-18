:description: Browse supported locales and learn how to switch languages and regions.

.. _locale:

Locales
=======

Use a locale to generate data for a particular language or region.
Locale-dependent providers default to US English (``Locale.EN``).

First, import :class:`~mimesis.enums.Locale`.

.. code-block:: python

    from mimesis.locales import Locale

Pass the locale to the provider when you create it. For example, you can
generate addresses in Germany and Russia with the same provider class.

.. code-block:: python

    from mimesis import Address
    from mimesis.locales import Locale

    de = Address(locale=Locale.DE)
    ru = Address(locale=Locale.RU)

    de.region()
    # Output: 'Brandenburg'

    ru.federal_subject()
    # Output: 'Алтайский край'

    de.address()
    # Output: 'Mainzer Landstraße 912'

    ru.address()
    # Output: 'ул. Пехотная 125'

.. _overriding-locale:

Overriding the locale
---------------------

Use ``override_locale()`` to switch locales temporarily. When you exit
the ``with`` block, the provider restores its original locale.

.. code-block:: python

    from mimesis import Person
    from mimesis.locales import Locale

    person = Person(locale=Locale.EN)
    person.full_name()
    # Output: 'Ozie Melton'

    with person.override_locale(Locale.RU):
        person.full_name()

    # Output: 'Симона Богданова'

    person.full_name()
    # Output: 'Waldo Foster'

You can also call ``override_locale()`` on a provider accessed through :class:`~mimesis.Generic`.

.. code-block:: python

    from mimesis import Generic
    from mimesis.locales import Locale

    generic = Generic(locale=Locale.EN)
    generic.text.word()
    # Output: 'anyone'

    with generic.text.override_locale(Locale.FR):
        generic.text.word()

    # Output: 'mieux'

    generic.text.word()
    # Output: 'responsibilities'

Supported locales
-----------------

Mimesis supports 48 locales. The table lists each locale's code and
the corresponding :class:`~mimesis.enums.Locale` attribute.

======== =======  ====================  ===================== ====================
Country   Code    Locale attribute      Name                  Native name
======== =======  ====================  ===================== ====================
   🇦🇪    `ar-ae`  **Locale.AR_AE**      Arabic (UAE)          العربية
   🇩🇿    `ar-dz`  **Locale.AR_DZ**      Arabic (Algeria)      العربية
   🇪🇬    `ar-eg`  **Locale.AR_EG**      Arabic (Egypt)        العربية
   🇯🇴    `ar-jo`  **Locale.AR_JO**      Arabic (Jordan)       العربية
   🇰🇼    `ar-kw`  **Locale.AR_KW**      Arabic (Kuwait)       العربية
   🇲🇦    `ar-ma`  **Locale.AR_MA**      Arabic (Morocco)      العربية
   🇴🇲    `ar-om`  **Locale.AR_OM**      Arabic (Oman)         العربية
   🇶🇦    `ar-qa`  **Locale.AR_QA**      Arabic (Qatar)        العربية
   🇸🇦    `ar-sa`  **Locale.AR_SA**      Arabic (Saudi Arabia) العربية
   🇸🇾    `ar-sy`  **Locale.AR_SY**      Arabic (Syria)        العربية
   🇹🇳    `ar-tn`  **Locale.AR_TN**      Arabic (Tunisia)      العربية
   🇾🇪    `ar-ye`  **Locale.AR_YE**      Arabic (Yemen)        العربية
   🇦🇿    `az`     **Locale.AZ**         Azerbaijani           Azərbaycanca
   🇨🇿    `cs`     **Locale.CS**         Czech                 Čeština
   🇩🇰    `da`     **Locale.DA**         Danish                Dansk
   🇩🇪    `de`     **Locale.DE**         German                Deutsch
   🇦🇹    `de-at`  **Locale.DE_AT**      Austrian German       Deutsch
   🇨🇭    `de-ch`  **Locale.DE_CH**      Swiss German          Deutsch
   🇬🇷    `el`     **Locale.EL**         Greek                 Ελληνικά
   🇺🇸    `en`     **Locale.EN**         English               English
   🇦🇺    `en-au`  **Locale.EN_AU**      Australian English    English
   🇨🇦    `en-ca`  **Locale.EN_CA**      Canadian English      English
   🇬🇧    `en-gb`  **Locale.EN_GB**      British English       English
   🇪🇸    `es`     **Locale.ES**         Spanish               Español
   🇲🇽    `es-mx`  **Locale.ES_MX**      Mexican Spanish       Español
   🇪🇪    `et`     **Locale.ET**         Estonian              Eesti
   🇮🇷    `fa`     **Locale.FA**         Farsi                 فارسی
   🇫🇮    `fi`     **Locale.FI**         Finnish               Suomi
   🇫🇷    `fr`     **Locale.FR**         French                Français
   🇭🇷    `hr`     **Locale.HR**         Croatian              Hrvatski
   🇭🇺    `hu`     **Locale.HU**         Hungarian             Magyar
   🇮🇸    `is`     **Locale.IS**         Icelandic             Íslenska
   🇮🇹    `it`     **Locale.IT**         Italian               Italiano
   🇯🇵    `ja`     **Locale.JA**         Japanese              日本語
   🇰🇿    `kk`     **Locale.KK**         Kazakh                Қазақша
   🇰🇷    `ko`     **Locale.KO**         Korean                한국어
   🇳🇱    `nl`     **Locale.NL**         Dutch                 Nederlands
   🇧🇪    `nl-be`  **Locale.NL_BE**      Belgian Dutch         Nederlands
   🇳🇴    `no`     **Locale.NO**         Norwegian             Norsk
   🇵🇱    `pl`     **Locale.PL**         Polish                Polski
   🇵🇹    `pt`     **Locale.PT**         Portuguese            Português
   🇧🇷    `pt-br`  **Locale.PT_BR**      Brazilian Portuguese  Português Brasileiro
   🇷🇺    `ru`     **Locale.RU**         Russian               Русский
   🇸🇰    `sk`     **Locale.SK**         Slovak                Slovenčina
   🇸🇪    `sv`     **Locale.SV**         Swedish               Svenska
   🇹🇷    `tr`     **Locale.TR**         Turkish               Türkçe
   🇺🇦    `uk`     **Locale.UK**         Ukrainian             Українська
   🇨🇳    `zh`     **Locale.ZH**         Chinese               汉语
======== =======  ====================  ===================== ====================
