# Defence 1: the design

**Note, 2026-12-29.** This is the design as first defended. Since then:

- CR-08 removed the file examination that releases 1.2 to 1.5 had added. This talk never depended on it.
- CR-09 renamed the roles. The case manager now approves or returns reports, and Hina's part as reviewer is the manager's.
- CR-09 added organizations, tasks, an audit log and notifications, so there are now more than six apps.
- The project now runs Django 5.2 (CR-02).

## The five-minute explanation

**The problem (25 seconds).** A forensics team must be able to say who held each item at every moment. On paper or in Excel, someone can change a line later and nobody notices. An outsider can only trust the team's word. CaseTrace is a small web application that makes such a change visible.

**The story (50 seconds).** Sana opens a case for a stolen phone and adds her team. Ali registers the phone with a photo and becomes its first holder. He sends it to Bilal. Until Bilal accepts, Ali is still responsible. Bilal accepts, examines the phone, records his findings and writes a report. Hina returns the report once with a comment, then approves the new version. The final outcome of the phone is recorded, and Sana closes the case. She gives a lawyer a signed file, and the lawyer checks it on their own computer, without CaseTrace and without internet.

**The structure (50 seconds).** It is one Django application with React screens and a PostgreSQL database. The code has six apps: accounts, cases, evidence, custody, reports and export. The checker is a separate small program. A view checks permission and input, then calls a service. The rules of the system are in the service functions, so we know where to look for them. We chose one application because the new holder and the custody entry must be saved together or not at all. One database transaction does exactly that.

**The custody chain (75 seconds).** Each important event, such as registering an item or accepting a handover, becomes a numbered entry. Each entry has a hash of its own content, and that content includes the hash of the entry before it. So if one letter changes, the hash no longer matches, and we can name the first entry that does not fit. The database also refuses to change or delete entries. But a person who controls the database could remove that protection and rebuild the whole chain with new hashes. So when a report is approved, and again when the case closes, we sign a checkpoint. It holds the number of entries and the last hash. The signing key is kept outside the database. A chain rebuilt after a checkpoint no longer matches it. The exported file is signed too. The lead sends the key's fingerprint separately, for example by phone, so that nobody can replace the key without being noticed.

**Access (45 seconds).** A role belongs to one case, so Hina can be the reviewer here and the lead somewhere else. A person outside a case gets "404 not found", so they do not even learn that the case exists. Even an administrator cannot see a case without being added to it. Nobody can approve a report that they wrote. The server checks every rule on every request, because a hidden button protects nothing.

**The limits (25 seconds).** The system is tamper-evident. It does not stop every change. It shows whether a signed record is unchanged. It cannot show that a person typed the truth. Someone who controls the database could also delete the checkpoints, and only a copy kept elsewhere would show it. We say so openly.

**The process (30 seconds).** We design the strict rules first, because they are costly to change later. We build the rest in small stages, and each one adds a part that can be shown and tested. The screens are what we are least sure about, so five people will try a prototype before we build the back end.

## Fifteen likely questions

1. **Why do you call it tamper-evident?** It does not stop every change, but a change can be seen. No software can promise that a change is impossible.

2. **What does a hash show?** That the content is the same as when the hash was made. It does not show who made the content or whether it is true.

3. **Why link the entries together?** If entries were separate, someone could change one and recalculate only its hash. With links, every later entry would also have to change.

4. **Can a database administrator rebuild the whole chain?** Yes, but the part before a signed checkpoint would no longer match it, and the signing key is not in the database. They could also delete the checkpoints. Then only a copy kept elsewhere, such as an earlier export, would show the change.

5. **Why do you sign as well as hash?** Anyone can calculate a hash. Only someone with the private key can make the signature.

6. **Why send the fingerprint separately?** An attacker could replace both the signature and the public key in the file. The fingerprint, sent another way, shows that the key is really ours.

7. **Why does the holder not change at once?** The sender could then blame someone who never received the item. The receiver must agree first.

8. **What if the receiver clicks Accept twice?** The first click locks the case and accepts. The second waits, sees that the handover is no longer pending, and gets "already answered". Only one entry is made.

9. **Why 404 and not 403 for an outsider?** 403 would tell them that the case exists. A member with the wrong role gets 403, because they already know about the case.

10. **What happens if I first use a password and then Google with the same email?** Both reach one account. If the email was already verified, the password still works. If it was not, the password is removed, because a stranger may have set it.

11. **What is the difference between a user and a system requirement?** A user requirement tells a customer what is needed in simple words. A system requirement tells a developer exactly what the system shall do.

12. **Explain your include and extend.** Closing a case always includes checking the custody chain. Locking the login extends logging in, and happens only after three wrong passwords within 15 minutes.

13. **Why not waterfall?** Users would see the screens only at the end. We test a prototype first, when changes are still cheap.

14. **Why does a phone have no hash?** A hash is calculated from bytes. A phone is a physical object, and only a digital file, such as a copy of its memory, has bytes.

15. **Why did you begin with Django 5.1, which no longer gets security fixes?** It is the chosen version for 1.0, and we use only invented data. Upgrading to 5.2 in stage 8 is our real example of platform adaptation.
