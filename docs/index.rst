:hide-toc:
:description: Generate realistic test data in Python for 48 locales. Get started with providers, schemas, and relational data.

Mimesis: Fake Data Generator
============================

Generate realistic test data in Python for :doc:`48 locales <locales>`.
Use Mimesis to populate test databases, mock API responses, and build fixtures.

.. container:: start-links

   :doc:`Quickstart <quickstart>`  :doc:`API Reference <api>`  `GitHub <https://github.com/lk-geimfari/mimesis>`_

Install with pip
----------------

.. code-block:: sh

   python -m pip install mimesis

Quick example
-------------

Generate a name and an email address. Set a seed to reproduce the results.

.. doctest::

   >>> from mimesis import Locale, Person
   >>> person = Person(Locale.EN, seed=42)
   >>> person.full_name()
   'Anthony Reilly'
   >>> person.email(domains=["example.com"])
   'holds1871@example.com'

.. include:: contents.rst.inc
