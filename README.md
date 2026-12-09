# Lovely Fashion Lab — Android APK project

A free-tools Android Studio project that wraps the existing Lovely Fashion Lab catalog editor in an Android WebView. It supports selecting multiple images from the phone through Android's file picker and stores the editor's custom template settings in WebView local storage.

## Current scope (important)
- This project builds an installable **debug APK** using the included GitHub Actions workflow.
- The bundled editor creates catalog layouts from the photos you upload. It does **not** yet generate a realistic AI model try-on.
- The AI try-on service is a separate online backend and must be deployed and connected before the AI feature can work. No paid API key is embedded, and no AI inference is claimed to be active in this APK.
- A powerful Android phone helps with the interface and image handling, but the AI model is intended to run on a cloud GPU, not inside the APK.

## Build the APK with free tools
1. Create a GitHub account if you do not already have one.
2. Create a **public** repository named `lovely-fashion-lab` (GitHub Actions free minutes/limits depend on account and current GitHub policy).
3. Upload the contents of this project to the repository root.
4. Open the repository's **Actions** tab. Select **Build Lovely Fashion Lab APK** and tap **Run workflow**.
5. When the workflow finishes successfully, open its run, scroll to **Artifacts**, and download `Lovely-Fashion-Lab-debug-APK`.
6. Extract the ZIP on your Android phone, tap `app-debug.apk`, and allow installation from that source if Android asks.

## Build locally in Android Studio
Open this folder in Android Studio with JDK 17 and Android SDK 35 installed, then run `assembleDebug`.

## App identity
- App name: Lovely Fashion Lab
- Package: `com.lovelythrift.fashionlab`
- Minimum Android: Android 6.0 (API 23)
- Version: 1.0.0

## Next AI integration milestone
Deploy the Python virtual try-on service separately (for example, on an eligible free cloud GPU space), then add a secure service URL and upload flow to the app. Free GPU availability, queues, daily quotas and model hosting policies can change; this project does not promise unlimited free AI generations.

## Included online AI backend prototype
The `backend-prototype/` folder contains the earlier Gradio + FASHN virtual try-on prototype. It is provided as a **starting point only**, not a tested/deployed service. Before connecting it to the APK, the dependency versions, model repository access, GPU decorator/runtime, and model API must be validated in the target hosting environment. It currently accepts a user-supplied model/person photo and garment photo(s); it does not synthesize a Korean model from a garment-only photo. The try-on result may change small garment details, so verify each item against the original before selling.
