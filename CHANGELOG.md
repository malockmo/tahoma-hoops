# Tahoma Hoops v0.12
- Checks version.json when opened, resumed, reconnected and every five minutes while visible.
- Update prompt never reloads automatically; disabled while current session has recorded plays.
- Service worker caches the app for offline navigation after an initial online load.
- Original navy/gold T app icon and manifest; existing installed icon may not refresh immediately.
- Existing local storage keys and backup format retained. Restore accepts null quarters for player-only sessions, including earlier v0.10/0.11 backups.
- No player data included in public files.

## Deployment
Back up from the exact browser or home-screen app that contains your games. Upload index.html, version.json, sw.js, manifest.json, icon-192.png, icon-512.png, and CHANGELOG.md together to the existing repository root in one commit. Do not change the website address or remove the installed app. Finish the current session before reopening. Verify v0.12, roster, history, and offline status. Test offline after an online load. Safari and standalone storage remain separate; backup/restore is required to transfer games between them.

## Future releases
Keep storage keys and compatible schema. Update APP_VERSION and the visible version in index.html, version.json, and the CACHE version in sw.js together. Upload changed files in one commit. Test old backups, active-session guards, online update and offline navigation. No forced reload of an open page. Online navigation can load the newer version when reopened; a saved in-progress game is retained.
