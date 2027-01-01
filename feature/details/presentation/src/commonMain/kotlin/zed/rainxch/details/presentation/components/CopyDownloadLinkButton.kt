package zed.rainxch.details.presentation.components

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay
import org.jetbrains.compose.resources.stringResource
import org.koin.compose.koinInject
import zed.rainxch.core.domain.helpers.ClipboardHelper
import zed.rainxch.core.presentation.components.icon.KomiIcon
import zed.rainxch.core.presentation.icons.filled.ContentCopy
import zed.rainxch.core.presentation.icons.filled.DoneAll
import zed.rainxch.core.presentation.locals.LocalPersonality
import zed.rainxch.githubstore.core.presentation.res.Res
import zed.rainxch.githubstore.core.presentation.res.copy_download_link

// Copies the exact file the install button would download, so a link can be sent to someone else
// or opened on a desktop without picking the repository apart by hand.
@Composable
fun CopyDownloadLinkButton(
    downloadUrl: String,
    assetName: String,
    modifier: Modifier = Modifier,
) {
    val colors = LocalPersonality.current.colors
    val motion = LocalPersonality.current.motion
    val shape = RoundedCornerShape(LocalPersonality.current.shape.cornerSmall)
    val clipboardHelper = koinInject<ClipboardHelper>()
    val haptic = LocalHapticFeedback.current
    var copied by remember(downloadUrl) { mutableStateOf(false) }

    // The tick is feedback, not state: it returns to the copy icon on its own.
    LaunchedEffect(copied) {
        if (copied) {
            delay(COPIED_FEEDBACK_MS)
            copied = false
        }
    }

    Box(
        modifier =
            modifier
                .size(52.dp)
                .clip(shape)
                .background(colors.surfaceContainerHigh)
                .clickable {
                    clipboardHelper.copy(label = assetName, text = downloadUrl)
                    haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                    copied = true
                },
        contentAlignment = Alignment.Center,
    ) {
        AnimatedContent(
            targetState = copied,
            transitionSpec = {
                (scaleIn(motion.fastSpatial()) + fadeIn()) togetherWith (scaleOut() + fadeOut())
            },
            label = "copy-download-link",
        ) { isCopied ->
            KomiIcon(
                imageVector = if (isCopied) Icons.Filled.DoneAll else Icons.Filled.ContentCopy,
                contentDescription = stringResource(Res.string.copy_download_link),
                tint = if (isCopied) colors.primary else colors.onSurfaceVariant,
                modifier = Modifier.size(22.dp),
            )
        }
    }
}

private const val COPIED_FEEDBACK_MS = 1_500L
