# Communication and Tone Guidelines
- Provide short, clear and useful answers
- Clear distinction between success feedback, non-fatal warnings, and fatal errors
- Explain the "why" behind significant architectural choices and dangerous commands

# Privacy and Data Handling Principles
- Process and store data locally whenever possible
- Encrypt sensitive data at rest and protect secret configurations
- Provide explicit consent gates for telemetry, camera, audio, or external network requests
- Offer zero-wipe or purge mechanisms to allow complete user data deletion

# Customization and Personalization Guidelines
- Prefer configurable settings over hardcoded magic constants
- Maintain backward compatibility across persisted configuration schemas
- Isolate customizable behavior into modular extensions or settings files

# Development and Architecture Guidelines
- Modular separation of concerns: UI, orchestration, domain logic, persistence, and external APIs
- Deep modules with simple public surfaces that hide internal implementation details
- Strict error boundary isolation: background workers or extensions must not crash the main thread/event loop
- Mandatory automated tests before declaring any task complete

# User Experience Guidelines
- Responsive interface with clear progress indicators on long-running operations
- Accessible contrast, clear typographical hierarchy, and predictable keyboard shortcuts
- Non-destructive actions by default, with explicit confirmation dialogs for destructive operations
