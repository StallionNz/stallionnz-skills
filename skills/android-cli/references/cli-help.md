# `android` CLI help output

Reference dump of the `android help` output. Read this when you need an exact command flag; the workflow lives in `SKILL.md`.

```none
Usage: android [-Vhv] [--sdk=PARAM] [COMMAND]
  -h, --help       Shows the help message for the specified command
      --sdk=PARAM  Path to the Android SDK
  -v, --verbose    Enable verbose output for troubleshooting
  -V, --version    Print version information and exit
Commands:
  analyze     Analyzes the file(s) (AAB, APK, JAR, AAR) at the given location(s)
              and reports back all available details
  auth        Authentication commands. Log in to and out of Google services for
              Android CLI
  build       Build android artifacts
  completion  Installs shell autocomplete configuration for Android CLI in the
              current user profile
  create      Creates a new Android project from available templates. You can
              specify the project name, output directory, `minSdk` value, and
              dry-run execution
  describe    Analyzes an Android project to generate descriptive metadata. This
              command identifies and outputs the paths to JSON files that detail
              the project's structure, including build targets and their
              corresponding output artifact locations (such as APKs). This
              information enables other tools and commands to locate build
              artifacts efficiently
  device      Manage Android devices. Mirror connected devices or emulators in a
              desktop window and manage remote physical device reservations
  docs        Searches and fetches developer documentation from the official
              Android Knowledge Base
  emulator    Manages Android Virtual Devices (AVDs). Includes commands to
              start, stop, list, and view details about emulators
  help        Shows the help information for a specified command
  info        Prints environment information including SDK location and
              configuration variables
  init        Initializes the environment for Android CLI. Sets up required
              configurations, directories, and default skills
  input       Interact with Android apps by performing gestures and key events
              on UI elements
  install     Installs an Android app (one or more APKs) on a connected device
              or emulator without activating any components, using incremental
              optimizations for faster deployment than `adb`
  layout      Returns the layout tree of an app
  preview     Renders Jetpack Compose @Preview functions to PNG images and
              optionally exports component tree JSON files. Runs without a
              device or an IDE
  profiler    Profiles Android apps, games, and devices
  run         Deploys and launches an Android app on a connected device or
              emulator
  screen      Captures and inspects the screen of a connected Android device or
              emulator
  sdk         Manages the Android SDK installation. Includes commands to
              install, update, remove, and list available and installed SDK
              packages
  signals     Queries app stability and field telemetry from Crashlytics
  skills      Manages Android CLI skills. Includes commands to install, remove,
              list, and search for skills by keyword
  studio      Connects Android CLI to a running Android Studio instance to
              analyze files, find declarations and usages, render Compose
              previews, and look up library versions
  update      Updates Android CLI to the latest version

analyze
          Usage: android analyze [-h] [--analysis=PARAM] [--format=PARAM] <path>
          Analyzes the file(s) (AAB, APK, JAR, AAR) at the given location(s) and
          reports back all available details
          
          Options:
                --analysis=PARAM  Analysis category to filter output (basic,
                                  optimization). Supports comma-separated values
                                  (default: all)
            -f, --format=PARAM    Output format: json, textproto. If omitted,
                                  output is formatted for human readability
            -h, --help            Shows the help message for the specified
                                  command
          
          android options:
                --sdk=PARAM       Path to the Android SDK
            -v, --verbose         Enable verbose output for troubleshooting
            -V, --version         Print version information and exit
          
          Positional Parameters:
            <path>  Path to the target file(s) to analyze (AAB, APK, JAR, AAR)

auth
          Usage: android auth [-h] [COMMAND]
          Authentication commands. Log in to and out of Google services for
          Android CLI
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            login   Log in to Google services for Android CLI
            logout  Log out from Google services for Android CLI
            status  Prints the currently signed-in account

build
          Usage: android build [-h] [<reference>] [-- <build_args>]
          Build android artifacts
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          
          Positional Parameters:
            <reference>      Build reference ([system://][path]?[target])
            -- <build_args>  Arguments passed verbatim to the build system. Use
                             -- to separate from other arguments

completion
          Usage: android completion [-h] [<shell>]
          Installs shell autocomplete configuration for Android CLI in the
          current user profile
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          
          Positional Parameters:
            <shell>  If provided, prints the completion configuration script for
                     the specified shell without installing it. Supports Bash
                     and Zsh

create
          Usage: android create [-h] [--application-id=PARAM] [--force] [--list]
                                [--min-sdk=PARAM] [--name=PARAM] [--namespace=PARAM]
                                [--output=PARAM] [<template-name>]
          Creates a new Android project from available templates. You can
          specify the project name, output directory, `minSdk` value, and
          dry-run execution
          
          Options:
                --application-id=PARAM  The app ID for the app, for example
                                        `com.example.myapp`
                --force                 Allow creating the project in a
                                        non-empty directory, overwriting
                                        existing files
            -h, --help                  Shows the help message for the specified
                                        command
                --list                  List all available templates
                --min-sdk=PARAM         The `minSdk` value supported by the app
                                        (the default value is defined in the
                                        template)
                --name=PARAM            The name of the app, for example `My
                                        Application`
                --namespace=PARAM       The namespace for resources and package
                                        name for Kotlin source files
            -o, --output=PARAM          The destination project directory path
                                        (the default value is `.`)
          
          android options:
                --sdk=PARAM             Path to the Android SDK
            -v, --verbose               Enable verbose output for
                                        troubleshooting
            -V, --version               Print version information and exit
          
          Positional Parameters:
            <template-name>  The template name

describe
          Usage: android describe [-h] [--project_dir=PARAM]
          Analyzes an Android project to generate descriptive metadata. This
          command identifies and outputs the paths to JSON files that detail the
          project's structure, including build targets and their corresponding
          output artifact locations (such as APKs). This information enables
          other tools and commands to locate build artifacts efficiently
          
          Options:
            -h, --help               Shows the help message for the specified
                                     command
                --project_dir=PARAM  The project directory to describe
          
          android options:
                --sdk=PARAM          Path to the Android SDK
            -v, --verbose            Enable verbose output for troubleshooting
            -V, --version            Print version information and exit

device
          Usage: android device [-h] [COMMAND]
          Manage Android devices. Mirror connected devices or emulators in a
          desktop window and manage remote physical device reservations
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            hub     Launches a desktop window for real-time screen mirroring and
                    interactive control of a connected Android device or
                    emulator
            remote  Manage remote physical devices. Includes commands to list,
                    reserve, connect to, and manage remote device reservations

docs
          Usage: android docs [-h] [COMMAND]
          Searches and fetches developer documentation from the official Android
          Knowledge Base
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            fetch   Fetches an Android documentation article from a URL starting
                    with `kb://`
            search  Searches Android documentation. Enclose keywords in quotes

emulator
          Usage: android emulator [-h] [COMMAND]
          Manages Android Virtual Devices (AVDs). Includes commands to start,
          stop, list, and view details about emulators
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            create  Creates a virtual device
            list    Lists available virtual devices
            remove  Deletes a virtual device
            start   Launches the specified virtual device. This command returns
                    when the emulator is fully started and ready to use
            stop    Stops the specified virtual device

help
          Usage: android help [-h] [COMMAND]
          Shows the help information for a specified command
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          
          Positional Parameters:
            COMMAND  The command to show help for

info
          Usage: android info [-h] [<field>]
          Prints environment information including SDK location and
          configuration variables
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          
          Positional Parameters:
            <field>  The specific field to print the value of (sdk, version,
                     launcher_version). If omitted, prints all fields

init
          Usage: android init [-h]
          Initializes the environment for Android CLI. Sets up required
          configurations, directories, and default skills
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit

input
          Usage: android input [-h] [--device=PARAM] [COMMAND]
          Interact with Android apps by performing gestures and key events on UI
          elements
          
          Options:
                --device=PARAM  Device serial number or emulator ID (as reported
                                by 'adb devices')
            -h, --help          Shows the help message for the specified command
          
          android options:
                --sdk=PARAM     Path to the Android SDK
            -v, --verbose       Enable verbose output for troubleshooting
            -V, --version       Print version information and exit
          Commands:
            key     Press a hardware button, navigation key, or Android keycode
            scroll  Scroll a container element, optionally until a target
                    element appears
            swipe   Swipe from a UI element matching a selector in a given
                    direction
            tap     Tap on a UI element matching a selector
            text    Type text into a UI element matching a selector

install
          Usage: android install [-h] [--apks=PARAM] [--device=PARAM] [--install-options=PARAM]
                                 [--use-delta-install] [<apks_or_reference>] [--
                                 <build_args>]
          Installs an Android app (one or more APKs) on a connected device or
          emulator without activating any components, using incremental
          optimizations for faster deployment than `adb`
          
          Options:
                --apks=PARAM             The paths to the APKs, comma separated
                --device=PARAM           The device serial number
            -h, --help                   Shows the help message for the
                                         specified command
                --install-options=PARAM  Additional options or flags to pass to
                                         package manager install (for example,
                                         `-g`, `-d`)
                --use-delta-install      Use fast delta install (speeds up
                                         incremental updates by transferring
                                         only modified code and resources;
                                         default: `true`)
          
          android options:
                --sdk=PARAM              Path to the Android SDK
            -v, --verbose                Enable verbose output for
                                         troubleshooting
            -V, --version                Print version information and exit
          
          Positional Parameters:
            <apks_or_reference>  APK file path(s) or a build reference
                                 ([system://][path]?[target])
            -- <build_args>      Arguments passed verbatim to the build system.
                                 Use -- to separate from other arguments

layout
          Usage: android layout [-dhp] [--device=PARAM] [--flat] [--full] [--no-idle]
                                [--output=PARAM]
          Returns the layout tree of an app
          
          Options:
                --device=PARAM  The device serial number
            -d, --diff          Deprecated; no-op flag. Will be removed in a
                                future release
                --flat          Returns a flat list instead of a tree
                --full          Returns the full tree, including non-interactive
                                and hidden elements
            -h, --help          Shows the help message for the specified command
                --no-idle       Don't wait for layout idle state when fetching
                                layout
            -o, --output=PARAM  Writes the layout to the specified file or
                                directory. If omitted, prints to standard output
            -p, --pretty        Pretty-prints the returned JSON
          
          android options:
                --sdk=PARAM     Path to the Android SDK
            -v, --verbose       Enable verbose output for troubleshooting
            -V, --version       Print version information and exit

preview
          Usage: android preview [-h] [COMMAND]
          Renders Jetpack Compose @Preview functions to PNG images and
          optionally exports component tree JSON files. Runs without a device or
          an IDE
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            list    Lists available Jetpack Compose @Preview functions in a
                    target
            render  Builds a target and renders its Jetpack Compose @Preview
                    functions to PNG images and optional component tree JSON
                    files

profiler
          Usage: android profiler [-h] [COMMAND]
          Profiles Android apps, games, and devices
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            heapdump     Capture Android JVM heap dump snapshots (requires API
                         29+)
            session      Manage profiling sessions of any type: list them, query
                         their status, or terminate them
            systemtrace  System tracing tools. Captures CPU scheduling, thread
                         slices, frame lifecycle, GPU counters, and Vulkan
                         timing into a Perfetto trace file

run
          Usage: android run [-h] [--activity=PARAM] [--apks=PARAM] [--debug] [--device=PARAM]
                             [--install-options=PARAM] [--type=PARAM] [--use-delta-install]
                             [<apks_or_reference>] [-- <build_args>]
          Deploys and launches an Android app on a connected device or emulator
          
          Options:
                --activity=PARAM         The activity name
                --apks=PARAM             The paths to the APKs, comma separated
                --debug                  Run in debug mode
                --device=PARAM           The device serial number
            -h, --help                   Shows the help message for the
                                         specified command
                --install-options=PARAM  Additional options or flags to pass to
                                         package manager install (for example,
                                         `-g`, `-d`)
                --type=PARAM             The component type (`ACTIVITY`,
                                         `WATCH_FACE`, `TILE`, `COMPLICATION`,
                                         `DECLARATIVE_WATCH_FACE`,
                                         `WEAR_WIDGET`)
                --use-delta-install      Use fast delta install (speeds up
                                         incremental updates by transferring
                                         only modified code and resources;
                                         default: `true`)
          
          android options:
                --sdk=PARAM              Path to the Android SDK
            -v, --verbose                Enable verbose output for
                                         troubleshooting
            -V, --version                Print version information and exit
          
          Positional Parameters:
            <apks_or_reference>  APK file path(s) or a build reference
                                 ([system://][path]?[target])
            -- <build_args>      Arguments passed verbatim to the build system.
                                 Use -- to separate from other arguments

screen
          Usage: android screen [-h] [COMMAND]
          Captures and inspects the screen of a connected Android device or
          emulator
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            capture  Outputs the device screen to a PNG
            resolve  Targets UI elements visually. Substitutes bounding box
                     coordinates from an annotated screenshot into a string,
                     replacing all instances of `#N` with the center coordinates
                     of the bounding box labeled `N`

sdk
          Usage: android sdk [-h] [--ignore-outdated-xmls] [--platform=PARAM]
                             [COMMAND]
          Manages the Android SDK installation. Includes commands to install,
          update, remove, and list available and installed SDK packages
          
          Options:
            -h, --help                  Shows the help message for the specified
                                        command
                --ignore-outdated-xmls  When installing or updating packages, do
                                        not update other packages' XML files
                --platform=PARAM        Target platform `<os>_<arch>` (for
                                        example, `linux_x86_64`, `mac_arm64`, or
                                        `windows_x86`); defaults to the current
                                        host
          
          android options:
                --sdk=PARAM             Path to the Android SDK
            -v, --verbose               Enable verbose output for
                                        troubleshooting
            -V, --version               Print version information and exit
          Commands:
            install  Installs SDK packages
            list     Lists installed and available SDK packages
            remove   Removes packages from the SDK
            update   Updates one or all packages to the latest version

signals
          Usage: android signals [-h] [COMMAND]
          Queries app stability and field telemetry from Crashlytics
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            context  Lists accessible Crashlytics projects and apps
            crashes  Lists, describes, and analyzes field-reported crash, ANR,
                     and non-fatal issues
            heaps    Lists, describes, and downloads heap dumps collected on
                     low-memory events

skills
          Usage: android skills [-h] [COMMAND]
          Manages Android CLI skills. Includes commands to install, remove,
          list, and search for skills by keyword
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            add     Installs a specific skill by its ID to your environment
            find    Searches for available skills in the repository matching a
                    keyword
            list    Lists installed and available skills
            remove  Removes an installed skill by its ID
            update  Updates installed skills

studio
          Usage: android studio [-h] [COMMAND]
          Connects Android CLI to a running Android Studio instance to analyze
          files, find declarations and usages, render Compose previews, and look
          up library versions
          
          Options:
            -h, --help       Shows the help message for the specified command
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
          Commands:
            analyze-file            Analyzes a file in Android Studio
            check                   Checks the status of running Android Studio
                                    instances
            find-declaration        Finds the declaration of a symbol
            find-usages             Finds usages of a symbol
            open-file               Opens a file in Android Studio
            render-compose-preview  Renders a Compose preview in Android Studio
            version-lookup          Looks up the latest available versions of
                                    Maven artifacts, Android versions, and SDK
                                    tools

update
          Usage: android update [-h] [--url=PARAM]
          Updates Android CLI to the latest version
          
          Options:
            -h, --help       Shows the help message for the specified command
                --url=PARAM  The URL to download the update from
          
          android options:
                --sdk=PARAM  Path to the Android SDK
            -v, --verbose    Enable verbose output for troubleshooting
            -V, --version    Print version information and exit
```
