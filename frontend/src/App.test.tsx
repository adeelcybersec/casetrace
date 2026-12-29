import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, describe, expect, test, vi } from "vitest";
import { App } from "./App";
import { ToastProvider, useToast } from "./components/Toast";
import { ali, bilal, emptyDashboard, handover, hina, me, phone, phoneCase, refuse, report, serve } from "./test/server";
import type { DigitalFile } from "./types";

const user = userEvent.setup();
const AUTH = "/_allauth/browser/v1/auth";
const NOT_LOGGED_IN = refuse(401, "Please log in.");

const open = (address: string) =>
  render(
    <MemoryRouter initialEntries={[address]}>
      <App />
    </MemoryRouter>,
  );
const click = async (name: string | RegExp) => user.click(await screen.findByRole("button", { name }));

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("login", () => {
  test("a person who is not logged in sees the login screen", async () => {
    serve({ "GET /api/me": NOT_LOGGED_IN });
    open("/cases");
    expect(await screen.findByRole("heading", { name: "Log in" })).toBeTruthy();
  });

  async function logInWith(answer: object) {
    serve({ "GET /api/me": NOT_LOGGED_IN, [`POST ${AUTH}/login`]: answer });
    open("/login");
    await user.type(screen.getByLabelText("Email"), "ali@example.com");
    await user.type(screen.getByLabelText("Password"), "some-password");
    await click("Log in");
  }

  test("a refused login shows the server's sentence", async () => {
    const errors = [{ message: "Too many failed login attempts. Try again later.", param: "password" }];
    await logInWith({ status: 400, body: { errors } });
    await screen.findByText(/Too many failed login attempts/);
  });

  test("a lost connection is explained", async () => {
    serve({ "GET /api/me": NOT_LOGGED_IN });
    open("/login");
    await user.type(await screen.findByLabelText("Email"), "ali@example.com");
    await user.type(screen.getByLabelText("Password"), "some-password");
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("no network")));
    await click("Log in");
    await screen.findByText(/server cannot be reached/);
  });

  test("an unconfirmed email is explained", async () => {
    await logInWith({ status: 401, body: {} });
    await screen.findByText(/Confirm your email first/);
  });

  test("a password of 11 characters is refused and 12 is accepted", async () => {
    serve({ "GET /api/me": NOT_LOGGED_IN, [`POST ${AUTH}/signup`]: { status: 401, body: {} } });
    open("/signup");
    await user.type(screen.getByLabelText("Email"), "new@example.com");
    await user.type(screen.getByLabelText(/Password/), "12345678901");
    await click("Create account");
    await screen.findByText("Use at least 12 characters.");
    await user.type(screen.getByLabelText(/Password/), "2");
    await click("Create account");
    await screen.findByRole("heading", { name: "Check your email" });
  });

  test("a person without a name is asked for it", async () => {
    serve({ "GET /api/me": me({ ...ali, name: "" }) });
    open("/");
    await screen.findByRole("heading", { name: "What is your name?" });
  });
});

describe("handover", () => {
  test("accepting shows the custody entry number", async () => {
    serve({
      "GET /api/me": me(bilal),
      "GET /api/handovers": [handover],
      "POST /api/handovers/7/accept": { ...handover, state: "ACCEPTED", entry: 4 },
    });
    open("/handovers");
    await click("Yes, I received it");
    await screen.findByText(/saved as custody entry 4/);
  });

  test("a rejection needs a reason", async () => {
    serve({
      "GET /api/me": me(bilal),
      "GET /api/handovers": [handover],
      "POST /api/handovers/7/reject": (data: Record<string, unknown>) =>
        data.reason ? handover : refuse(400, "Please correct.", { reason: "Give a reason for the rejection." }),
    });
    open("/handovers");
    await click("No, reject");
    await click("Send rejection");
    await screen.findByText("Give a reason for the rejection.");
    await user.type(screen.getByLabelText("Why are you rejecting it?"), "The seal is broken");
    await click("Send rejection");
    await screen.findByText(/Ali still holds it/);
  });

  test("a rejection that comes too late is explained", async () => {
    serve({
      "GET /api/me": me(bilal),
      "GET /api/handovers": [handover],
      "POST /api/handovers/7/reject": refuse(409, "This handover was already answered."),
    });
    open("/handovers");
    await click("No, reject");
    await user.type(screen.getByLabelText("Why are you rejecting it?"), "The seal is broken");
    await click("Send rejection");
    await screen.findByText("This handover was already answered.");
  });

  test("only the holder sees the hand over button", async () => {
    const answers = { "GET /api/exhibits/e1": phone(), "GET /api/cases/1": phoneCase() };
    serve({ "GET /api/me": me(ali), ...answers });
    const holder = open("/exhibits/e1");
    await screen.findByRole("button", { name: "Hand over" });
    holder.unmount();
    serve({ "GET /api/me": me(bilal), ...answers });
    open("/exhibits/e1");
    await screen.findByText(/Ali, since/);
    expect(screen.queryByRole("button", { name: "Hand over" })).toBeNull();
  });
});

describe("report", () => {
  const answers = { "GET /api/cases/1": phoneCase({ my_role: "MANAGER" }), "GET /api/cases/1/exhibits": [phone()] };

  test("a case manager can return a report only with a comment", async () => {
    const comment = "Say what should be corrected.";
    serve({
      ...answers,
      "GET /api/me": me(hina),
      "GET /api/reports/3": report(),
      "POST /api/reports/3/return": refuse(400, "Please correct.", { comment }),
    });
    open("/reports/3/review");
    await click("Return with comments");
    await click("Return report");
    await screen.findByText(comment);
  });

  test("the author sees no approve button", async () => {
    serve({ ...answers, "GET /api/me": me(bilal), "GET /api/reports/3": report({ not_author: false }) });
    open("/reports/3/review");
    await screen.findByText("You wrote this report, so you cannot review it");
    expect(screen.queryByRole("button", { name: "Approve" })).toBeNull();
  });
});

describe("case", () => {
  const custody = { entries: [], valid: true, broken_at: null, changed_item: null };
  const answers = {
    "GET /api/me": me(ali),
    "GET /api/cases/1": phoneCase(),
    "GET /api/cases/1/exhibits": [phone()],
    "GET /api/cases/1/notes": [],
    "GET /api/cases/1/custody": custody,
    "GET /api/cases/1/tasks": [],
  };

  test("an outsider sees that the page does not exist", async () => {
    serve({ "GET /api/me": me(ali) });
    open("/cases/1");
    await screen.findByText("This page does not exist.");
  });

  const stored: DigitalFile = {
    id: "f1", number: "E01-F1", kind: "UPLOADED", name: "a.dd", size: 9, sha256: "a".repeat(64), tool: "", registered_by: "Ali", hash_checks: [],
  };
  test.each([
    ["registers the first item", [], "Register evidence"],
    ["writes the report when items are registered", [phone({ files: [stored] })], "Open the report"],
  ])("the next step of a new case: %s", async (_, exhibits, action) => {
    serve({
      "GET /api/me": me(ali), "GET /api/cases/1": phoneCase(), "GET /api/cases/1/exhibits": exhibits, "GET /api/cases/1/notes": [],
      "GET /api/cases/1/custody": { entries: [], valid: true, broken_at: null, changed_item: null },
      "GET /api/cases/1/tasks": [],
    });
    open("/cases/1");
    const step = (await screen.findByText("Next step:")).closest("div") as HTMLElement;
    within(step).getByRole("link", { name: action });
  });

  test("shows note text as text, not HTML", async () => {
    const text = "<img src=x onerror=alert(1)>";
    const note = { id: 1, text, exhibit_number: null, author: "Ali", created_at: "2026-12-01T10:20:00Z" };
    serve({ ...answers, "GET /api/cases/1/notes": [note] });
    open("/cases/1");
    const notes = await screen.findByRole("region", { name: "Notes and findings" });
    expect(within(notes).getByText(text)).toBeTruthy();
    expect(notes.querySelector("img")).toBeNull();
  });

  test("shows the full date and time zone of a custody entry", async () => {
    const entry = { sequence: 1, action: "CASE_OPENED", summary: "Case opened", actor: "Sana", entry_hash: "ab" };
    const entries = [{ ...entry, occurred_at: new Date().toISOString() }];
    serve({ ...answers, "GET /api/cases/1/custody": { ...custody, entries } });
    open("/cases/1");
    await screen.findByText(new RegExp(`${new Date().getFullYear()}, \\d\\d:\\d\\d (UTC|GMT)`));
  });

  test("names an item that does not match its entries", async () => {
    serve({ ...answers, "GET /api/cases/1/custody": { ...custody, valid: false, changed_item: "E01" } });
    open("/cases/1");
    await screen.findByText(/E01 does not match its entries/);
  });

  test("an error in the first step of a new item is shown there", async () => {
    const serial_number = "Use at most 200 characters.";
    serve({ ...answers, "POST /api/cases/1/exhibits": refuse(400, "Please correct.", { serial_number }) });
    open("/cases/1/register");
    for (const label of ["Make and model", "Serial number", "Received from"])
      await user.type(await screen.findByLabelText(label), "x");
    await click("Next");
    for (const label of ["Condition", "Seal number", "Storage place"]) await user.type(screen.getByLabelText(label), "x");
    await click("Next");
    await click("Save evidence");
    const message = await screen.findByText(serial_number);
    expect(message.closest("[hidden]")).toBeNull();
  });

  test("only the assignee or the manager can update a task", async () => {
    const task = { id: 7, case_id: 1, case_number: "CT-2026-0001", title: "Copy the phone", details: "", priority: "HIGH", deadline: "2027-01-15", status: "TO_DO", method: "", tool: "", created_at: "2026-12-01T10:00:00Z", done_at: null };
    const tasks = [{ ...task, assignee: ali }, { ...task, id: 8, title: "Read the log", assignee: hina }];
    const calls = serve({ ...answers, "GET /api/cases/1/tasks": tasks, "POST /api/tasks/7": {} });
    open("/cases/1");
    const table = await screen.findByRole("region", { name: "Tasks" });
    expect(within(table).getAllByRole("button", { name: "Update" })).toHaveLength(1);
    await click("Update");
    await user.selectOptions(screen.getByLabelText("Status"), "DONE");
    await click("Save");
    await vi.waitFor(() => expect(calls).toContain("POST /api/tasks/7"));
  });

  test("names the first wrong custody entry", async () => {
    serve({ ...answers, "GET /api/cases/1/custody": { ...custody, valid: false, broken_at: 2 } });
    open("/cases/1");
    await screen.findByText(/Entry 2 is the first that does not fit/);
  });
});

describe("organizations", () => {
  test("a person without an organization is sent to join one", async () => {
    serve({
      "GET /api/me": { ...me(ali), organization: null, org_role: null },
      "GET /api/organization": { organization: null, my_requests: [], invitations: [] },
      "GET /api/organizations": [{ id: 7, name: "North Lab" }],
    });
    open("/cases");
    await screen.findByRole("heading", { name: "Join your team" });
    expect(await screen.findByRole("button", { name: "Ask to join" })).toBeTruthy();
  });

  test("an invitation shows on the dashboard with accept and decline", async () => {
    const invitation = { id: 3, kind: "INVITE", role: "MANAGER", organization: "North Lab", name: "Ali", email: "ali@example.com", message: "", state: "PENDING", created_at: "2026-12-29T10:00:00Z" };
    serve({
      "GET /api/me": me(ali),
      "GET /api/dashboard": emptyDashboard(),
      "GET /api/organization": { organization: null, my_requests: [], invitations: [invitation] },
    });
    open("/");
    await screen.findByText(/invites you to join as Case manager/);
    expect(screen.getByRole("button", { name: "Accept" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Decline" })).toBeTruthy();
  });

  test("the email notifications switch is in the profile", async () => {
    serve({ "GET /api/me": me(ali), "GET /api/cases": { count: 0, page: 1, pages: 1, next: null, previous: null, results: [] } });
    open("/profile");
    const toggle = await screen.findByRole("switch", { name: "Email notifications" });
    expect(toggle.getAttribute("aria-checked")).toBe("true");
  });
});

describe("notifications", () => {
  test("the bell shows the unread count and opens the list", async () => {
    const notice = { id: 1, kind: "TASK_ASSIGNED", text: "Sana gave you a task in CT-2026-0001: Copy", link: "/cases/1", created_at: "2026-12-29T10:00:00Z", read: false };
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": emptyDashboard(), "GET /api/notifications": { unread: 1, results: [notice], count: 1, page: 1, pages: 1, next: null, previous: null } });
    open("/");
    await click("Notifications, 1 unread");
    const panel = screen.getByRole("dialog", { name: "Notifications" });
    expect(within(panel).getByText(notice.text, { exact: false })).toBeTruthy();
    expect(within(panel).getByRole("link", { name: "View all notifications" }).getAttribute("href")).toBe("/notifications");
  });

  test("the notifications page lets a person choose notices and mark them read", async () => {
    const notices = [1, 2].map((id) => ({ id, kind: "TASK_ASSIGNED", text: `Notice ${id}`, link: "", created_at: "2026-12-29T10:00:00Z", read: false }));
    serve({ "GET /api/me": me(ali), "GET /api/notifications": { unread: 2, results: notices, count: 41, page: 1, pages: 3, next: null, previous: null } });
    open("/notifications");
    await user.click(await screen.findByRole("checkbox", { name: "Choose: Notice 1" }));
    expect(screen.getByRole("button", { name: "Mark selected as read (1)" })).toBeTruthy();
    expect(screen.getByText("Page 1 of 3")).toBeTruthy();
  });

  test("more than five toasts stack, with how many are behind", async () => {
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": emptyDashboard() });
    function Many() {
      const toast = useToast();
      return <button type="button" onClick={() => [1, 2, 3, 4, 5, 6, 7].forEach((n) => toast(`Message ${n}`))}>Seven</button>;
    }
    render(
      <MemoryRouter>
        <ToastProvider>
          <Many />
        </ToastProvider>
      </MemoryRouter>,
    );
    await click("Seven");
    expect(screen.getByText("+2 more")).toBeTruthy();
    expect(screen.queryByText("Message 1")).toBeNull();
    expect(screen.getByText("Message 7")).toBeTruthy();
  });
});

describe("evidence list", () => {
  test("opens a row to show the details of the item", async () => {
    const item = { ...phone(), case_number: "CT-2026-0001", case_title: "Stolen phone", registered_at: "2026-12-01T10:00:00Z", file_count: 0 };
    serve({ "GET /api/me": me(ali), "GET /api/evidence": { ...{ count: 0, page: 1, pages: 1, next: null, previous: null, results: [] }, count: 1, results: [item] } });
    open("/evidence");
    const button = await screen.findByRole("button", { name: `Details of ${item.number}` });
    expect(screen.queryByText("Item details")).toBeNull();
    await userEvent.click(button);
    expect(screen.getByText("Item details")).toBeTruthy();
    expect(button.getAttribute("aria-expanded")).toBe("true");
  });
});

describe("dashboard", () => {
  test("shows the figures and the charts with their numbers", async () => {
    const data = emptyDashboard({ case_count: 3, by_state: { DRAFT: 0, OPEN: 2, IN_REVIEW: 1, APPROVED: 0, CLOSED: 0 }, cases_per_month: [1, 2], late_task_count: 1, open_task_count: 2 });
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": data });
    open("/");
    await screen.findByText(/Good (morning|afternoon|evening), Ali!/);
    expect(screen.getByRole("img", { name: "Cases by state: 3 in all" })).toBeTruthy();
    expect(screen.getByText("Cases: 3 in all")).toBeTruthy();
    expect(screen.getByText("1 past the deadline")).toBeTruthy();
  });

  test("pointing at a state in the ring shows its name and number in the middle", async () => {
    const data = emptyDashboard({ case_count: 3, by_state: { DRAFT: 0, OPEN: 2, IN_REVIEW: 1, APPROVED: 0, CLOSED: 0 } });
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": data });
    open("/");
    const ring = await screen.findByRole("img", { name: "Cases by state: 3 in all" });
    await userEvent.hover(screen.getByRole("button", { name: /In review/ }));
    expect(within(ring).getByText("In review")).toBeTruthy();
    expect(within(ring).getByText("33% of 3")).toBeTruthy();
  });

  test("an administrator sees the audit log in the menu, others do not", async () => {
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": emptyDashboard() });
    open("/");
    await screen.findByText(/You have no tasks now/);
    expect(screen.queryByRole("link", { name: "Audit log" })).toBeNull();
    cleanup();
    serve({ "GET /api/me": { ...me(ali), is_administrator: true }, "GET /api/dashboard": emptyDashboard() });
    open("/");
    await screen.findByRole("link", { name: "Audit log" });
  });
});

describe("loading, empty and error views", () => {
  const screens: [string, string, object, RegExp][] = [
    ["/", "GET /api/dashboard", emptyDashboard(), /You have no tasks now/],
    ["/audit", "GET /api/audit", { count: 0, page: 1, pages: 1, next: null, previous: null, results: [] }, /Nothing has been recorded yet/],
    ["/cases", "GET /api/cases", { count: 0, page: 1, pages: 1, next: null, previous: null, results: [] }, /do not belong to a case yet/],
    ["/handovers", "GET /api/handovers", [], /No item is waiting for you/],
    ["/users", "GET /api/users", [], /There are no accounts yet/],
  ];

  test.each(screens)("%s shows all three", async (address, request, nothing, empty) => {
    const failed = { status: 500, body: { message: "Something went wrong.", reference: "7F3A21" } };
    let answer: object = failed;
    serve({ "GET /api/me": me(ali), [request]: () => answer });
    open(address);
    await screen.findByText("Loading…");
    await screen.findByText(/7F3A21/);
    answer = nothing;
    await click("Try again");
    await screen.findByText(empty);
  });
});
