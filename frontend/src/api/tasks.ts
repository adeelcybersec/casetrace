import type { CaseTask, TaskStatus } from "../types";
import { get, post } from "./http";

const done = () => undefined;

export const getTasks = (caseId: number) => get<CaseTask[]>(`cases/${caseId}/tasks`);

export interface NewTask {
  title: string;
  details: string;
  assignee: string;
  priority: string;
  deadline: string;
}
export const addTask = (caseId: number, task: NewTask) => post(`cases/${caseId}/tasks`, task).then(done);

export const updateTask = (taskId: number, status: TaskStatus, method: string, tool: string) =>
  post(`tasks/${taskId}`, { status, method, tool }).then(done);
