// The tasks of one case: a list, a form to give a task, and a form to move one.
import { useState } from "react";
import { addTask, updateTask } from "../api";
import { Button } from "../components/Button";
import { SelectField, TextArea, TextField } from "../components/Fields";
import { formatDate, PRIORITIES, TASK_STATUSES } from "../components/format";
import { text } from "../components/formText";
import { InlineForm } from "../components/InlineForm";
import { useMe } from "../components/Layout";
import { PriorityTag, Section, StatusTag } from "../components/Parts";
import { Table } from "../components/Table";
import type { CaseDetail, CaseTask, TaskStatus } from "../types";

type Close = (saved: boolean) => void;

function NewTaskForm({ detail, close }: { detail: CaseDetail; close: Close }) {
  const workers = detail.people.filter((one) => one.role !== "MANAGER");
  const save = (form: FormData) =>
    addTask(detail.id, {
      title: text(form, "title"),
      details: text(form, "details"),
      assignee: text(form, "assignee"),
      priority: text(form, "priority"),
      deadline: text(form, "deadline"),
    });
  return (
    <InlineForm title="Give a task" button="Save task" save={save} close={close}>
      {(fields) => (
        <>
          <TextField name="title" label="What must be done" error={fields.title} autoFocus />
          <SelectField name="assignee" label="Person" error={fields.assignee}>
            <option value="">Choose a person</option>
            {workers.map((one) => (
              <option key={one.id} value={one.id}>
                {one.name}
              </option>
            ))}
          </SelectField>
          <SelectField name="priority" label="Priority" defaultValue="MEDIUM">
            {Object.entries(PRIORITIES).map(([value, name]) => (
              <option key={value} value={value}>
                {name}
              </option>
            ))}
          </SelectField>
          <TextField name="deadline" label="Deadline" type="date" error={fields.deadline} />
          <TextArea name="details" label="Details" />
        </>
      )}
    </InlineForm>
  );
}

function UpdateTaskForm({ task, close }: { task: CaseTask; close: Close }) {
  const save = (form: FormData) => updateTask(task.id, text(form, "status") as TaskStatus, text(form, "method"), text(form, "tool"));
  return (
    <InlineForm title={`Update: ${task.title}`} button="Save" save={save} close={close}>
      {(fields) => (
        <>
          <SelectField name="status" label="Status" defaultValue={task.status} error={fields.status} autoFocus>
            {Object.entries(TASK_STATUSES).map(([value, name]) => (
              <option key={value} value={value}>
                {name}
              </option>
            ))}
          </SelectField>
          <TextField name="tool" label="Tool and version" defaultValue={task.tool} placeholder="For example, FTK Imager 4.7" error={fields.tool} />
          <TextArea name="method" label="Method used" defaultValue={task.method} error={fields.method} />
        </>
      )}
    </InlineForm>
  );
}

export function TaskSection({ detail, tasks, reload }: { detail: CaseDetail; tasks: CaseTask[]; reload: () => void }) {
  const me = useMe();
  const [form, setForm] = useState<"new" | number | null>(null);
  const isOpen = detail.state === "OPEN";
  const canPlan = isOpen && detail.my_role !== "ANALYST";
  const canMove = (task: CaseTask) => isOpen && (task.assignee.id === me.id || detail.my_role === "MANAGER");
  const close = (saved: boolean) => {
    setForm(null);
    if (saved) reload();
  };
  const editing = tasks.find((one) => one.id === form);
  return (
    <Section title="Tasks" action={canPlan && form === null && <Button look="plain" onClick={() => setForm("new")}>Give a task</Button>}>
      {form === "new" && <NewTaskForm detail={detail} close={close} />}
      {editing && <UpdateTaskForm task={editing} close={close} />}
      <Table
        label="Tasks"
        columns={[["CaseTask", 34], ["Person", 14], ["Priority", 12], ["Deadline", 14], ["Status", 14], ["", 12]]}
        rows={tasks.map((task) => ({
          key: task.id,
          cells: [
            <span>
              {task.title}
              {task.tool && <span className="block text-sm font-normal text-muted">{task.tool}</span>}
            </span>,
            task.assignee.name,
            <PriorityTag priority={task.priority} />,
            formatDate(task.deadline),
            <StatusTag>{TASK_STATUSES[task.status]}</StatusTag>,
            canMove(task) && form === null && (
              <Button look="plain" onClick={() => setForm(task.id)}>
                Update
              </Button>
            ),
          ],
        }))}
        empty="No task yet."
      />
    </Section>
  );
}
