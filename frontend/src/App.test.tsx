import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, describe, expect, test, vi } from "vitest";
import { App } from "./App";
import { ali, bilal, handover, hina, me, phone, phoneCase, refuse, report, serve } from "./test/server";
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
  const answers = { "GET /api/cases/1": phoneCase({ my_role: "REVIEWER" }), "GET /api/cases/1/exhibits": [phone()] };

  test("a reviewer can return a report only with a comment", async () => {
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
  };

  test("an outsider sees that the page does not exist", async () => {
    serve({ "GET /api/me": me(ali) });
    open("/cases/1");
    await screen.findByText("This page does not exist.");
  });

  const stored: DigitalFile = {
    id: "f1", number: "E01-F1", kind: "UPLOADED", name: "a.dd", size: 9, sha256: "a".repeat(64), tool: "", registered_by: "Ali", hash_checks: [], examination: null,
  };
  test.each([
    ["registers the first item", [], "Register evidence"],
    ["checks a file", [phone()], "Check a file"],
    ["examines the item that has a file", [phone(), phone({ id: "e2", files: [stored] })], "Open the item"],
    ["writes the report when all files are outside", [phone({ files: [{ ...stored, kind: "OUTSIDE" }] })], "Open the report"],
  ])("the next step of a new case: %s", async (_, exhibits, action) => {
    serve({
      "GET /api/me": me(ali), "GET /api/cases/1": phoneCase(), "GET /api/cases/1/exhibits": exhibits, "GET /api/cases/1/notes": [],
      "GET /api/cases/1/custody": { entries: [], valid: true, broken_at: null, changed_item: null },
    });
    open("/cases/1");
    const step = (await screen.findByText("Next step:")).closest("div") as HTMLElement;
    const link = within(step).getByRole("link", { name: action });
    if (action === "Open the item") expect(link.getAttribute("href")).toBe("/exhibits/e2");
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

  test("names the first wrong custody entry", async () => {
    serve({ ...answers, "GET /api/cases/1/custody": { ...custody, valid: false, broken_at: 2 } });
    open("/cases/1");
    await screen.findByText(/Entry 2 is the first that does not fit/);
  });
});

describe("start page", () => {
  const item = { id: "e1", name: "CT-2026-0001 / E01 Laptop" };
  const line = { id: "f1", name: "laptop.dd", number: "E01-F1", exhibit_id: "e1", case_id: 1, case_number: "CT-2026-0001", examined: true, can_examine: true, alert_count: 7, deleted: 1 };
  const nothing = { items: [], cases: [], files: [] };
  const free = { tasks: [], open_cases: [] };
  const event = (time: string, text: string) => ({ time, text });
  const mail = {
    file_name: "mail.eml",
    file_sha256: "d".repeat(64),
    tools: "Email examiner",
    disk_image: false,
    complete: true,
    alerts: ["mail.eml: The sender is false"],
    alert_count: 1,
    files: [
      {
        path: "mail.eml", size: 60, deleted: false, created: "", modified: "", sha256: "d".repeat(64), kind: "", disguised: false, photo: {}, rules: [], note: "",
        report: { title: "Email", facts: [], alerts: [], events: [event("2026-11-28T10:00:00+00:00", "Opened later"), event("2026-11-28T09:00:00+00:00", "Sent first")] },
      },
    ],
  };
  const choose = async (size = 4) => {
    const file = new File(["mail"], "mail.eml");
    if (size > 4) Object.defineProperty(file, "size", { value: size });
    await user.upload(await screen.findByLabelText(/Choose a file/), file);
  };

  test("a new person without a case can check a file and learns what to do next", async () => {
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": nothing, "POST /api/quick-checks": mail });
    open("/");
    await choose();
    await screen.findByText(/The sender is false/);
    await screen.findByText(/Ask a case lead to add you to a case/);
    const events = screen.getAllByRole("row").filter((row) => /2026/.test(row.textContent ?? ""));
    expect(events[0].textContent).toContain("Sent first");
    expect(screen.queryByRole("button", { name: "Save as evidence" })).toBeNull();
    await click("Check another file");
    await screen.findByRole("heading", { name: "What do you want to check?" });
  });

  test("a sample is loaded and checked with one click", async () => {
    const calls = serve({
      "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": nothing,
      "GET /api/samples/phishing.eml": {}, "POST /api/quick-checks": mail,
    });
    open("/");
    await click(/Try a sample.*Suspicious email/);
    await screen.findByRole("heading", { name: "Result of the check" });
    expect(calls).toContain("GET /api/samples/phishing.eml");
  });

  test("the checked file waits while a person opens another page, and can then be saved", async () => {
    let places: object = { ...nothing, cases: [{ id: 1, name: "CT-2026-0001 Stolen phone" }] };
    const calls = serve({
      "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": () => places, "POST /api/quick-checks": mail,
      "GET /api/cases/1": phoneCase(), "GET /api/cases": [], "POST /api/exhibits/e1/files": { id: "f1" }, "POST /api/files/f1/examination": {},
    });
    open("/");
    await choose();
    await user.click(await screen.findByRole("link", { name: /Register an item in CT-2026-0001/ }));
    await screen.findByRole("heading", { name: "Register evidence" });
    places = { ...nothing, items: [item] };
    await user.click(screen.getByRole("link", { name: "Save it as evidence" }));
    await click("Save as evidence");
    await vi.waitFor(() => expect(calls).toContain("POST /api/files/f1/examination"));
    await user.click(screen.getByRole("link", { name: "Cases" }));
    expect(screen.queryByText(/not saved yet/)).toBeNull();
  });

  test("a refused save keeps the checked file", async () => {
    serve({
      "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": { ...nothing, items: [item] }, "POST /api/quick-checks": mail,
      "POST /api/exhibits/e1/files": refuse(409, "This is not possible in the present state of the case."),
    });
    open("/");
    await choose();
    await click("Save as evidence");
    await screen.findByText(/not possible in the present state/);
    expect(screen.getByRole("heading", { name: "Result of the check" })).toBeTruthy();
  });

  test("a saved file whose examination fails cannot be saved a second time", async () => {
    const calls = serve({
      "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": { ...nothing, items: [item] }, "POST /api/quick-checks": mail,
      "POST /api/exhibits/e1/files": { id: "f1" }, "POST /api/files/f1/examination": refuse(409, "Other examinations are running."), "GET /api/exhibits/e1": phone(),
    });
    open("/");
    await choose();
    await click("Save as evidence");
    await screen.findByText(/The file was saved, but not examined at that time: Other examinations are running/);
    expect(screen.queryByText(/not saved yet/)).toBeNull();
    await user.click(screen.getByRole("link", { name: "Check a file" }));
    await screen.findByRole("heading", { name: "What do you want to check?" });
    expect(calls.filter((call) => call === "POST /api/exhibits/e1/files")).toHaveLength(1);
  });

  test("while a file is being saved, no page offers to save it again", async () => {
    serve({
      "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": { ...nothing, items: [item] }, "POST /api/quick-checks": mail, "GET /api/cases": [],
      "POST /api/exhibits/e1/files": () => new Promise(() => undefined),
    });
    open("/");
    await choose();
    await click("Save as evidence");
    await user.click(screen.getByRole("link", { name: "Cases" }));
    await screen.findByText(/is being saved and examined/);
    await user.click(screen.getByRole("link", { name: "Check a file" }));
    const button = await screen.findByRole("button", { name: /Saving and examining/ });
    expect((button as HTMLButtonElement).disabled).toBe(true);
  });

  test("a file that could not be read is never called clean", async () => {
    const unread = { ...mail, alerts: [], alert_count: 0, files: [{ ...mail.files[0], report: null, note: "Too large to read" }] };
    serve({ "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": nothing, "POST /api/quick-checks": unread });
    open("/");
    await choose();
    await screen.findByText(/No alert in the parts that could be read/);
    expect(screen.queryByText(/found nothing suspicious/)).toBeNull();
  });

  test("a file that is too large is refused before the upload", async () => {
    const calls = serve({ "GET /api/me": me(ali), "GET /api/dashboard": free, "GET /api/examinations": nothing });
    open("/");
    await choose(501 * 1024 * 1024);
    await screen.findByText(/larger than 500 MB/);
    expect(calls).not.toContain("POST /api/quick-checks");
  });

  test("lists all files with their alerts, and names waiting tasks", async () => {
    const task = { kind: "HANDOVER", text: "Confirm", exhibit_number: "E01", case_id: 1, case_number: "CT-2026-0001", since: "2026-12-01T10:00:00Z", report_id: null };
    serve({
      "GET /api/me": me(ali), "GET /api/dashboard": { ...free, tasks: [task] },
      "GET /api/examinations": { ...nothing, files: [line, { ...line, id: "f2", name: "new.dd", examined: false }, { ...line, id: "f3", name: "closed.dd", examined: false, can_examine: false }] },
    });
    open("/examine");
    await screen.findByText("7 alerts, 1 deleted");
    await screen.findByText(/1 task waiting for you/);
    expect(screen.getAllByText("Not examined yet")).toHaveLength(2);
    expect(screen.getAllByRole("button", { name: /^Examine/ })).toHaveLength(1);
    expect(screen.queryByRole("button", { name: "Make the demo cases" })).toBeNull();
  });
});

describe("examination", () => {
  const found = { size: 60, created: "", modified: "2026-11-28T22:47:10+00:00", sha256: "a".repeat(64), kind: "", disguised: false, photo: {}, rules: [], report: null, note: "" };
  const result = {
    file_number: "E01-F1",
    file_name: "usb.dd",
    file_sha256: "b".repeat(64),
    exhibit_id: "e1",
    exhibit_number: "E01",
    case_id: 1,
    examined_by: "Ali",
    examined_at: "2026-12-01T10:00:00Z",
    tools: "The Sleuth Kit",
    disk_image: true,
    complete: true,
    alerts: ["/holiday.jpg is really a Windows program"],
    alert_count: 1,
    result_sha256: "c".repeat(64),
    can_recover: true,
    files: [
      { ...found, path: "/holiday.jpg", deleted: false, kind: "Windows program", disguised: true },
      { ...found, path: "/plan.txt", deleted: true },
    ],
  };

  test("a deleted file is found with the filter and recovered by its own number", async () => {
    let sent: object = {};
    serve({
      "GET /api/me": me(ali),
      "GET /api/files/f1/examination": result,
      "POST /api/files/f1/recoveries": (data) => {
        sent = data;
        return { name: "plan.txt", number: "E01-F2" };
      },
    });
    open("/files/f1/examination");
    await screen.findByText("/holiday.jpg is really a Windows program");
    await click("Deleted (1)");
    expect(screen.queryByRole("rowheader", { name: /holiday/ })).toBeNull();
    expect(screen.getByText("28 Nov 2026, 22:47")).toBeTruthy();
    await click(/Recover/);
    await screen.findByText(/added as E01-F2/);
    expect(sent).toEqual({ number: 1 });
  });

  test("a person who may only read cannot recover a file", async () => {
    serve({ "GET /api/me": me(hina), "GET /api/files/f1/examination": { ...result, can_recover: false } });
    open("/files/f1/examination");
    await screen.findByText("/plan.txt");
    expect(screen.queryByRole("button", { name: /Recover/ })).toBeNull();
  });
});

describe("findings", () => {
  const line = { time: "2026-11-28T09:06:00+00:00", clock: "UTC", file_id: "f1", file: "E01-F1", path: "/History" };

  test("an indicator of another case is shown, and the timeline can be filtered", async () => {
    serve({
      "GET /api/me": me(ali),
      "GET /api/cases/1/indicators": [{ kind: "IP address", value: "203.0.113.77", files: ["E01-F1"], cases: [{ id: 2, number: "CT-2026-0002" }] }],
      "GET /api/cases/1/timeline": { complete: true, lines: [{ ...line, text: "Visited a bank" }, { ...line, text: "Downloaded viewer.exe" }] },
    });
    open("/cases/1/findings");
    await screen.findByText(/1 of these also appear in another case/);
    expect(screen.getByRole("link", { name: "CT-2026-0002" })).toBeTruthy();
    await user.type(screen.getByLabelText("Show only lines with"), "viewer");
    expect(screen.queryByText("Visited a bank")).toBeNull();
    expect(screen.getByText("Downloaded viewer.exe")).toBeTruthy();
  });
});

describe("loading, empty and error views", () => {
  const screens: [string, string, object, RegExp][] = [
    ["/tasks", "GET /api/dashboard", { tasks: [], open_cases: [] }, /You have no tasks now/],
    ["/cases", "GET /api/cases", [], /do not belong to a case yet/],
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
