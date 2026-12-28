# Fifty viva questions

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
27. **What does 99% coverage mean?** That tests ran 99% of the lines. It does not mean that every result was checked.
28. **What is the access table test?** It calls every address with every role and compares the code. It also fails when a new address is missing from the table.
29. **What is a regression test?** An old test that is run again after a change. For CR-02 the whole suite was the regression test.
30. **Who does release testing?** Someone who did not build the version. The users then do acceptance testing, and nobody may invent that result.

## Chapter 9: evolution

31. **Which three kinds of maintenance did you show?** An enhancement in CR-01, a platform adaptation in CR-02, and a repair in CR-03.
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
41. **How can a stranger use Google login against you?** By signing up first with the victim's email. When Google later proves the email, the unverified password is removed.
42. **Why three wrong passwords and not one?** One mistake is normal. The lock can also be misused to keep a person out, so Google login and a password reset still work.

## The record

43. **Why must each entry hold the hash before it?** A changed entry no longer fits its own hash. If someone recalculates that hash, the next entry no longer fits, because it holds the old one. Without links, one entry could be changed alone.
44. **Why turn the entry into bytes in one fixed way?** A hash needs the same bytes every time. `canonical` sorts the keys and removes spaces, and the checker does the same.
45. **What does the database trigger do, and what does it not do?** It refuses to change or delete an entry. An owner of the database can remove it, so it is only the first defence.
46. **What does a checkpoint add, and what does it not protect?** A signature over the length and last hash of the chain, so an older part cannot be rebuilt without the key. Entries after the last checkpoint are not protected yet: a person who can write to the database could add a false one.
47. **Why is the fingerprint sent separately?** Someone could replace the signature and the key in the file together. They cannot change the paper in the lawyer's hand.
48. **What can your system not detect?** A lie that was typed at the start. Also, a person who controls the server can use the signing key.
49. **Why lock the case, and not only the handover?** Every entry belongs to the chain of the case. If two people added entry 5 at the same time, the chain would fork.
50. **Will a court accept your file?** We do not know. A court decides that, not a program. We say tamper-evident, because a change can be seen.

## The examination

51. **How can a deleted file come back?** Deleting usually removes only the entry in the list of files. The content stays until the disk uses the space again. The Sleuth Kit reads the old entry and the content.
52. **How do you find a program that is named `holiday.jpg`?** Each kind of file starts with known bytes. A Windows program starts with `MZ`, a JPEG picture with `FF D8 FF`. We compare the start with the ending of the name.
53. **What is YARA?** A format for rules that describe text or bytes in suspicious files. Our three rules are in `rules.yar`. A match is only a hint.
54. **Why is the examiner a separate program?** A suspect's file may attack the program that reads it. The examiner gets no password or key in its settings, and is stopped after 200 seconds. It is not a full sandbox.
55. **How do you know that the examination did not change the evidence?** We copy the file, compare the hash of the copy with the first custody entry, and examine only the copy.
56. **Did you write the disk reader yourselves?** No. The Sleuth Kit reads the disk. Our part is the safe start, the alerts, the custody entries and the check that a result was not changed.

## The open-source tools and the findings

57. **What did you make, and what did others make?** Others made The Sleuth Kit, YARA, Hayabusa and olevba. We start them safely, turn their output into one form, and join it with custody, a timeline and links between cases. We also wrote the readers for emails and browser histories.
58. **What is Sigma?** A common format for rules that find attacks in logs. Hayabusa compares each event with its rules. One rule says, for example, that a user was added to the local administrators.
59. **How do you see that an email is phishing?** We compare the sender with the answer address, the shown name and the real links. We also read the SPF, DKIM and DMARC results and look for attachments that can run. These are signs, not proof.
60. **Why is a second case shown beside an address?** The same address was found there too, so the cases may be connected. We compare only cases of which you are a member.
61. **What happens if Hayabusa fails?** The page says that it could not read the log, and our own summary of the log stays.
62. **What if a suspect builds a file that breaks your reader?** The error stays with that file, and the page says that it could not be read. There are limits for time, memory and events, and only two examinations run at once.
63. **Why not use Autopsy?** Autopsy examines much more. But custody, handovers, review and a signed export are not its purpose. CaseTrace joins a small examination with that record.
64. **Why can a person check a file without a case?** First they must know whether the file matters. Nothing is saved, so the result is not evidence and the custody record stays clean.
65. **Why is the file examined again when it is saved?** The custody record may hold only a result of the stored copy, whose hash we have checked. The browser could send a false result.
