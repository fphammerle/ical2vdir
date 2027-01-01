# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [3.0.0] - 2027-01-01
### Added
- declare compatibility with `python3.14` & `python3.15`
- support for [icalendar](https://pypi.org/project/icalendar/) library v7

### Changed
- abort on invalid `RECURRENCE-ID` (previously ignored with `icalendar>=5.0.2`)

### Removed
- compatibility with `python3.10`
- compatibility with [icalendar](https://pypi.org/project/icalendar/) v4.0.0, v4.0.1 & v4.0.2
  (support was limited to creating items; updating existing items failed, see "Fixed")

### Fixed
- update existing events and tasks when a property such as `LOCATION` is removed
  ([@ma3203947426](https://github.com/ma3203947426),
  https://github.com/fphammerle/ical2vdir/issues/304)
- update existing events and tasks when an alarm (`VALARM`) is added, removed or changed
- require `icalendar>=4.0.3` to fix `AttributeError: module 'icalendar.prop' has no attribute
  'vCategory'` (when updating existing items)

## [2.1.0] - 2026-02-08
### Added
- support for tasks (`VTODO`)
- support for [icalendar](https://github.com/collective/icalendar/blob/main/CHANGES.rst)
  library v5 & v6

### Fixed
- `_event_prop_equal`: fix "TypeError: object of type 'vDDDLists' has no len()"

## [2.0.0] - 2026-01-14
### Added
- declare compatibility with `python3.11`, `python3.12` & `python3.13`

### Removed
- compatibility with `python3.7`, `python3.8` & `python3.9`

### Fixed
- assertion error on "RECURRENCE-ID;VALUE=DATE:…"

## [1.0.0] - 2022-08-01
### Added
- `pyproject.toml` to specify build dependencies & build backend

### Removed
- compatibility with `python3.5` & `python3.6`

### Fixed
- fix export when output and temporary directory are on different filesystems
  (https://github.com/fphammerle/ical2vdir/pull/85)

## [0.1.2] - 2020-06-18
### Fixed
- python3.5:
  - `TypeError` in `_write_event` when renaming temporary file
  - `TypeError` in `_sync_event` when reading file
  - tests: `TypeError` when converting to `pathlib.Path`
  - tests: `AttributeError` due to unavailable `MagicMock.assert_called_once`

## [0.1.1] - 2020-02-06
### Fixed
- only write to disk when creating or updating item
- cleanup temporary files

## [0.1.0] - 2020-02-06

[Unreleased]: https://github.com/fphammerle/ical2vdir/compare/v3.0.0...HEAD
[3.0.0]: https://github.com/fphammerle/ical2vdir/compare/v2.1.0...v3.0.0
[2.1.0]: https://github.com/fphammerle/ical2vdir/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/fphammerle/ical2vdir/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/fphammerle/ical2vdir/compare/v0.1.2...v1.0.0
[0.1.2]: https://github.com/fphammerle/ical2vdir/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/fphammerle/ical2vdir/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/fphammerle/ical2vdir/releases/tag/v0.1.0
