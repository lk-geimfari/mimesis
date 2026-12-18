=============
About Mimesis
=============

What is Mimesis?
----------------

Use **Mimesis** to populate test databases, create JSON or XML files,
replace production data with synthetic values, and build pandas DataFrames.

Mimesis works independently of any database or ORM. To create model instances
with ``factory_boy``, see :doc:`factory_plugin`.

Features
--------

The key features are:

- **Localization**: Generate data for 48 locales.
- **Extensibility**: Define custom data providers and field handlers.
- **Ease of use**: Access multiple providers through a single :class:`~mimesis.Generic` instance.
- **Performance**: See :doc:`benchmarks` for a comparison with Faker.
- **Data variety**: Generate names, addresses, financial data, and more.
- **Schema-based generators**: Define the structure of the records you want to generate.
- **Relational data**: Generate related datasets with foreign keys and
  nested schemas via :class:`~mimesis.builder.SchemaBuilder`
  (see :doc:`relational`).
- **Editor support**: Type annotations enable autocompletion in your editor.

What is fake data?
------------------

Fake data is synthetic data that resembles real data. For example, you can
test a signup form with generated names and email addresses without using
actual customer records.

What does the name mean?
------------------------

Mimesis (`/mɪˈmiːsɪs, maɪ-/ <https://en.wikipedia.org/wiki/Help:IPA/English>`_)
comes from the Ancient Greek μίμησις (*mīmēsis*), meaning “imitation” or
“representation.” The word derives from μιμεῖσθαι (*mīmeisthai*),
“to imitate.”

.. _why-octopus:

Why an octopus?
---------------

The mimic octopus, `Thaumoctopus mimicus <https://en.wikipedia.org/wiki/Mimic_octopus>`_,
can imitate the appearance and movements of other marine animals. That makes it
a fitting mascot for a library named after imitation.

.. image:: _static/thaumoctopus_mimicus.jpg
   :width: 700
   :target: https://mimesis.name/
