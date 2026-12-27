# OoT Movement Guide

[**Read the movement guide**](https://snaildev99.github.io/oot/) · [Research notebook](research/) · [Backfill calculator](https://snaildev99.github.io/oot/backfill/)

An unofficial reference for Ocarina of Time (2026) by [Snail](https://github.com/snaildev99). Each guide gives the inputs, what to look for and the conditions under which the result was measured.

## Check a result

Run `python research/roll-hop/reproduce.py 27.80` with Python 3.9 or newer. The script scores 270 recorded schedules without the game. It should report zero frames saved at an unrestricted crossing and six at a grounded finish.

The [research index](research/) distinguishes measurements in the PC game, simulator sweeps, emulator replays and diagnostic interventions. No hardware verification is claimed. This repository contains independent notes, observations, controller inputs and analysis tools. It excludes game assets, saves and game code.

## Maintain the site

- Edit the short articles in [guides](guides/). The topic list in [build.py](build.py) defines each URL, summary and research link.
- Edit the backfill calculator in [chapter/index.qmd](chapter/index.qmd). The recorded data are bundled.
- Keep detailed methods, limitations and references in [research](research/) so citations work directly on GitHub.
- With Python 3.9+ and Quarto (tested with 1.11.9), run `python build.py` from the repository root. Run `python -m http.server 8000 --directory docs` for a local preview. Review and commit the source and rendered output together. GitHub Pages serves `main /docs` with no build service required.

## Corrections

[Open an issue](https://github.com/snaildev99/oot/issues) with a page link, game version, equipment, starting conditions, input timing and the observed result. Please share measurements rather than game files.
