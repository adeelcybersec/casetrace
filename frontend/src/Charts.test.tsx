import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { LineChart } from "./components/Charts";

test("a narrow chart hides every second month but never the last", () => {
  const labels = ["Jan", "Feb", "Mar", "Apr"];
  render(<LineChart title="Cases" labels={labels} series={[{ name: "Cases", values: [1, 2, 3, 4], colour: "red" }]} />);

  expect(screen.getByText("Apr").getAttribute("class")).not.toContain("@max-lg:hidden");
  expect(screen.getByText("Mar").getAttribute("class")).toContain("@max-lg:hidden");
});
