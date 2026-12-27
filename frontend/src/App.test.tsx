import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, describe, expect, test, vi } from "vitest";
import { App } from "./App";
import { ali, bilal, handover, hina, me, phone, phoneCase, refuse, report, serve } from "./test/server";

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
  const custody = { entries: [], valid: true, broken_at: null, changed_exhibit: null };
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
    serve({ ...answers, "GET /api/cases/1/custody": { ...custody, valid: false, changed_exhibit: "E01" } });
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

describe("loading, empty and error views", () => {
  const screens: [string, string, object, RegExp][] = [
    ["/", "GET /api/dashboard", { tasks: [], open_cases: [] }, /You have no tasks now/],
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
