# Diagrams

Each file holds one diagram and one sentence about it.

| File | Diagram | Shows |
|---|---|---|
| `01_context.md` | Context model | CaseTrace and the people and outside systems around it. |
| `02_use_case.md` | Use case diagram | What each actor can do, with one include and one extend. |
| `03_activity.md` | Activity diagram | The whole life of one case, from opening to the outsider's check. |
| `04_sequence_handover.md` | Sequence diagram: handover | How the holder changes only after the receiver accepts. |
| `05_sequence_login_lock.md` | Sequence diagram: login lock | How three wrong passwords within 15 minutes lock password login for one email. |
| `06_sequence_export.md` | Sequence diagram: export | How a case is closed, signed and then checked by an outsider. |
| `07_class.md` | Class diagram | The main classes, with generalization and aggregation. |
| `08_state_case.md` | State diagram: case | The states of a case and the events that change them. |
| `09_state_handover.md` | State diagram: handover | The states of one handover. The holder changes only on the way to Accepted. |
| `10_component.md` | Component diagram | The parts of the software and what each one uses. |
| `11_deployment.md` | Deployment diagram | Where each part runs in production. The demonstration copy runs on Railway. |
| `12_package.md` | Package diagram | Which service files call which. No path makes a circle. |
| `13_database.md` | Database diagram | The tables and how they are linked. All columns are in `02_DESIGN.md` section 9. |

The object, communication, composite structure, profile, timing and interaction overview diagrams are made only if the team asks for all 14 UML types.
