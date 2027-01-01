#!/usr/bin/env python3
"""Wires the details page's one-line repository description into the existing translation pipeline."""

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
    print("patched", name)


patch("DetailsAction.kt", [(
    "    data object ToggleWhatsNewTranslation : DetailsAction\n",
    "    data object ToggleWhatsNewTranslation : DetailsAction\n"
    "\n"
    "    data class TranslateDescription(\n"
    "        val targetLanguageCode: String,\n"
    "    ) : DetailsAction\n"
    "\n"
    "    data object ToggleDescriptionTranslation : DetailsAction\n",
)])

for name in ("RawDetailsState.kt", "DetailsState.kt"):
    patch(name, [(
        "    val whatsNewTranslation: TranslationState = TranslationState(),\n",
        "    val whatsNewTranslation: TranslationState = TranslationState(),\n"
        "    val descriptionTranslation: TranslationState = TranslationState(),\n",
    )])

patch("RawDetailsStateMapper.kt", [
    (
        "    val displayedWhatsNew =",
        "    val shownDescription = descriptionTranslation.visibleTranslation()\n"
        "    val displayedWhatsNew =",
    ),
    (
        "        repository = repository,\n",
        "        repository =\n"
        "            repository?.let { repo ->\n"
        "                shownDescription?.let { repo.copy(description = it) } ?: repo\n"
        "            },\n",
    ),
    (
        "        whatsNewTranslation = whatsNewTranslation,\n",
        "        whatsNewTranslation = whatsNewTranslation,\n"
        "        descriptionTranslation = descriptionTranslation,\n",
    ),
])

patch("DetailsViewModel.kt", [
    (
        "    private var whatsNewTranslationJob: Job? = null\n",
        "    private var whatsNewTranslationJob: Job? = null\n"
        "    private var descriptionTranslationJob: Job? = null\n",
    ),
    (
        "                .collect { enabled ->\n"
        "                    aboutTranslationJob?.cancel()\n"
        "                    whatsNewTranslationJob?.cancel()",
        "                .collect { enabled ->\n"
        "                    aboutTranslationJob?.cancel()\n"
        "                    whatsNewTranslationJob?.cancel()\n"
        "                    descriptionTranslationJob?.cancel()",
    ),
    (
        "                                aboutTranslation = TranslationState(),\n"
        "                                whatsNewTranslation = TranslationState(),",
        "                                aboutTranslation = TranslationState(),\n"
        "                                whatsNewTranslation = TranslationState(),\n"
        "                                descriptionTranslation = TranslationState(),",
    ),
    (
        "        if (readmeBody.isNullOrBlank() && releaseDescription.isNullOrBlank()) return",
        "        val repoDescription = _state.value.repository?.description\n"
        "        if (readmeBody.isNullOrBlank() && releaseDescription.isNullOrBlank() && "
        "repoDescription.isNullOrBlank()) return",
    ),
    (
        "                if (releaseNotes != null) "
        "translateWhatsNew(deviceTranslationTarget(target), notifyFailure = false)",
        "                if (releaseNotes != null) "
        "translateWhatsNew(deviceTranslationTarget(target), notifyFailure = false)\n"
        "\n"
        "                // The header's one-line description reads as a sentence of the page, so it follows\n"
        "                // the same rule as the README and the release notes.\n"
        "                val description =\n"
        "                    repoDescription?.takeIf { text ->\n"
        "                        shouldAutoTranslate(\n"
        "                            text = text,\n"
        "                            targetLanguage = target,\n"
        "                            sourceLanguage = null,\n"
        "                            alreadyTranslated = "
        "_state.value.descriptionTranslation.translatedText != null,\n"
        "                        )\n"
        "                    }\n"
        "                if (description != null) "
        "translateDescription(deviceTranslationTarget(target), notifyFailure = false)",
    ),
    (
        "    private fun translateContent(",
        "    private fun translateDescription(\n"
        "        targetLanguageCode: String,\n"
        "        notifyFailure: Boolean = true,\n"
        "    ) {\n"
        "        // The raw state keeps the repository's own description, so the header never translates\n"
        "        // its own output.\n"
        "        val description = _state.value.repository?.description?.takeIf { it.isNotBlank() } ?: return\n"
        "        descriptionTranslationJob?.cancel()\n"
        "        descriptionTranslationJob =\n"
        "            translateContent(\n"
        "                text = description,\n"
        "                targetLanguageCode = targetLanguageCode,\n"
        "                updateState = { ts -> _state.update { it.copy(descriptionTranslation = ts) } },\n"
        "                getCurrentState = { _state.value.descriptionTranslation },\n"
        "                notifyFailure = notifyFailure,\n"
        "            )\n"
        "    }\n"
        "\n"
        "    private fun translateContent(",
    ),
    (
        "            DetailsAction.ToggleWhatsNewTranslation -> {\n"
        "                _state.update {\n"
        "                    val current = it.whatsNewTranslation\n"
        "                    it.copy(whatsNewTranslation = "
        "current.copy(isShowingTranslation = !current.isShowingTranslation))\n"
        "                }\n"
        "            }",
        "            DetailsAction.ToggleWhatsNewTranslation -> {\n"
        "                _state.update {\n"
        "                    val current = it.whatsNewTranslation\n"
        "                    it.copy(whatsNewTranslation = "
        "current.copy(isShowingTranslation = !current.isShowingTranslation))\n"
        "                }\n"
        "            }\n"
        "\n"
        "            DetailsAction.ToggleDescriptionTranslation -> {\n"
        "                _state.update {\n"
        "                    val current = it.descriptionTranslation\n"
        "                    it.copy(\n"
        "                        descriptionTranslation = "
        "current.copy(isShowingTranslation = !current.isShowingTranslation),\n"
        "                    )\n"
        "                }\n"
        "            }",
    ),
    (
        "            is DetailsAction.TranslateWhatsNew -> {\n"
        "                translateWhatsNew(action.targetLanguageCode)\n"
        "            }",
        "            is DetailsAction.TranslateWhatsNew -> {\n"
        "                translateWhatsNew(action.targetLanguageCode)\n"
        "            }\n"
        "\n"
        "            is DetailsAction.TranslateDescription -> {\n"
        "                translateDescription(action.targetLanguageCode)\n"
        "            }",
    ),
])

patch("components/AppHeader.kt", [
    (
        "    onAppLabelClick: () -> Unit = {},\n"
        "    onOwnerClick: () -> Unit = {},\n"
        ") {",
        "    onAppLabelClick: () -> Unit = {},\n"
        "    onOwnerClick: () -> Unit = {},\n"
        "    descriptionTranslationLabel: String? = null,\n"
        "    onDescriptionTranslationToggle: (() -> Unit)? = null,\n"
        ") {",
    ),
    (
        "            isCurrentUserOwner = isCurrentUserOwner,\n"
        "            onOwnerClick = onOwnerClick,\n"
        "        ) {",
        "            isCurrentUserOwner = isCurrentUserOwner,\n"
        "            onOwnerClick = onOwnerClick,\n"
        "            descriptionTranslationLabel =\n"
        "                descriptionTranslationLabel?.takeIf { onDescriptionTranslationToggle != null },\n"
        "            onDescriptionTranslationToggle = onDescriptionTranslationToggle,\n"
        "        ) {",
    ),
    (
        "    isCurrentUserOwner: Boolean,\n"
        "    onOwnerClick: () -> Unit,\n"
        "    chips: @Composable () -> Unit,\n"
        ") {",
        "    isCurrentUserOwner: Boolean,\n"
        "    onOwnerClick: () -> Unit,\n"
        "    descriptionTranslationLabel: String?,\n"
        "    onDescriptionTranslationToggle: (() -> Unit)?,\n"
        "    chips: @Composable () -> Unit,\n"
        ") {",
    ),
    (
        "            text = repository.description ?: stringResource(Res.string.no_description),\n"
        "            role = KomiTextRole.Body,\n"
        "            color = personality.colors.onSurfaceVariant,\n"
        "        )\n"
        "        chips()",
        "            text = repository.description ?: stringResource(Res.string.no_description),\n"
        "            role = KomiTextRole.Body,\n"
        "            color = personality.colors.onSurfaceVariant,\n"
        "        )\n"
        "        // Shown only once the page holds a translation, so the header never offers a dead toggle.\n"
        "        if (descriptionTranslationLabel != null && onDescriptionTranslationToggle != null) {\n"
        "            KomiText(\n"
        "                text = descriptionTranslationLabel,\n"
        "                role = KomiTextRole.Label,\n"
        "                color = personality.colors.primary,\n"
        "                modifier =\n"
        "                    Modifier\n"
        "                        .clip(RoundedCornerShape(Spacing.xs))\n"
        "                        .clickable(onClick = onDescriptionTranslationToggle)\n"
        "                        .padding(vertical = Spacing.xs),\n"
        "            )\n"
        "        }\n"
        "        chips()",
    ),
])

patch("components/sections/Header.kt", [
    (
        "                            DetailsAction.OpenDeveloperProfile(\n"
        "                                state.repository.owner.login,\n"
        "                            ),\n"
        "                        )\n"
        "                    },\n",
        "                            DetailsAction.OpenDeveloperProfile(\n"
        "                                state.repository.owner.login,\n"
        "                            ),\n"
        "                        )\n"
        "                    },\n"
        "                    descriptionTranslationLabel =\n"
        "                        state.descriptionTranslation.translatedText\n"
        "                            ?.takeIf { it.isNotBlank() }\n"
        "                            ?.let {\n"
        "                                if (state.descriptionTranslation.isShowingTranslation) {\n"
        "                                    stringResource(Res.string.translation_card_show_original)\n"
        "                                } else {\n"
        "                                    stringResource(Res.string.translation_card_show_translation)\n"
        "                                }\n"
        "                            },\n"
        "                    onDescriptionTranslationToggle = {\n"
        "                        onAction(DetailsAction.ToggleDescriptionTranslation)\n"
        "                    },\n",
    ),
    (
        "import zed.rainxch.githubstore.core.presentation.res.newer_releases_no_build_for_device",
        "import zed.rainxch.githubstore.core.presentation.res.newer_releases_no_build_for_device\n"
        "import zed.rainxch.githubstore.core.presentation.res.translation_card_show_original\n"
        "import zed.rainxch.githubstore.core.presentation.res.translation_card_show_translation",
    ),
])

print("description auto-translation applied")
