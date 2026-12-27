import { useCallback, useState } from "react";
import { Link } from "react-router";
import { getCases } from "../api";
import { LinkButton } from "../components/Button";
import { TextField } from "../components/Fields";
import { CASE_STATES, count } from "../components/format";
import { useMe } from "../components/Layout";
import { Loaded } from "../components/Loaded";
import { PageHeader, StatusTag } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";

export function CasesPage() {
  const me = useMe();
  const [search, setSearch] = useState("");
  const state = useLoad(useCallback(() => getCases(search), [search]));
  return (
    <>
      <PageHeader title="Cases" action={me.can_create_cases && <LinkButton to="/cases/new">New case</LinkButton>}>
        You can see only the cases you belong to.
      </PageHeader>
      <div className="max-w-[420px]">
        <TextField
          name="search"
          type="search"
          label="Search by number, title or serial number"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
      </div>
      <Loaded state={state}>
        {(cases) => (
          <Table
            label="Cases"
            columns={[["Case", 20], ["Title", 36], ["Lead", 14], ["State", 16], ["Evidence", 14]]}
            rows={cases.map((one) => ({
              key: one.id,
              cells: [
                <Link to={`/cases/${one.id}`}>{one.number}</Link>,
                one.title,
                one.lead,
                <StatusTag>{CASE_STATES[one.state]}</StatusTag>,
                count(one.exhibit_count, "item"),
              ],
            }))}
            empty={search ? "No case matches your search." : "You do not belong to a case yet."}
          />
        )}
      </Loaded>
    </>
  );
}
