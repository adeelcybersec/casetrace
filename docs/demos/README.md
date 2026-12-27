# Safe demonstration: SQL injection (CWE-89)

`search_demo.py` holds a small vulnerable function beside the fixed one. The application never uses it, and it works only on a database in memory.

Run these from the repository root:

```bash
python docs/demos/search_demo.py
python -m pytest docs/demos -p no:django
```

**What happens.** Ali searches for `' OR '1'='1' --`. The first quote ends the text that the programmer expected. The rest becomes part of the SQL command, `OR '1'='1'` is always true, and `--` hides the end of the command. The vulnerable function then shows Sana's secret case.

**The fix.** `?` marks a place for a value. The database receives the command and the value separately, so the value can never become a command. Django does the same for every query we write, and `test_search_treats_sql_as_text` checks it in the real application.
