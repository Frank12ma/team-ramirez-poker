[app]


​(str) Title of your application


​title = Team Ramirez Poker


​(str) Package name


​package.name = teamramirezpoker


​(str) Package domain (needed for android/ios packaging)


​package.domain = org.teamramirez


​(str) Source code where the main.py live


​source.dir = .


​(list) Source files to include (let empty to include all the files)


​source.include_exts = py,png,jpg,kv,atlas


​(str) Application versioning (method 1)


​version = 0.1.0


​(list) Application requirements


​comma separated e.g. requirements = sqlite3,kivy


​requirements = python3,kivy,pillow


​(str) Supported orientation (one of landscape, sensorLandscape, portrait or all)


​orientation = portrait


​(bool) Indicate if the application should be fullscreen or not


​fullscreen = 0


​(list) Permissions


​android.permissions = INTERNET


​(int) Target Android API, should be as high as possible.


​android.api = 33


​(int) Minimum API your APK will support.


​android.minapi = 21


​(str) Android NDK version to use


​android.ndk = 25b


​(str) Android SDK build tools version to use


​android.buildtools = 33.0.2


​(bool) Use --private data storage (True) or --dir public storage (False)


​android.private_storage = True


​(str) Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64


​android.archs = arm64-v8a


​(bool) enables Android auto backup feature (Android API >=23)


​android.allow_backup = True


​(str) Custom icon path (uncomment and place icon.png in project root if desired)


​icon.filename = %(source.dir)s/icon.png


​[buildozer]


​(int) Log level (0 = error only, 1 = info, 2 = debug (with command output))


​log_level = 2


​(int) Display warning if buildozer is run as root (0 = False, 1 = True)


​warn_on_root = 1


