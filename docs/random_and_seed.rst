.. _seeded_data:

.. _random-and-seed:

Random Numbers and Seeding
==========================

This section describes how to use the random number generator and how to seed it.

Random
------

Each :class:`~mimesis.providers.base.BaseProvider` instance has a
``random`` attribute that holds a :class:`~mimesis.random.Random` instance.
In a custom provider, use ``self.random`` so your methods respect the
provider's seed.

.. code-block:: python

    from mimesis import BaseProvider

    class MyProvider(BaseProvider):

        class Meta:
            name = 'my_provider'

        def my_method(self):
            return self.random.randint(0, 100)

    my_provider = MyProvider()
    my_provider.my_method()
    # Output: 42

See :ref:`providers` for more information about custom providers.


Seeding
-------

.. note::
    Some methods are nondeterministic and cannot be used with a seeded
    provider.

.. note::
    When you run tests with ``pytest-randomly``, Mimesis uses the global
    seed shown in the pytest output (``Using --randomly-seed=XXX``).

To generate reproducible data, pass a ``seed`` to the provider. The seed can
be an ``int``, ``str``, ``bytes``, or ``bytearray``.

.. code-block:: python

    from mimesis import Person, Locale

    person = Person(locale=Locale.TR, seed=0xFF)
    person.full_name()
    # Output: 'Giray Tekand'

When sampling with ``unique=True``, ``Choice`` keeps the first occurrence of
each value before drawing the sample. With the same input sequence and
provider seed, changing ``PYTHONHASHSEED`` does not affect the result.


Reseeding
---------

Call :meth:`~mimesis.providers.BaseProvider.reseed` with the original seed
to repeat the sequence of values.

.. code-block:: python

    from mimesis import Person, Locale

    person = Person(Locale.EN, seed='Wow.')

    person.name()
    # Output: 'Fausto'

    person.reseed('Wow.')

    person.name()
    # Output: 'Fausto'


Pass a seed to :class:`~mimesis.Generic` to use it across all its providers.

.. code-block:: python

    from mimesis import Generic, Locale

    generic = Generic(Locale.EN, seed='Wow. Much seed. Much random.')

    generic.person.name()
    # Output: 'Donn'
    generic.datetime.date()
    # Output: datetime.date(2021, 9, 4)
    generic.text.word()
    # Output: 'platform'


Global Seed
-----------

Set ``random.global_seed`` before creating your providers.

.. code-block:: python

    from mimesis import random

    random.global_seed = 0xFF


New providers use the global seed unless you pass a seed explicitly.

.. code-block:: python

    from mimesis import Person, Locale

    person = Person(Locale.EN)
    person.full_name()
    # Output: 'Karl Munoz'


Weighted Choice
---------------

Use ``weighted_choice()`` to make some values more likely than others.
In this example, each call has an 80% chance of selecting ``Gender.FEMALE``
and a 20% chance of selecting ``Gender.MALE``.

.. code-block:: python

    from mimesis import Person, Locale, Gender

    person = Person(Locale.EN)

    for _ in range(10):
        full_name = person.full_name(
            gender=person.random.weighted_choice(
                choices={
                    Gender.MALE: 0.2,
                    Gender.FEMALE: 0.8,
                }
            ),
        )
        print(full_name)


Output:

.. code-block:: text

    Chieko Flynn
    Jannet William
    Rozella Church
    Dorotha Flowers
    Annis Garcia
    Trudie Mcclure
    Alfonzo Cox
    Elsy Bridges
    Darby Bates
    Serita Cleveland


.. note::

    Using ``person.random`` ensures that the weighted choice and name generation
    use the same random number generator.


