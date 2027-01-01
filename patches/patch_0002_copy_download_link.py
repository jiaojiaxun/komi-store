#!/usr/bin/env python3
"""patch_0002 -- wire the copy-download-link button into the details install row.

The button component itself is tracked in this branch (components/CopyDownloadLinkButton.kt). This
script only performs the edits that must be textual because they sit inside large files: the install
row, the import, and the two string resources.

Idempotent: an edit already present is skipped, so a resumed or repeated run is harmless.
"""

import pathlib
import sys

PRES = pathlib.Path("feature/details/presentation/src/commonMain/kotlin/zed/rainxch/details/presentation")
RES = pathlib.Path("core/presentation/src/commonMain/composeResources")

OLD_ROW = '''    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        SmartInstallButton('''

NEW_ROW = '''    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        SmartInstallButton('''


ANCHOR_ROW = '''                            modifier = Modifier.weight(1f),
                        )
                        if (canInspectApk) {'''

INSERT_ROW = '''                            modifier = Modifier.weight(1f),
                        )
                        val downloadUrl = state.primaryAsset?.downloadUrl
                        if (!downloadUrl.isNullOrBlank()) {
                            CopyDownloadLinkButton(
                                downloadUrl = downloadUrl,
                                assetName = state.primaryAsset?.name.orEmpty(),
                            )
                        }
                        if (canInspectApk) {'''


def fail(where, anchor):
    sys.exit("::error title=patch_0002::anchor not found in %s: %r" % (where, anchor.strip().splitlines()[0][:70]))


def ensure(path, old, new, label=""):
    text = path.read_text(encoding="utf-8")
    if new in text:
        print("SKIP%s: already applied" % label)
        return
    if text.count(old) != 1:
        fail("%s%s" % (path, label), old)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print("applied%s" % label)


def main():
    header = PRES / "components/sections/Header.kt"
    ensure(header, ANCHOR_ROW, INSERT_ROW, ":install row")
    ensure(
        header,
        "import zed.rainxch.details.presentation.components.AppHeader\n",
        "import zed.rainxch.details.presentation.components.AppHeader\n"
        "import zed.rainxch.details.presentation.components.CopyDownloadLinkButton\n",
        ":import",
    )
    ensure(
        RES / "values/strings.xml",
        '    <string name="link_copied_to_clipboard">Link copied to clipboard</string>\n',
        '    <string name="link_copied_to_clipboard">Link copied to clipboard</string>\n'
        '    <string name="copy_download_link">Copy download link</string>\n',
        ":values",
    )
    ensure(
        RES / "values-zh-rCN/strings-zh-rCN.xml",
        '    <string name="link_copied_to_clipboard">链接已复制到剪贴板</string>\n',
        '    <string name="link_copied_to_clipboard">链接已复制到剪贴板</string>\n'
        '    <string name="copy_download_link">复制下载链接</string>\n',
        ":values-zh-rCN",
    )
    print("copy-download-link applied")


if __name__ == "__main__":
    main()
