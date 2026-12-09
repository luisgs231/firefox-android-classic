# Firefox for Android, classic look

Firefox for Android with the Firefox 147 look, rebuilt automatically for every new Firefox release.

## What it changes

* **The old toolbar.** Mozilla removed the View based toolbar after Firefox 147. This build puts it back: home button on the left, rectangular address field with small corners, tab counter and menu button, and no new tab button. The home screen gets the same toolbar, and tapping the address field opens the old search screen.
* **The pre-Nova colors** of Firefox 147.
* **The old screens.** The dropdown menu of the menu button, the tabs tray, the toolbar of custom tabs (links opened from other apps), the first run pages and the Firefox 147 look of settings, switches, buttons, popups and the tab strip, wherever Mozilla changed them to the Nova design.

What stays as in the current release: features that Firefox 147 did not have, such as tab groups, toolbar customization and the OLED theme.

## How it works

A GitHub Actions workflow runs every day. When Mozilla tags a new Firefox for Android release, it:

1. downloads that release's source code,
2. puts the old toolbar back (`patch/classic-toolbar.patch`: Mozilla's removal commits reverted and adapted to the current code),
3. puts the Firefox 147 colors back (`patch/apply_classic_look.py`),
4. puts the old screens back (`patch/classic-ui.patch`),
5. builds the app with Mozilla's prebuilt browser engine,
6. signs it and publishes the APK (arm64) as a draft release, replacing the previous one.

If a new Firefox changes the code the patches rely on, the build fails and nothing is published. The patches then have to be regenerated for that release.

To build a specific version by hand: **Actions → Build Firefox for Android (classic look) → Run workflow**, and enter a tag such as `FIREFOX-ANDROID_162_0_RELEASE`.

## Install

Releases are drafts, so they are visible only to the repository owner, or to an app that reads them with a token. The app ID is `org.mozilla.firefox`, so it installs over an existing Firefox and keeps your data. That needs a phone that accepts a different signature, because the official Firefox is signed with Mozilla's key.

## The signing key is in this repo on purpose

`signing/release.pk8` (the private key, with no password) and `signing/release.x509.pem` (its certificate) are committed openly. There is nothing to protect: the key only exists so the APK can be installed, and anyone can build the same app from this repository anyway.

## Not affiliated with Mozilla

This is an unofficial build. Firefox is a trademark of the Mozilla Foundation. Source code: [mozilla-firefox/firefox](https://github.com/mozilla-firefox/firefox), MPL 2.0.
