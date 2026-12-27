# The old system: paper and Excel

> **Assumption.** We have not interviewed a laboratory yet. This page says how we think such work is done. Correct it after an interview: TO BE FILLED BY THE TEAM.

## How we think it works

1. An officer writes the item in a paper register and puts a seal on it.
2. Each person who takes the item signs a paper custody form.
3. Someone copies the register into an Excel file, to search it.
4. The report is a Word file, sent by email for review.

## What is good about it

Everyone knows it, it costs nothing, and paper works without electricity. A signature on paper is easy to understand.

## What goes wrong

| Problem | What CaseTrace does |
|---|---|
| Anyone can change a cell in Excel, and nobody sees it | Entries are chained by hashes, so a change is found |
| One person signs for both sides of a handover | The receiver must accept in their own account |
| The form and the Excel file say different things | There is one record |
| Nobody knows which report version was approved | An approved version is locked |

## The six parts of the old system

| Part | Here |
|---|---|
| Hardware | An office computer, a printer, a paper register, lockers |
| Support software | Windows |
| Application software | Excel, Word, email |
| Data | The register, custody forms, Excel files, reports |
| Business processes | Receive, seal, hand over, examine, review, return |
| Policies and rules | Who may hold an item, and how long papers are kept |

## Its value and its quality

We think its business value is **high**, because every case depends on it, and its quality is **low**, because changes cannot be seen. Such a system should be replaced or reengineered.

Reengineering means rebuilding the old system without new features. Its cost depends on the quality of the old system, the tools, the amount of data to convert, and skilled people. An Excel file has no program to rebuild, so replacing it is simpler.

## Choices for an old system

| Choice | Here |
|---|---|
| Stop using it | No, closed cases must stay readable |
| Leave it unchanged | Yes, for old cases |
| Improve it | No, Excel cannot protect a record |
| Replace it | Yes, for new cases |

**Our plan:** new cases start in CaseTrace. Old cases stay on paper until they close. We do not copy old custody entries, because CaseTrace would then show times and people that it did not see itself.
