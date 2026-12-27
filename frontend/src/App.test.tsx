import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, describe, expect, test } from "vitest";
import { addNote, login, resetStore } from "./api";
import { App } from "./App";

const user = userEvent.setup();

function open(address: string) {
  // The sample data reads ?view= from the real address of the browser.
  window.history.replaceState(null, "", address);
  return render(
    <MemoryRouter initialEntries={[address]}>
      <App />
    </MemoryRouter>,
  );
}

const loginAs = (name: string) => login(`${name}@example.com`, "sample-password");
const click = async (name: string | RegExp) => user.click(await screen.findByRole("button", { name }));

beforeEach(resetStore);
afterEach(cleanup);

describe("login", () => {
  test("a person who is not logged in sees the login screen", async () => {
    open("/cases");
    expect(await screen.findByRole("heading", { name: "Log in" })).toBeTruthy();
  });

  test("the third wrong password locks the login, even for the right password", async () => {
    open("/login");
    await user.type(screen.getByLabelText("Email"), "ali@example.com");
    for (const password of ["wrong-1", "wrong-2", "wrong-3", "sample-password"]) {
      await user.clear(screen.getByLabelText("Password"));
      await user.type(screen.getByLabelText("Password"), password);
      await click("Log in");
      await screen.findByText(password === "sample-password" ? /Too many failed tries/ : /is wrong/);
    }
  });

  test("a password of 11 characters is refused and 12 is accepted", async () => {
    open("/signup");
    await user.type(screen.getByLabelText("Email"), "new@example.com");
    await user.type(screen.getByLabelText(/Password/), "12345678901");
    await click("Create account");
    await screen.findByText("Use at least 12 characters.");
    await user.type(screen.getByLabelText(/Password/), "2");
    await click("Create account");
    await screen.findByRole("heading", { name: "Check your email" });
  });
});

describe("handover", () => {
  test("the receiver becomes the holder only after accepting", async () => {
    await loginAs("bilal");
    const { unmount } = open("/exhibits/c1-e01");
    await screen.findByText(/Ali, since/);
    unmount();

    const handovers = open("/handovers");
    await click("Yes, I received it");
    await screen.findByText(/saved as custody entry 4/);
    handovers.unmount();

    open("/exhibits/c1-e01");
    await screen.findByText(/Bilal, since/);
  });

  test("a rejection needs a reason", async () => {
    await loginAs("bilal");
    open("/handovers");
    await click("No, reject");
    await click("Send rejection");
    await screen.findByText("Give a reason for the rejection.");
    await user.type(screen.getByLabelText("Why are you rejecting it?"), "The seal is broken");
    await click("Send rejection");
    await screen.findByText(/Ali still holds it/);
  });
});

describe("report", () => {
  test("a reviewer can return a report only with a comment", async () => {
    await loginAs("hina");
    open("/reports/2/review");
    await click("Return with comments");
    await click("Return report");
    await screen.findByText("Say what should be corrected.");
  });

  test("the author sees no approve button", async () => {
    await loginAs("bilal");
    open("/reports/2/review");
    await screen.findByText("You wrote this report, so you cannot review it");
    expect(screen.queryByRole("button", { name: "Approve" })).toBeNull();
  });
});

describe("access", () => {
  test("an outsider sees the same message as for a case that does not exist", async () => {
    await loginAs("omar");
    const first = open("/cases/1");
    await screen.findByText("This page does not exist.");
    first.unmount();
    open("/cases/999");
    await screen.findByText("This page does not exist.");
  });

  test("shows note text as text, not HTML", async () => {
    await loginAs("bilal");
    await addNote(2, "<img src=x onerror=alert(1)>", "");
    open("/cases/2");
    const notes = await screen.findByRole("region", { name: "Notes and findings" });
    expect(within(notes).getByText("<img src=x onerror=alert(1)>")).toBeTruthy();
    expect(notes.querySelector("img")).toBeNull();
  });
});

describe("loading, empty and error views", () => {
  const screens: [string, string, RegExp][] = [
    ["sana", "/", /You have no tasks now/],
    ["sana", "/cases", /do not belong to a case yet/],
    ["sana", "/cases/1", /No evidence is registered yet/],
    ["bilal", "/handovers", /No item is waiting for you/],
    ["bilal", "/cases/1/report", /has no report yet/],
    ["omar", "/users", /There are no accounts yet/],
  ];

  test.each(screens)("%s sees them on %s", async (name, address, empty) => {
    await loginAs(name);
    const loading = open(`${address}?view=loading`);
    await screen.findByText("Loading…");
    loading.unmount();
    const failed = open(`${address}?view=error`);
    await screen.findByRole("button", { name: "Try again" });
    failed.unmount();
    open(`${address}?view=empty`);
    await screen.findByText(empty);
  });
});
