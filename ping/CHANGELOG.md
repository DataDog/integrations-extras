# CHANGELOG - Ping

## 1.1.0 / 2026-12-15

***Added***:

* Add support for setting ``timeout``, ``collect_response_time`` and ``tags`` in ``init_config`` as defaults for every instance. An instance's own ``timeout`` and ``collect_response_time`` override these defaults, and its ``tags`` are combined with the ``init_config`` tags. This makes it easier to configure many hosts with the same options ([#3319](https://github.com/DataDog/integrations-extras/pull/3319)).

## 1.0.5 / 2026-11-26

***Fixed***:

* Fix the ping check reporting reachable hosts as down on Linux and macOS when the Agent runs with a non-English locale (for example, ``LANG=ja_JP.UTF-8``). ping translated its output, including the ``ms`` unit, so the check couldn't find a response time. The check now runs ping with ``LC_ALL=C`` ([#3306](https://github.com/DataDog/integrations-extras/pull/3306)).

## 1.0.4 / 2026-08-04

***Fixed***:

* Fix the Ping check still crashing on non-English Windows. The ``chcp 65001`` approach in 1.0.3 did not change the encoding of ping's output, so localized output still failed with ``'utf-8' codec can't decode byte 0x81``. On Windows the check now decodes ping's output using the OEM code page instead of UTF-8 ([#3092](https://github.com/DataDog/integrations-extras/pull/3092)).

## 1.0.3 / 2026-07-23

***Fixed***:

* Fix the Ping check on non-English Windows. It no longer crashes on localized output (``'utf-8' codec can't decode byte 0x81``) and no longer reports reachable hosts as down. The check now uses the UTF-8 code page and, when the localized "time" label isn't found, falls back to matching ping's untranslated ``ms`` unit ([#3075](https://github.com/DataDog/integrations-extras/pull/3075)).

## 1.0.2 / 2021-09-30

***Fixed***:

* Fix compatibility with non-US Windows ([#992](https://github.com/DataDog/integrations-extras/pull/992))

## 1.0.1 / 2021-03-04

***Fixed***:

* Fix ping check with bad float conversion ([#818](https://github.com/DataDog/integrations-extras/pull/818))
