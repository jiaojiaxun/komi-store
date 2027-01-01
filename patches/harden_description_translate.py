#!/usr/bin/env python3
"""Hardening pass for the description auto-translate feature, driven by the adversarial check.

Two defects were found by chk001/mut001 on the first build:

1. A target language equal to the description's own language comes back as an echo of the source.
   The header then offered a toggle that flipped between two identical strings and paid for a
   request that changed nothing.
2. Picking a language for the README left the description in the previous language, so one page
   showed two languages without saying why.

Applied after apply_description_translate.py on a clean tree. Fails loudly when an anchor moved.
"""

import pathlib
import sys

BASE = pathlib.Path("feature/details/presentation/src/commonMain/kotlin/zed/rainxch/details/presentation")


def patch(name, pairs):
    path = BASE / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            sys.exit("anchor not found in %s: %r" % (name, old.strip().splitlines()[0][:70]))
        text = text.replace(old, new, 1)
    path.write_text(text, encoding="utf-8")
    print("hardened", name)


patch("DetailsViewModel.kt", [
    (
        "                updateState = { ts -> _state.update { it.copy(descriptionTranslation = ts) } },",
        "                updateState = { ts -> applyDescriptionTranslation(ts) },",
    ),
    (
        "    private fun translateContent(",
        "    // An echo of the source is not a translation: storing it would offer a toggle between two\n"
        "    // identical texts, so it is dropped instead.\n"
        "    private fun applyDescriptionTranslation(state: TranslationState) {\n"
        "        _state.update { current ->\n"
        "            val source = current.repository?.description?.trim().orEmpty()\n"
        "            val unchanged = state.translatedText?.trim().equals(source, ignoreCase = true) == true\n"
        "            current.copy(descriptionTranslation = if (unchanged) TranslationState() else state)\n"
        "        }\n"
        "    }\n"
        "\n"
        "    private fun translateContent(",
    ),
    (
        "            is DetailsAction.TranslateAbout -> {\n"
        "                translateAbout(action.targetLanguageCode)\n"
        "            }",
        "            is DetailsAction.TranslateAbout -> {\n"
        "                translateAbout(action.targetLanguageCode)\n"
        "                // The header follows the language the page was just switched to.\n"
        "                translateDescription(action.targetLanguageCode)\n"
        "            }",
    ),
])

print("description auto-translation hardened")
