# Lovely Fashion Lab — Android APK project

An Android WebView application that packages the Lovely Fashion Lab catalog editor. The editor supports selecting multiple clothing photos, composing a catalog image, customizing its appearance, saving template settings in WebView local storage, and exporting a PNG.

## Current scope

- The GitHub Actions workflow builds an installable **debug APK**.
- The bundled Android app is a catalog-layout editor. It does **not** currently perform AI virtual try-on.
- `backend-prototype/` is a separate, unverified Gradio/FASHN experiment. It is not called by the Android app and is not part of the APK build.
- Catalog composition happens in the WebView. The prototype AI backend, if separately deployed, would process uploaded images on its hosting service.

## Build the APK with GitHub Actions

1. Create or open a GitHub repository.
2. Upload the **contents** of this project folder to the repository root. The `.github` folder must be at the repository root.
3. Ensure the default branch is `main`, or change the branch name in `.github/workflows/build-apk.yml`.
4. Open **Actions**.
5. Select **Build Lovely Fashion Lab APK**.
6. Select **Run workflow** and confirm.
7. When the run succeeds, open the run summary and download the `Lovely-Fashion-Lab-debug-APK` artifact.
8. Extract the downloaded artifact ZIP and install `app-debug.apk` on the Android device. Android may ask you to allow installation from the app used to open the file.

The workflow explicitly provisions JDK 17, Gradle 8.9, Android SDK Platform 35, and Android Build Tools 35.0.0 before running `clean assembleDebug`.

## Build locally in Android Studio

Open this folder as an existing Android Studio project. Use JDK 17 and install Android SDK Platform 35 and Build Tools 35.0.0 from SDK Manager. Then run the Gradle task `:app:assembleDebug`.

## App identity

- App name: Lovely Fashion Lab
- Application ID: `com.lovelythrift.fashionlab`
- Minimum Android: Android 6.0 (API 23)
- Compile/target SDK: 35
- Version: 1.0.0

## AI backend prototype (separate from Android build)

The `backend-prototype/` folder contains an earlier Gradio + FASHN virtual try-on experiment. It is not required to build the Android APK. It has not been validated or deployed as part of this project. It expects a user-supplied person/model image as well as garment photos; it does not create a model from a garment-only photo. Before business use, validate the model API, dependencies, GPU hosting, privacy/retention terms, and output fidelity.
