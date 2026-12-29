import { useCallback, useState } from "react";
import { Link } from "react-router";
import { getCases } from "../api";
import { LinkButton } from "../components/Button";
import { SelectField, TextField } from "../components/Fields";
import { CASE_STATES, CATEGORIES, count, formatTime, PRIORITIES } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { PageHeader, PriorityTag, StatusTag } from "../components/Parts";
import { Pager } from "../components/Pager";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";

const NO_FILTER = { search: "", state: "", category: "", priority: "" };

export function Choice({ name, label, options, value, choose }: { name: string; label: string; options: Record<string, string>; value: string; choose: (value: string) => void }) {
  return (
    <SelectField name={name} label={label} value={value} onChange={(event) => choose(event.target.value)}>
      <option value="">Any</option>
      {Object.entries(options).map(([key, text]) => (
        <option key={key} value={key}>
          {text}
        </option>
      ))}
    </SelectField>
  );
}

export function CasesPage() {
  const me = useMe();
  const [filters, setFilters] = useState(NO_FILTER);
  const [page, setPage] = useState(1);
  const state = useLoad(useCallback(() => getCases({ ...filters, page: String(page) }), [filters, page]));
  // A new search starts again at the first page.
  const set = (name: keyof typeof NO_FILTER) => (value: string) => (setFilters({ ...filters, [name]: value }), setPage(1));
  const filtered = Object.values(filters).some(Boolean);
  return (
    <>
      <PageHeader title="Cases" action={me.can_create_cases && <LinkButton to="/cases/new">New case</LinkButton>}>
        You can see only the cases you belong to.
      </PageHeader>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <TextField name="search" type="search" label="Number, title or serial number" value={filters.search} onChange={(event) => set("search")(event.target.value)} />
        <Choice name="state" label="State" options={CASE_STATES} value={filters.state} choose={set("state")} />
        <Choice name="category" label="Category" options={CATEGORIES} value={filters.category} choose={set("category")} />
        <Choice name="priority" label="Priority" options={PRIORITIES} value={filters.priority} choose={set("priority")} />
      </div>
      <Loaded state={state}>
        {({ results: cases, pages, count: total }) => (
          <>
          <p className="text-soft">{count(total, "case")}</p>
          <Table
            label="Cases"
            columns={[["Case", 15], ["Title", 27], ["Category", 15], ["Priority", 10], ["Manager", 11], ["State", 12], ["Opened", 10]]}
            rows={cases.map((one) => ({
              key: one.id,
              cells: [
                <Link to={`/cases/${one.id}`} className="font-mono">{one.number}</Link>,
                <span>
                  {one.title}
                  <span className="block text-sm text-muted">{count(one.exhibit_count, "item")}</span>
                </span>,
                CATEGORIES[one.category],
                <PriorityTag priority={one.priority} />,
                one.manager,
                <StatusTag>{CASE_STATES[one.state]}</StatusTag>,
                formatTime(one.created_at),
              ],
            }))}
            empty={filtered ? "No case matches your search." : "You do not belong to a case yet."}
          />
          <Pager page={page} pages={pages} choose={setPage} />
          </>
        )}
      </Loaded>
    </>
  );
}
