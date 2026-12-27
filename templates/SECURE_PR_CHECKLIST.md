# Secure pull request checklist

The reviewer is not the writer. Answer each line with yes, or say why it does not apply.

- [ ] Every new address checks login, then the case, then the role.
- [ ] The new address is in the access table in `test_access.py`.
- [ ] Every input is checked on the server, with a limit on its length or size.
- [ ] A service that changes a case locks it first and reads the row again.
- [ ] Database queries use parameters. No SQL is built from text.
- [ ] An error shows a plain sentence and a reference number, never a stack trace.
- [ ] Logs hold no password, session key, evidence content or report text.
- [ ] No secret, key or `.env` file is in the change.
- [ ] New packages are needed, known and free of known weaknesses.
- [ ] A test fails without this change and passes with it.
- [ ] The reviewer can explain the change without help.

Reviewed by:
Date:
