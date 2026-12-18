:description: Generate related records with foreign keys and nested documents using SchemaBuilder.

.. _relational_data_generation:

==========================
Relational Data Generation
==========================

.. versionadded:: 20.0.0

Use :class:`~mimesis.schema.Schema` for independent documents (see
:doc:`schema`). For related collections, such as users and posts or
orders and line items, use :class:`~mimesis.builder.SchemaBuilder`.

:class:`~mimesis.builder.SchemaBuilder` lets you:

- Define multiple named schemas that share one locale and seed
- Link records with **foreign keys** (``sb.ref(users).id``)
- Embed a **whole related record** (``sb.ref(users)``)
- **Nest** child documents inline (``addresses(count=2)``)
- Generate everything in one ``create()`` call with **automatic dependency
  resolution**, regardless of the order of the keyword arguments

Quick Start
-----------

Create five users and twenty posts. Each post references one of the users.

.. code-block:: python

    from mimesis import SchemaBuilder
    from mimesis.locales import Locale

    sb = SchemaBuilder(Locale.EN, seed=0xFF)

    users = sb.schema("users", {
        "id": sb.f("increment", accumulator="user"),
        "username": sb.f("username"),
        "email": sb.f("email"),
    })

    posts = sb.schema("posts", {
        "id": sb.f("increment", accumulator="post"),
        "title": sb.f("sentence"),
        "user_id": sb.ref(users).id,  # Foreign key to users
    })

    # Order of kwargs does not matter — dependencies are resolved automatically
    data = sb.create(posts=20, users=5)

    print(len(data["users"]))  # 5
    print(len(data["posts"]))  # 20
    print(data["posts"][0]["user_id"] in {u["id"] for u in data["users"]})
    # True

Defining Fields with ``f()``
-----------------------------

:meth:`~mimesis.builder.SchemaBuilder.f` creates a lazy field that is evaluated
when data is generated. Pass a provider method name as the first argument,
just as you would with :class:`~mimesis.schema.Field`. The builder forwards
additional keyword arguments to that method.

.. code-block:: python

    from mimesis.enums import TimestampFormat

    sb.f("username")
    sb.f("email", domains=["example.com"])
    sb.f("increment", accumulator="user")
    sb.f("timestamp", fmt=TimestampFormat.POSIX)

You can also pick from fixed or weighted lists without a provider method:

.. code-block:: python

    sb.choice(["active", "archived", "draft"])
    sb.weighted_choice(["common", "rare"], [0.9, 0.1])

If any option references another schema, include that schema in ``create()``.
The builder resolves dependencies across all options before making a choice.

Key Functions with ``f()``
~~~~~~~~~~~~~~~~~~~~~~~~~~~

The optional ``key`` parameter accepts the same callables as
:class:`~mimesis.schema.Field`, including everything in :mod:`mimesis.keys`
(see :ref:`key_functions`):

.. code-block:: python

    from mimesis import SchemaBuilder
    from mimesis.keys import maybe, pipe, slugify, prefix
    from mimesis.locales import Locale

    sb = SchemaBuilder(Locale.EN, seed=0xFF)

    users = sb.schema("users", {
        "id": sb.f("increment", accumulator="user"),
        "username": sb.f(
            "username",
            key=pipe(slugify, prefix("user-")),
        ),
        "email": sb.f("email", key=maybe(None, probability=0.2)),
        "display_name": sb.f("full_name", key=str.upper),
    })

Foreign Keys and Whole Records
------------------------------

``sb.schema()`` returns a :class:`~mimesis.builder.SchemaRef`. Pass that
reference to :meth:`~mimesis.builder.SchemaBuilder.ref` to link schemas:

- **Foreign key** — ``sb.ref(users).id`` selects the ``id`` of a random user
  from the generated records
- **Whole record** — ``sb.ref(users)`` embeds the complete record of a randomly selected user

.. code-block:: python

    sb = SchemaBuilder(Locale.EN, seed=0xFF)

    users = sb.schema("users", {
        "id": sb.f("increment", accumulator="user"),
        "username": sb.f("username"),
    })

    posts = sb.schema("posts", {
        "id": sb.f("increment", accumulator="post"),
        "user_id": sb.ref(users).id,   # scalar FK
        "author": sb.ref(users),       # embedded user document
        "title": sb.f("sentence"),
    })

    data = sb.create(users=3, posts=10)

.. note::
   Each call to ``sb.ref(users)`` selects a user independently, so the
   embedded author's ID can differ from ``user_id``.

   Every schema referenced with ``sb.ref()`` must be included in the same
   ``create()`` call (for example, ``users=3``), so parent rows exist before
   foreign keys are resolved.

Nested Documents
----------------

Call a :class:`~mimesis.builder.SchemaRef` with ``count=N`` to embed ``N``
generated child documents inside a parent field. Nested schemas used **only**
this way do not need to be passed to ``create()``:

.. code-block:: python

    addresses = sb.schema("addresses", {
        "city": sb.f("city"),
        "street": sb.f("street_name"),
        "zip_code": sb.f("zip_code"),
    })

    customers = sb.schema("customers", {
        "id": sb.f("increment", accumulator="customer"),
        "name": sb.f("full_name"),
        "addresses": addresses(count=2),
    })

    data = sb.create(customers=10)

Dependency Resolution
---------------------

:meth:`~mimesis.builder.SchemaBuilder.create` uses foreign keys to determine
which schemas to generate first. In the example above, posts reference
users, so the builder generates users first even if you list posts first.

.. code-block:: python

    data = sb.create(posts=10, users=3)

When several schemas can be generated first, the builder visits them in
declaration order. This keeps seeded data reproducible across processes and
keyword argument orders. Seeded results can differ from older versions that
visited dependencies in an unspecified order.

Lifecycle Helpers
-----------------

:class:`~mimesis.builder.SchemaBuilder` provides helpers for controlling state
between runs:

- :meth:`~mimesis.builder.SchemaBuilder.reseed` — change the random seed
- :meth:`~mimesis.builder.SchemaBuilder.clear` — drop generated data, keep
  schema definitions
- :meth:`~mimesis.builder.SchemaBuilder.reset` — clear schemas and generated
  data

.. code-block:: python

    data_a = sb.create(users=5)
    sb.clear()
    data_b = sb.create(users=5)  # same schemas, fresh data

    sb.reseed(0xAB)
    data_c = sb.create(users=5)

    sb.reset()  # definitions are gone; call sb.schema() again

Multi-level Example
-------------------

A small graph with users, projects, and API keys:

.. code-block:: python

    from mimesis import SchemaBuilder
    from mimesis.enums import TimestampFormat
    from mimesis.locales import Locale

    sb = SchemaBuilder(Locale.EN, seed=0xFF)

    users = sb.schema("users", {
        "id": sb.f("increment", accumulator="user"),
        "username": sb.f("username"),
        "email": sb.f("email"),
        "created_at": sb.f("timestamp", fmt=TimestampFormat.POSIX),
    })

    projects = sb.schema("projects", {
        "id": sb.f("increment", accumulator="project"),
        "name": sb.f("word"),
        "version": sb.f("version"),
        "owner_id": sb.ref(users).id,
        "status": sb.choice(["active", "archived", "draft"]),
    })

    api_keys = sb.schema("api_keys", {
        "id": sb.f("uuid"),
        "key": sb.f("token_hex"),
        "project_id": sb.ref(projects).id,
        "created_at": sb.f("timestamp", fmt=TimestampFormat.POSIX),
    })

    data = sb.create(
        api_keys=10,
        projects=5,
        users=3,
    )

This generates:

- 3 users
- 5 projects (each with a valid ``owner_id`` referencing a user)
- 10 API keys (each with a valid ``project_id`` referencing a project)

See the :class:`~mimesis.builder.SchemaBuilder` API reference for details.
