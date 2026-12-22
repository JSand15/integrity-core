# integrity-core

Shared engine for JSand15 Claude Code plugins. Standard-library-only Python 3.9+. Hooks fail open on internal errors, use local redacted metadata only, and never make network calls. Consumer plugins vendor a versioned copy under core/ic_core/.

## Test

Run `pytest` from the repository root.
