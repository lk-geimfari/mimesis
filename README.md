<p align="center">
  <a href="https://github.com/lk-geimfari/mimesis">
    <img src="https://raw.githubusercontent.com/lk-geimfari/mimesis/master/.github/images/logo.png" width="260" alt="Mimesis">
  </a>
</p>

<p align="center">
    <em>Mimesis: Fake Data Generator</em>
</p>

<p align="center">
<a href="https://github.com/lk-geimfari/mimesis/actions/workflows/test.yml?query=branch%3Amaster" target="_blank">
    <img src="https://github.com/lk-geimfari/mimesis/actions/workflows/test.yml/badge.svg?branch=master" alt="Tests">
</a>
<a href="https://mimesis.name/" target="_blank">
    <img src="https://readthedocs.org/projects/mimesis/badge/?version=latest" alt="Documentation build">
</a>
<a href="https://pypi.org/project/mimesis/" target="_blank">
    <img src="https://img.shields.io/pypi/v/mimesis?color=bright-green" alt="Package version">
</a>
<a href="https://pypi.org/project/mimesis/" target="_blank">
    <img src="https://img.shields.io/pypi/dm/mimesis" alt="Monthly downloads">
</a>
<a href="https://pypi.org/project/mimesis/" target="_blank">
    <img src="https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14%20%7C%203.15%20%7C%20pypy-brightgreen" alt="Supported Python versions">
</a>
</p>

<p align="center">
  <a href="https://mimesis.name/">Documentation</a> ·
  <a href="https://mimesis.name/master/quickstart.html">Quickstart</a> ·
  <a href="https://mimesis.name/master/api.html">API Reference</a> ·
  <a href="https://mimesis.name/master/changelog.html">Changelog</a>
</p>

**Mimesis** ([/mɪˈmiːsɪs, maɪ-/](https://mimesis.name/master/about.html#what-does-the-name-mean))
is a Python library for generating realistic test data. Use it to populate
test databases, mock API responses, and create JSON or XML fixtures.

## Key features

- **Localization** — Generate data for [48 locales](https://mimesis.name/master/locales.html).
- **Data providers** — Generate names, addresses, dates, phone numbers, financial data, and more.
- **Ease of use** — Access multiple providers through a single [`Generic`](https://mimesis.name/master/providers.html#generic-provider) instance.
- **Reproducibility** — Set a [seed](https://mimesis.name/master/random_and_seed.html) to repeat a sequence of values.
- **Structured data** — Define records with [`Field`, `Fieldset`, and `Schema`](https://mimesis.name/master/schema.html).
- **Relational data** — Link records with foreign keys or nest documents using [`SchemaBuilder`](https://mimesis.name/master/relational.html).
- **Extensibility** — Add [custom providers](https://mimesis.name/master/providers.html#custom-providers) and [custom field handlers](https://mimesis.name/master/schema.html#custom-field-handlers).
- **Editor support** — Type annotations enable autocompletion and static type checking.
- **Performance** — Mimesis was about 24× faster than Faker overall in the [project benchmarks](https://mimesis.name/master/benchmarks.html).

## Installation

Mimesis supports Python 3.10 and later and has no required dependencies.

```sh
python -m pip install mimesis
```

## Usage

Choose a provider for the data you need. For example, `Person` generates
personal details. Here we use US English (`Locale.EN`) and a fixed seed
so you can reproduce the output.

```python
from mimesis import Locale, Person

person = Person(Locale.EN, seed=42)

print(person.full_name())                          # Anthony Reilly
print(person.email(domains=["example.com"]))       # holds1871@example.com
print(person.phone_number(mask="1-4##-8##-5##3"))  # 1-476-880-5403
```

## Documentation

Start with the [Quickstart](https://mimesis.name/master/quickstart.html) or
browse the [API Reference](https://mimesis.name/master/api.html) for the full
list of providers and methods.

- [Installation](https://mimesis.name/master/installation.html)
- [Data Providers](https://mimesis.name/master/providers.html)
- [Structured Data Generation](https://mimesis.name/master/schema.html)
- [Relational Data Generation](https://mimesis.name/master/relational.html)
- [DataFrame Integration](https://mimesis.name/master/schema.html#dataframe-integration)
- [Random Numbers and Seeding](https://mimesis.name/master/random_and_seed.html)
- [Glossary](https://mimesis.name/master/glossary.html)

## License

Mimesis is released under the [MIT License](https://github.com/lk-geimfari/mimesis/blob/master/LICENSE).
