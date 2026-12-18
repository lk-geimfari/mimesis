:description: Learn how to generate names, email addresses, and dates with Mimesis providers.

==========
Quickstart
==========

Basic Usage
-----------

Import the provider, locale, and any enums you need. Then create a provider
instance and call a method to generate data.

.. code-block:: python

    from mimesis import Person
    from mimesis.locales import Locale
    from mimesis.enums import Gender

    person = Person(Locale.EN)

    person.full_name(gender=Gender.FEMALE)
    # Output: 'Antonetta Garrison'

    person.full_name(gender=Gender.MALE)
    # Output: 'Jordon Hall'


In this example, we used :class:`~mimesis.enums.Locale` to select US English
and :class:`~mimesis.enums.Gender` to generate a female name and a male name
with :meth:`~mimesis.Person.full_name`. If you omit the locale,
:class:`~mimesis.Person` defaults to ``Locale.EN``.

.. _creating-objects:

Choosing a provider
-------------------

If you need just one provider, import it directly. For several providers
that share a locale, :class:`~mimesis.Generic` gives you access to all of
them through one object.

For example, you can create individual providers for US English.

.. code-block:: python

    from mimesis import Person, Datetime
    from mimesis.locales import Locale

    person = Person(Locale.EN)
    datetime = Datetime(Locale.EN)

Or use a single ``Generic`` instance for both providers.

.. code-block:: python

    from mimesis import Generic
    from mimesis.locales import Locale

    generic = Generic(locale=Locale.EN)

    generic.person.username()
    # Output: 'sherley3354'

    generic.datetime.date()
    # Output: datetime.date(2007, 5, 14)

If you need the same provider for two locales, create an instance for each locale.

.. code-block:: python

    from mimesis import Person
    from mimesis.locales import Locale

    p_en = Person(Locale.EN)
    p_sv = Person(Locale.SV)


For a temporary change, use ``override_locale()``.

.. code-block:: python

    from mimesis import Person
    from mimesis.locales import Locale

    person = Person(Locale.EN)
    with person.override_locale(Locale.SV):
        person.full_name()


What's next?
------------

- See :ref:`providers` to learn how to use and extend providers.
- See :ref:`structured_data_generation` to learn how to generate structured data.
- See :ref:`locale` for a list of all available locales.
- See :ref:`api-reference` for a list of all available methods, providers, and enums.
