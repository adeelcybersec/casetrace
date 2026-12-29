import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, expect, test, vi } from "vitest";
import { App } from "./App";
import { ali, emptyDashboard, me, phoneCase, serve } from "./test/server";

const user = userEvent.setup();

const open = (address: string) =>
  render(
    <MemoryRouter initialEntries={[address]}>
      <App />
    </MemoryRouter>,
  );

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the first column of the tasks table is called Task", async () => {
  const task = { id: 7, case_id: 1, case_number: "CT-2026-0001", title: "Copy the phone", details: "", assignee: ali, priority: "HIGH", deadline: "2027-01-15", status: "TO_DO", method: "", tool: "", created_at: "2026-12-01T10:00:00Z", done_at: null };
  serve({
    "GET /api/me": me(ali),
    "GET /api/cases/1": phoneCase(),
    "GET /api/cases/1/exhibits": [],
    "GET /api/cases/1/notes": [],
    "GET /api/cases/1/custody": { entries: [], valid: true, broken_at: null, changed_item: null },
    "GET /api/cases/1/tasks": [task],
  });
  open("/cases/1");
  const tasks = await screen.findByRole("region", { name: "Tasks" });
  expect(within(tasks).getAllByRole("columnheader")[0].textContent).toBe("Task");
});

test("the audit log shows the case number without a link", async () => {
  const entry = { id: 1, at: "2026-12-01T10:00:00Z", actor: "Sana", summary: "Case opened", case_id: 1, case_number: "CT-2026-0001" };
  serve({
    "GET /api/me": { ...me(ali), is_administrator: true },
    "GET /api/audit": { count: 1, page: 1, pages: 1, next: null, previous: null, results: [entry] },
  });
  open("/audit");
  await screen.findByText("CT-2026-0001");
  expect(screen.queryByRole("link", { name: "CT-2026-0001" })).toBeNull();
});

test("an administrator outside every organization is offered nothing to join or make", async () => {
  serve({
    "GET /api/me": { ...me(ali), is_administrator: true, organization: null, org_role: null },
    "GET /api/organization": { organization: null, my_requests: [], invitations: [] },
    "GET /api/organizations": [{ id: 7, name: "North Lab" }],
  });
  open("/organization");
  await screen.findByText(/stay outside every organization/);
  expect(screen.queryByRole("button", { name: "Make organization" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Ask to join" })).toBeNull();
  expect(screen.queryByRole("link", { name: "Organization" })).toBeNull();
});

test("the menu button opens the menu and choosing a page closes it", async () => {
  serve({ "GET /api/me": me(ali), "GET /api/dashboard": emptyDashboard() });
  open("/");
  const button = await screen.findByRole("button", { name: "Menu" });
  expect(button.getAttribute("aria-expanded")).toBe("false");
  await user.click(button);
  expect(button.getAttribute("aria-expanded")).toBe("true");
  await user.click(screen.getByRole("link", { name: "Profile" }));
  expect(button.getAttribute("aria-expanded")).toBe("false");
});
