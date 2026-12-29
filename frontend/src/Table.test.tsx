import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, describe, expect, test, vi } from "vitest";
import { Table } from "./components/Table";
import { EvidenceListPage } from "./pages/EvidenceListPage";
import { phone, serve } from "./test/server";

// jsdom applies no CSS, so these tests check what is in a row, not how it looks.
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const show = (cells: [string, string, string, string]) =>
  render(
    <Table
      label="Users"
      columns={[["Name", 25], ["Email", 35], ["Note", 20], ["", 20]]}
      rows={[{ key: 1, cells: [cells[0], cells[1], cells[2], <button type="button">{cells[3]}</button>] }]}
      empty="Nobody yet."
    />,
  );

describe("table", () => {
  test("a row shows each value with its column name, and the first cell without one", () => {
    show(["Ali", "ali@example.com", "New", "Edit"]);
    const row = within(screen.getAllByRole("row")[1]);
    expect(row.getByRole("rowheader").textContent).toBe("Ali");
    expect(row.getAllByRole("cell").map((cell) => cell.textContent)).toEqual(["Emailali@example.com", "NoteNew", "Edit"]);
  });

  test("an action cell keeps its button and an empty cell is hidden on a card", () => {
    show(["Ali", "ali@example.com", "", "Edit"]);
    expect(screen.getByRole("button", { name: "Edit" })).toBeTruthy();
    expect(screen.getAllByRole("cell")[1].classList.contains("hidden")).toBe(true);
  });
});

describe("evidence table", () => {
  test("a row has its column names and still opens its details", async () => {
    const item = { ...phone(), case_number: "CT-2026-0001", case_title: "Stolen phone", registered_at: "2026-12-01T10:00:00Z", file_count: 0 };
    serve({ "GET /api/evidence": { count: 1, pages: 1, results: [item] } });
    render(
      <MemoryRouter>
        <EvidenceListPage />
      </MemoryRouter>,
    );
    const button = await screen.findByRole("button", { name: `Details of ${item.number}` });
    const row = within(screen.getAllByRole("row")[1]);
    expect(row.getByRole("cell", { name: /Serial number\s*R58X00SAMPLE/ })).toBeTruthy();
    await userEvent.click(button);
    expect(screen.getByText("Item details")).toBeTruthy();
    expect(screen.getAllByRole("row")).toHaveLength(3);
  });
});
