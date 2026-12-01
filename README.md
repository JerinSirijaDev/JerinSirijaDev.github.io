# JerinSirijaDev.github.io

Personal portfolio for illustration and software projects, built with static HTML, CSS, and JavaScript for GitHub Pages.

## Local content tools

- Double-click `tools/Add Artwork.desktop` to open the artwork uploader. Choose multiple images, see the current file's thumbnail and filename, fill in its details, and create artworks one by one. The form advances through the selected images and rebuilds the gallery locally.
- In the artwork form, choose Krita, Photoshop, or ibis Paint, or choose **Other** to enter a custom software or traditional medium. It appears on the card's back with its matching icon.
- The Krita icon is from the [Krita project](https://github.com/KDE/krita). Photoshop and ibis Paint icons are from their respective [App Store listings](https://apps.apple.com/app/adobe-photoshop/id1457771281) and [ibis Paint X listing](https://apps.apple.com/app/ibis-paint-x/id450722833).
- Double-click `tools/Add Journal.desktop` to create a journal entry. The entry body supports Markdown, including links and images.
- Use **Rebuild journal locally** in the journal form to regenerate the journal page, article pages, and RSS feed from the current Markdown entries. This removes stale generated entries locally; it does not publish or push changes.

Both tools save content in the repository and rebuild generated pages locally. Review and commit the changes, then push to publish them. The desktop launchers and shell scripts are local-only and ignored by Git.
