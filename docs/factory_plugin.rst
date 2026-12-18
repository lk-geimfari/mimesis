.. _factory_plugin:

Integration with factory_boy
============================

.. versionadded:: 15.0.0

Mimesis includes an optional ``factory_boy`` plugin. If you already have
Mimesis, install ``factory_boy`` to use the plugin.

.. code-block:: bash

    poetry add --group dev factory_boy

You can also install both packages together using the ``factory`` extra.

.. code-block:: bash

    poetry add --group dev 'mimesis[factory]'


Usage
-----

First, define an ``Account`` class in ``account.py``.

.. code-block:: python

    class Account:
        def __init__(self, username, email, name, surname, age):
            self.username = username
            self.email = email
            self.name = name
            self.surname = surname
            self.age = age


Use ``FactoryField`` to generate values for the attributes of each account.

.. code-block:: python

    import factory
    from mimesis.enums import Gender
    from mimesis.plugins.factory import FactoryField

    from account import Account

    class AccountFactory(factory.Factory):
        class Meta(object):
            model = Account

        username = FactoryField('username', mask='l_d')
        name = FactoryField('name', gender=Gender.FEMALE)
        surname = FactoryField('surname', gender=Gender.FEMALE)
        age = FactoryField('integer_number', start=18, end=90)
        email = factory.LazyAttribute(
            lambda instance: '{0}@example.org'.format(instance.username)
        )

    account = AccountFactory()


See the `factory_boy documentation <https://factoryboy.readthedocs.io/>`_
for more on defining and using factories.

Configuration
-------------

To register custom field handlers, set ``field_handlers`` in the factory's
``Params`` class. Each pair maps a field name to a callable.

.. code-block:: python

    import factory
    from mimesis.plugins.factory import FactoryField

    class FactoryWithCustomFieldHandlers(factory.Factory):
        class Meta(object):
            model = dict

        class Params(object):
            field_handlers = [
                ("num", lambda rand, **kwargs: rand.randint(1, 99)),
                ("nick", lambda rand, **kwargs: rand.choice(["john", "alice"])),
            ]

        age = FactoryField("num")
        nickname = FactoryField("nick")


See :ref:`custom_field_handlers` for details.

Factories and pytest
--------------------

Use `pytest-factoryboy <https://github.com/pytest-dev/pytest-factoryboy>`_
to register your factories as pytest fixtures.
