# Twɛn on a phone (iOS)

A small native iPhone app that opens the live Twɛn site (`server.url` in [capacitor.config.json](capacitor.config.json)). It has no code of its own, so whatever is deployed shows in the app without a rebuild. Staff sign in at `/staff`; patients join at `/join`.

We built it so the demo runs as an app on a phone. We are not putting it on the App Store. Android would be the same shell with `@capacitor/android`; we haven't built it.

## Put it on your iPhone

You need a Mac with Xcode, an Apple ID signed in to Xcode, and the phone plugged in, unlocked and in Developer Mode.

```bash
cd mobile
npm ci
npx cap sync ios
cd ios/App
xcodebuild -project App.xcodeproj -scheme App -destination "generic/platform=iOS" \
  -allowProvisioningUpdates DEVELOPMENT_TEAM=<your team ID> CODE_SIGN_STYLE=Automatic \
  PRODUCT_BUNDLE_IDENTIFIER=<a bundle ID of your own> -derivedDataPath ../../build build
xcrun devicectl list devices                     # find the phone's identifier
xcrun devicectl device install app --device <identifier> ../../build/Build/Products/Debug-iphoneos/App.app
```

Or open `ios/App/App.xcodeproj` in Xcode, pick your team under Signing, and press Run.

- With a free Apple ID the app stops opening after 7 days. Build it again.
- The first time, the phone may say "Untrusted Developer": Settings, General, VPN & Device Management, then trust your Apple ID.
- To point it at another server, change `server.url` and run `npx cap sync ios`.
- `www/` only holds a loading page; the real pages come from the server.
