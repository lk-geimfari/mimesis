:description: Install Mimesis for Python with pip or Poetry and configure optional dependencies.

============
Installation
============

Compatibility
-------------

Mimesis supports Python 3.10 and later, including PyPy 3.10.

For Python 3.8 or 3.9, install Mimesis 11.1.0, the last compatible release.

Dependencies
------------

Mimesis has no required dependencies. Some :class:`~mimesis.Datetime` methods
require ``pytz`` for time zone support.


Install Mimesis
---------------

.. note::

    Pin the version of Mimesis in your project to prevent unintended upgrades.

    The latest version of Mimesis is:

    .. image:: https://img.shields.io/pypi/v/mimesis?color=bright-green
         :target: https://pypi.org/project/mimesis/
         :alt: PyPI version

Activate your virtual environment, then install Mimesis with pip.

.. code-block:: sh

    (env) ➜ pip install mimesis

In a Jupyter notebook, run this command in a code cell.

.. code-block:: text

    %pip install mimesis

If you use Poetry, add Mimesis as a development dependency.

.. code-block:: sh

    (env) ➜ poetry add --group dev mimesis


To try unreleased changes, install Mimesis from the ``master`` branch.

.. code-block:: sh

    (env) ➜ git clone git@github.com:lk-geimfari/mimesis.git
    (env) ➜ cd mimesis/
    (env) ➜ pip install .


Optional Dependencies
---------------------

To use the ``factory_boy`` plugin, install Mimesis with the ``factory`` extra.

.. code-block:: sh

    (env) ➜ poetry add --group dev 'mimesis[factory]'

