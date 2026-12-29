# Viva questions

Say the answers in your own words. An answer that you only remember will not survive the next question.

## Chapter 2: software processes

1. **Which process model did you use?** A mix. The strict rules were specified first, as in a plan-based process, and the parts were then built in small increments. The reasons are in `00_PROJECT_PLAN.md`.
2. **Why not a pure waterfall?** We were not sure about the screens, and a late change is expensive. So we made a prototype before the back end.
3. **What was the prototype for?** To answer questions about the screens, their words and their order. It had no server, so it could not answer questions about speed.
4. **What are the four basic activities of every process?** Specification, development, validation and evolution. Our stages 1, 3 to 7, 7 and 9, and 8 show them.
5. **What did you reuse?** Django, allauth for login, React, and libraries for signing and PDF files. Login is easy to get wrong, so tested code is safer than our own.
6. **How do you handle change?** In two ways. The prototype finds changes early, and increments make a late change cheaper.

## Chapter 3: agile development

7. **What is a user story?** A short sentence that says who wants what and why, with conditions that can be tested. US-16, accepting an item, is an example.
8. **What does test-first mean, and can you prove it?** The test is written and fails before the code exists. The commits "Add failing tests for handovers" and "Add failing tests for reports" come before the code.
9. **What does continuous integration do for you?** It checks style, tests, packages and the image after every push. A mistake is found while the change is still small.
10. **Did you do pair programming with the AI?** No. Pair programming is two people who both understand the code and change places. `AI_USE.md` says what the AI did.
11. **What is a sprint review, and what is a retrospective?** The review looks at the product with the customer. The retrospective looks at how the team worked.
12. **When is agile a bad choice?** When a large system, separate teams or a regulator needs a full specification first. Our record rules are a small example, so we fixed them first.

## Chapter 4: requirements

13. **What is the difference between a user and a system requirement?** A user requirement says in plain words what a person needs. A system requirement says exactly what the system shall do. One UR leads to several SRs.
14. **Give a requirement that is not a function.** With 20 users at once, 95% of ordinary requests finish within 3 seconds. It has a number, so it can be tested.
15. **How do you know that nothing was forgotten?** The traceability table links each requirement to a story, code and a test. An empty cell would show a gap.
16. **Did you interview users?** No, and we say so. The assumptions are listed in the SRS, and `LEGACY_SYSTEM.md` is marked as an assumption.
17. **How do you check requirements?** We ask if each one is needed, clear, consistent, possible and testable. The prototype and the tests help.

## Chapter 5: system models

18. **What does the context diagram show?** What is inside the system and what is outside, such as Google, R2 and the outsider who checks the file.
19. **Generalization or aggregation?** Generalization is "is a": an exhibit is an evidence item. Aggregation is "has a": a case has evidence items.
20. **What does the state diagram of a case tell a programmer?** Which moves are allowed. `require_state` refuses all others with 409.
21. **When is a sequence diagram better than a class diagram?** When the order of messages matters, as in accepting a handover. A class diagram shows structure, not time.
22. **Are there circles in your package diagram?** Not between service files, so each one can be understood and tested alone. The apps as a whole do depend on each other: `custody` and `evidence` use each other, and that is why `custody` has two rule files.

## Chapter 8: testing

23. **What is the difference between validation and defect testing?** Validation shows that a requirement is met, such as the story test. Defect testing tries to break the system, such as the attack tests.
24. **Can tests prove that there are no faults?** No. They can show faults, but not that none are left.
25. **What are partitions and boundaries?** Groups of input that should behave alike, and the edges of these groups. For a file we test 0 bytes, the limit, and one byte more. The test sets a small limit, so that it stays fast.
26. **How do you test two people at the same moment?** Two threads accept the same handover against a real PostgreSQL. Exactly one succeeds, and there is one new entry.
27. **What does a coverage number mean?** The share of lines that the tests ran. It does not mean that every result was checked.
28. **What is the access table test?** It calls every address with every role and compares the code. It also fails when a new address is missing from the table.
29. **What is a regression test?** An old test that is run again after a change. For CR-02 the whole suite was the regression test.
30. **Who does release testing?** Someone who did not build the version. The users then do acceptance testing, and nobody may invent that result.

## Chapter 9: evolution

31. **Which three kinds of maintenance did you show?** Enhancements in CR-01 and CR-09, a platform adaptation in CR-02, and a repair in CR-03. CR-08 removed features (`changes/CR-08.md`).
32. **What is impact analysis?** Finding what a change touches before it is made. Each change request has a table for it.
33. **Why upgrade when everything worked?** Django 5.1 gets no security repairs. A tool found known weaknesses in it, and 5.2 is a long-term version.
34. **What is an emergency repair?** An urgent fault is repaired first and reviewed fully afterwards. Without the review, quick repairs slowly spoil the code.
35. **What do you do with an old system of high value and low quality?** Replace or reengineer it. We assume that paper and Excel are such a system.

## Security

36. **What is stored instead of a password?** An Argon2 hash. It is slow and uses much memory, so guessing many passwords is expensive.
37. **Why 404 and not 403 for an outsider?** 403 would tell a stranger that the case exists. A member already knows that, so a wrong role gets 403.
38. **What is CSRF?** Another website makes the browser send a request with the user's cookie. A secret token that the other site cannot read stops it.
39. **What stops SQL injection?** Values are sent separately from the command. `docs/demos/` shows the weak form and the safe form.
40. **What stops cross-site scripting?** React shows text as text, and files are sent as downloads. A front end test puts an `<img>` tag into a note.
41. **How can a stranger use Google login against you?** The Google button is off in the screens now, but the rule is in the server. The attacker signs up first with the victim's email. When Google later proves the email, the unverified password is removed.
42. **Why three wrong passwords and not one?** One mistake is normal. The lock can also be misused to keep a person out, so a password reset still works. The Google button is switched off for now.

## The record

43. **Why must each entry hold the hash before it?** A changed entry no longer fits its own hash. If someone recalculates that hash, the next entry no longer fits, because it holds the old one. Without links, one entry could be changed alone.
44. **Why turn the entry into bytes in one fixed way?** A hash needs the same bytes every time. `canonical` sorts the keys and removes spaces, and the checker does the same.
45. **What does the database trigger do, and what does it not do?** It refuses to change or delete an entry. An owner of the database can remove it, so it is only the first defence.
46. **What does a checkpoint add, and what does it not protect?** A signature over the length and last hash of the chain, so an older part cannot be rebuilt without the key. Entries after the last checkpoint are not protected yet: a person who can write to the database could add a false one.
47. **Why is the fingerprint sent separately?** Someone could replace the signature and the key in the file together. They cannot change the paper in the lawyer's hand.
48. **What can your system not detect?** A lie that was typed at the start. Also, a person who controls the server can use the signing key.
49. **Why lock the case, and not only the handover?** Every entry belongs to the chain of the case. If two people added entry 5 at the same time, the chain would fork.
50. **Will a court accept your file?** We do not know. A court decides that, not a program. We say tamper-evident, because a change can be seen.

## Organizations and roles

51. **What is an organization for?** It keeps teams apart. A case belongs to one organization, and only its people can be added to it (`organizations/services.py`, `cases/services.py` `people_to_add`).
52. **Can a person be in two organizations?** No. `Membership` is one to one with the person, so the database itself refuses it.
53. **How do you know that one team cannot see another's cases?** A test tries it: `test_no_organization_sees_another_ones_people_or_cases` in `test_organizations.py`.
54. **What is the difference between an organization role and a case role?** The owner gives Case manager or Team member for the organization. It decides who may open cases. A case role, manager, investigator or forensic analyst, holds in one case only.
55. **How does a new person join?** By asking an organization, or by an invitation from its owner. The list of organizations shows names only.
56. **Who may register evidence, and who may write the report?** The manager and investigators register. Investigators and analysts write, and the manager reviews. The lists are in `cases/permissions.py`.

## Tasks, audit log and notifications

57. **Why are tasks not in the custody record?** Custody is about evidence and must never change. A task is a plan, and it changes often.
58. **Who can change a task?** The person who has it, or the case manager, and only in an open case (`tasks/services.py`).
59. **How is the audit log different from the custody record?** The log also holds logins and task changes. It is not a hash chain, so do not call it tamper-evident. No address changes or deletes an entry.
60. **Who writes and who reads the audit log?** Only `audit.services.record` writes it. Only a site administrator reads all of it, and a team member sees recent entries of their own cases on the dashboard.
61. **Where are notices made?** Only in `notifications.services.notify`. The email goes after the change is saved, and a failed email does not lose the notice.
62. **What stops a notice from leaking case content?** It holds names, numbers and titles, never note, report or evidence content.

## Screens and scope

63. **Where do the dashboard numbers come from?** From `cases/dashboard.py`, and only from the cases of the person who is logged in.
64. **How do long lists work?** They are DRF list views with `StandardPagination` and `django-filter` (`config/pagination.py`, `cases/filters.py`). An unknown filter value is refused.
65. **Why did you remove the file examination?** It was the work of tools such as Autopsy. It made the project large and hard to explain, and moved it away from managing cases, evidence, custody and reports.
