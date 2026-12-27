# Coding standard

| Topic | Rule |
|---|---|
| Style | PEP 8, made by black with lines of 100, and checked by flake8. ESLint for TypeScript. |
| Names | Say what a thing is: `sent_at`, not `d2`. Functions begin with a verb. |
| Size | Most functions fit in about 30 lines and do one thing. |
| Comments | Say why, not what. |
| Numbers | A number with a meaning gets a name: `MAX_FILE_BYTES`. |
| Layers | Views check and answer. Services hold the rules. Models hold the data. |
| Errors | Exceptions for user mistakes. Assertions only in tests. Never a bare `except`. |
| Types | Type hints on services. No `any` in TypeScript. |
| Tests | Prepare, call, compare. The name says what must be true. |
| Commits | One change, with a sentence that says what it does. |
