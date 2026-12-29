# Course map

**Marks:** *Used* means it is part of the project's work. *Compared* means we explain it but did not choose it. *Team* means the team must do it themselves.

**Stage** is when it happens. The stages are built, but stage 2 still needs its test with people, and the *Team* rows still wait for the team. `PROGRESS.md` shows what is done. File names without a folder are in `docs/`.

## Chapter 2: software processes

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| Four process activities | Used | 1–8 | `00_PROJECT_PLAN.md` §6 | Specification, development, validation and evolution are in every process. Stage 1 is mostly specification, stages 2–7 mix development and validation, and stage 8 is evolution. |
| Products, roles, pre- and postconditions | Used | 1 | `01_SRS.md` §5 | A process description names what is made, who makes it, and what is true before and after. Our structured descriptions show the conditions, and the plan lists the roles and stages. |
| Plan-driven and agile | Used | 1 | `00_PROJECT_PLAN.md` §5 | Plan-driven work fixes the plan first, and agile work changes it as we learn. We design the custody rules first and build the rest in sprints. |
| Waterfall | Compared | 1 | `00_PROJECT_PLAN.md` §5 | Each phase ends before the next begins. We did not choose it because users would see the screens too late. |
| Formal development | Compared | 1 | `01_SRS.md` §4.4 | A program is proved from a mathematical model. We write only the handover rule in mathematics, because proving everything costs too much. |
| Incremental development | Used | 2–7 | `00_PROJECT_PLAN.md` §6 | The system grows in working parts. Each stage adds one part that can be shown and tested. |
| Integration and configuration | Compared | 1 | `00_PROJECT_PLAN.md` §5 | A system is built mainly by joining existing products. We reuse packages such as allauth, but no ready product has our handover rule. |
| RUP | Compared | 1 | `00_PROJECT_PLAN.md` §5 | RUP has four phases, with several kinds of work in each. We borrow its early focus on architecture but not its size. |
| Spiral | Compared | 1 | `00_PROJECT_PLAN.md` §5, §8 | Each loop begins with the greatest risk. We keep a risk table but do not run formal loops. |
| Development tools | Used | 3 | `.github/workflows/ci.yml` | Tools do repeated work, such as formatting, testing and building. We use Git, black, pytest and GitHub Actions. |
| Feasibility study | Used | 1 | `00_PROJECT_PLAN.md` §4 | It asks early whether the project is worth doing and possible. Ours covers value, skill, time, cost, connections and law. |
| Elicitation | Team | 2 | `00_PROJECT_PLAN.md` §1 | Elicitation means learning needs from real people. We must interview someone, because the problem is only assumed so far. |
| Requirements specification | Used | 1 | `01_SRS.md` §1–2 | Needs are written so that customers and developers understand them. We write user and system requirements separately. |
| Requirements validation | Team | 1–2 | `01_SRS.md` | It checks that these are the requirements the customer wants. The team's approval and the prototype test do this. |
| Design inputs, activities and outputs | Used | 1 | `02_DESIGN.md` | Requirements go in, and design documents come out. The activities between are architecture, interface, component and database design, and each has its own section. |
| Implementation, testing and debugging | Used | 3–7 | `PROGRESS.md` | Testing finds that something is wrong, and debugging finds where and fixes it. Every story includes both. |
| Verification and validation | Used | 2–7 | `06_TEST_REPORT.md` | Verification asks if we built it right, and validation asks if we built the right thing. Tests do the first and the prototype test does the second. |
| Component, system and customer testing | Used | 3–7 | `06_TEST_REPORT.md` | Parts are tested first, then the whole, then the customer tries it. The customer part must be done by the team with real people. |
| V-model | Compared | 1 | `01_SRS.md` §8 | Each design level has a matching test level planned at the same time. Our traceability table plans tests early, but we do not follow the full model. |
| Beta testing | Team | 7 | `06_TEST_REPORT.md` | Real users try the software before its final release. The team must find such users and write down what they say. |
| Evolution | Used | 8 | `BACKLOG.md` | Software keeps changing after release. Stage 8 makes three changes to show this. |
| Rework, change anticipation and change tolerance | Used | 2, 8 | `00_PROJECT_PLAN.md` §5 | Rework is repeating finished work after a change; anticipation finds changes early, and tolerance makes them cheap. The prototype helps with anticipation, and small stages help with tolerance. |
| Prototyping | Used | 2 | `PROTOTYPE_TEST.md` | An early version answers questions about the screens. Ours uses sample data and is to be tested by five people. |
| Incremental delivery | Compared | 7 | `00_PROJECT_PLAN.md` §6 | Each increment is given to users to use for real. We build in increments but plan only one release, 1.0, before the changes in stage 8. |
| Refactoring | Used | 3–8 | `DECISIONS.md` | The structure is improved without changing behaviour. Tests that still pass give us confidence that nothing broke. |
| Improvement cycle and metrics | Team | 3 onward | `templates/` | We measure, study and then change our process. The team must record its own speed and faults, and none may be invented. |
| Five maturity levels | Compared | 1 | `COURSE_MAP.md` | The levels are initial, managed, defined, quantitatively managed and optimising. A student team with a written process is at most near *managed*, because it has little measured history. |

## Chapter 3: agile development

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| Plan-based and agile development | Used | 1 | `00_PROJECT_PLAN.md` §5 | In plan-based work the outputs of each stage are fixed, and in agile work they are agreed as we go. We mix them for the reasons given in the plan. |
| Agile principles | Used | 2–7 | `00_PROJECT_PLAN.md` §5 | They are customer involvement, incremental delivery, people over process, accepting change and simplicity. Simplicity is our strongest one, and customer involvement is the weakest until the team finds real users. |
| XP release cycle | Used | 3–7 | `BACKLOG.md` | Choose stories, split them into tasks, plan, build, release and evaluate. Each stage follows this cycle, except that the release comes in stage 7. |
| Stories, tasks and estimates | Used | 1 | `BACKLOG.md` | A story says who wants what and why, tasks are the steps to build it, and points compare its size. The team should check our first estimates together. |
| Test-first | Used | 3–7 | `backend/tests/` | A failing test is written before the code. It makes us decide the expected result first. |
| Pair programming | Team | 3–7 | `AI_USE.md` | Two people work at one computer and change places. Working with an AI is not the same, so the team must do this together. |
| Continuous integration | Used | 3 | `.github/workflows/ci.yml` | Every change is built and tested automatically. Mistakes are found while the change is still small. |
| Tool support | Used | 1 | `PROGRESS.md` | Agile teams use tools to share the backlog and progress. We use Markdown files in Git because they are simple. |
| Scrum roles | Team | 2 onward | `00_PROJECT_PLAN.md` §7 | The product owner orders the work, the Scrum master protects the process and the developers build. The team must fill in the names. |
| Product and sprint backlogs | Used | 1 | `BACKLOG.md` | The product backlog holds all work in order, and the sprint backlog holds the work for one sprint. The stories under one stage heading are the sprint backlog for that stage. |
| Sprint planning | Team | 2 onward | `00_PROJECT_PLAN.md` §6 | The team chooses what it can finish in the sprint. A first plan is written, but the team must agree on it. |
| Daily scrum | Team | 2 onward | `templates/` | A short daily meeting shares progress and problems. We must hold it ourselves and never invent its notes. |
| Shippable increment | Used | 3–7 | `PROGRESS.md` | Each sprint ends with software that could be used. Ours must pass every check in section 13 of the build specification. |
| Sprint review and retrospective | Team | 2 onward | `templates/` | The review looks at the product, and the retrospective looks at how we worked. The forms stay empty until the team fills them in. |
| Distributed Scrum | Compared | 1 | `COURSE_MAP.md` | Teams in different places need shared tools, overlapping hours and good contact. We are one small team, so we need only the shared repository. |
| System, team and organisation factors | Compared | 1 | `00_PROJECT_PLAN.md` §5 | Size, safety, skill, distance and culture decide how agile a project can be. Our system is small, but its strict rules call for some design first. |

## Chapter 4: requirements

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| User requirements | Used | 1 | `01_SRS.md` §1 | Short sentences tell customers what the system does for them. They never say how it is built. |
| System requirements | Used | 1 | `01_SRS.md` §2 | Exact sentences with "shall" tell developers what to build. Each names the user requirement it comes from. |
| Service and constraint requirements | Used | 1 | `01_SRS.md` §1–2 | A service is something the system provides, and a constraint sets a limit or a rule. Handover is a service, and answering within 3 seconds is a constraint. |
| Requirement, specification and design | Used | 1 | `01_SRS.md` §3 | One rule is written for a customer, a developer and a programmer. The three levels show what is needed, exactly what must happen, and how we build it. |
| Four notations | Used | 1 | `01_SRS.md` §4 | The handover rule is written in natural language, structured language, a diagram and mathematics. More exact notations are harder for customers to read. |
| Structured descriptions | Used | 1 | `01_SRS.md` §5 | A fixed form makes sure nothing is left out. We fill it for the six main functions. |
| Use cases, actors and boundary | Used | 1 | `01_SRS.md` §6 | Actors are outside the boundary and use cases are inside it. Include always happens, and extend happens only under a condition. |
| User stories | Used | 1 | `BACKLOG.md` | A story is a small piece of value for one kind of user. Its acceptance conditions become tests. |
| Traceability | Used | 1 onward | `01_SRS.md` §8 | Each requirement is linked to a story, code and a test. It shows what a change affects and what is not tested. |

## Chapter 5: system models

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| External view | Used | 1 | `diagrams/01_context.md` | It shows the system among the people and systems around it. It settles what we build and what we only connect to. |
| Interaction view | Used | 1 | `diagrams/04_sequence_handover.md` | It shows messages between people and parts in order of time. Use case and sequence diagrams belong to it. |
| Structural view | Used | 1 | `diagrams/07_class.md` | It shows the parts and how they are linked. Class, component and package diagrams belong to it. |
| Behavioural view | Used | 1 | `diagrams/08_state_case.md` | It shows how the system reacts to events. State and activity diagrams belong to it. |
| Class parts and multiplicity | Used | 1 | `diagrams/07_class.md` | A class has a name, attributes and operations, and numbers show how many objects are linked. Our rules are in service functions, so we show attributes only. |
| Events and states | Used | 1 | `diagrams/09_state_handover.md` | An event moves a thing from one state to another. Accepting moves a handover from Pending to Accepted. |
| Generalization | Used | 1 | `diagrams/07_class.md` | Shared parts are put in a general class. An exhibit and a digital file are both kinds of evidence item. |
| Aggregation | Used | 1 | `diagrams/07_class.md` | It shows that a whole is made of parts. A case has evidence items. |
| Model-driven architecture (CIM, PIM, PSM) | Compared | 1 | `01_SRS.md`, `02_DESIGN.md` | Code is generated from a model of the business (CIM), a model without technology (PIM) and a model with technology (PSM). Our SRS, class diagram and table list are close to these three, but we write the code by hand. |
| 14 UML types | Compared | 1 | `diagrams/README.md` | UML has seven structural and seven behavioural diagram types. We draw the useful ones, and draw six others only if the team asks. |

## Chapter 8: testing

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| Showing requirements are met, and finding bugs | Used | 3–7 | `01_SRS.md` §8 | Validation tests show that a requirement works, and defect tests try to break it. The story test is the first kind, and the attack tests are the second. |
| Inputs that cause wrong behaviour, outputs that reveal it | Used | 4 | `06_TEST_REPORT.md` | Only some inputs cause a failure, and only some outputs show it. A 0-byte file could be such an input, and a saved empty file would reveal the fault. |
| Inspections | Used | 9 | `REVIEW.md` | People read code or documents without running them. Stage 9 inspects the whole project. |
| Test case, data, result and report | Used | 3–7 | `06_TEST_REPORT.md` | A test case has input data and an expected result, and the report compares it with the actual one. We fill the report only from real runs. |
| Development testing | Used | 3–7 | `backend/tests/` | The developers test while they build. Every story brings its own tests. |
| Release testing | Used | 7 | `06_TEST_REPORT.md` | A complete version is tested before users get it. It should be done by someone who did not build it, so the team shares this work. |
| User testing | Team | 2, 7 | `06_TEST_REPORT.md` | Real users try the system in their own way. The team must run these tests and record the results. |
| Unit testing | Used | 3–7 | `backend/tests/` | One function or class is tested alone. An example is a test of `canonical`, which turns an entry into bytes. |
| Component testing | Used | 3–7 | `backend/tests/` | Several units are tested together through their interface. An example is accepting a handover through the API. |
| System testing | Used | 7 | `backend/tests/test_story.py` | The whole system is tested together. One test runs the stolen phone story and then the checker. |
| Setup, call and assertion | Used | 3–7 | `backend/tests/` | A test prepares data, calls the code and compares the result. Our tests keep these three parts in order. |
| Partition testing | Used | 3–4 | `06_TEST_REPORT.md` | Inputs that should behave the same are put in one group, and each group is tested. File sizes have three groups: empty, allowed and too large. |
| Boundary testing | Used | 3–4 | `06_TEST_REPORT.md` | Mistakes are common at the edges of groups. We test the limit and the limit plus 1 byte. |
| Guideline-based testing | Used | 5 | `06_TEST_REPORT.md` | Experience tells us which inputs often fail. We test empty, too long and wrong-type input, and a double click on Accept. |
| Requirements-based testing | Used | 3–7 | `01_SRS.md` §8 | Each requirement has at least one check. The traceability table shows them. |
| Scenario-based testing | Used | 7 | `backend/tests/test_story.py` | A realistic story is used as a test. It finds problems between features that small tests miss. |
| Acceptance testing | Team | 7 | `06_TEST_REPORT.md` | The customer decides whether to accept the system. Nobody may invent this decision. |

## Chapter 9: software evolution

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| Development and evolution spiral | Used | 8 | `BACKLOG.md` | Specification, building, testing and use repeat for each release. Release 1.0 is the first turn, and 2.0, with CR-09, is the latest. |
| Development, evolution, servicing and retirement | Compared | 8 | `COURSE_MAP.md` | After development, new features are added in evolution, only needed fixes are made in servicing, and in retirement the software is still used but no longer changed. CaseTrace is in development now and reaches evolution in stage 8. |
| Change identification | Used | 8 | `changes/CR-01.md` | Change ideas come from users, faults and new platforms. Each becomes a written change request. CR-08 shows that a change can also remove features. |
| Impact analysis | Used | 8 | `changes/CR-01.md` | It finds what a change touches before we begin. The traceability table and package diagram help. |
| Release planning | Used | 8 | `BACKLOG.md` | It decides which changes go in which release. CR-01 is in 1.1, CR-08 in 1.6 and CR-09 in 2.0. Imports are still not planned in detail. |
| Emergency repair | Used | 8 | `changes/CR-03.md` | An urgent fault is fixed first and fully reviewed afterwards. We practise this on a branch, and the fault we add there is never merged. |
| Six legacy system elements | Compared | 8 | `LEGACY_SYSTEM.md` | They are hardware, support software, application software, data, business processes, and policies and rules. We describe the old paper and Excel system with them, as an assumption. |
| Business value and quality | Compared | 8 | `LEGACY_SYSTEM.md` | A legacy system is judged by its value and its quality. High value with low quality, as we assume here, suggests replacing or reengineering it. |
| Fault repair | Used | 8 | `changes/CR-03.md` | Repair makes the software do what it already should. CR-03 repairs an access fault that we add on purpose. |
| Platform adaptation | Used | 8 | `changes/CR-02.md` | The software is changed to suit a new platform. CR-02 moves from Django 5.1 to 5.2. |
| Enhancement | Used | 8 | `changes/CR-01.md` | A new feature is added. CR-01 shows a receiver that a handover is late after 24 hours, and CR-09 adds organizations, tasks, an audit log and notifications. |
| Maintenance effort | Team | 8 | `changes/` | Changes after release usually cost more than changes during development. The team must record the real time each change took. |
| Reengineering and its cost | Compared | 8 | `LEGACY_SYSTEM.md` | An old system is rebuilt to be easier to change, without new features. The cost depends on its quality, tools, data and skilled people. |

## Assignment 4: secure coding

| Topic | Mark | Stage | File to open | Explanation |
|---|---|---|---|---|
| Defensive programming | Used | 3–7 | `05_SECURITY.md` §6 | Code expects wrong input and wrong states. The server checks everything even when the screen has already checked it. |
| Assertions and exceptions | Used | 3–7 | `backend/config/errors.py` | Exceptions handle user mistakes, and assertions state what must be true in tests. Python can switch assertions off, so they never protect the application. |
| Safe logging | Used | 3 | `backend/config/settings.py` | Logs help us find faults but may leak secrets. We log IDs and reference numbers only. |
| CWE | Used | 1 | `05_SECURITY.md` §7 | CWE is a shared list of kinds of weakness. We list six and plan a check for each. |
| PEP 8 | Used | 3 | `backend/.flake8` | PEP 8 is the style guide for Python. One style makes code easier to read and review. |
| black, flake8 and pre-commit | Used | 3 | `.pre-commit-config.yaml` | black formats, flake8 finds style problems and simple mistakes, and pre-commit runs them before each commit. CI runs them again, in case someone skipped them. |
| Bandit and SAST | Used | 3 | `.github/workflows/ci.yml` | SAST tools look for weaknesses by reading code without running it. Bandit knows common Python problems, and Semgrep also checks our own custody rule. |
| Secure review checklist | Used | 3 | `templates/` | A list makes sure a reviewer does not forget a check. Each pull request uses it. |
| Type hints, docstrings and named constants | Used | 3–7 | `backend/custody/services.py` | They explain code to readers and tools. `GENESIS` is clearer than a line of 64 zeros in the middle of a function. |
