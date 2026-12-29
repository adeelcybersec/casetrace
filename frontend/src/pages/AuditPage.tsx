import { useCallback, useState } from "react";
import { Link } from "react-router";
import { getAuditLog } from "../api";
import { Button } from "../components/Button";
import { formatExactTime } from "../components/format";
import { Loaded } from "../components/Loaded";
import { PageHeader } from "../components/Parts";
import { Table } from "../components/Table";
import { useLoad } from "../components/useLoad";

/** Only an administrator opens this page. The server checks that too. */
export function AuditPage() {
  const [page, setPage] = useState(1);
  const state = useLoad(useCallback(() => getAuditLog(page), [page]));
  return (
    <>
      <PageHeader title="Audit log">
        Who did what, and when. Nobody can change or delete an entry here. The custody record of each case is separate and is linked by hashes.
      </PageHeader>
      <Loaded state={state}>
        {({ results: entries, next, pages }) => (
          <>
            <Table
              label="Audit log"
              columns={[["When", 22], ["Who", 16], ["What", 48], ["Case", 14]]}
              rows={entries.map((entry) => ({
                key: entry.id,
                cells: [
                  formatExactTime(entry.at),
                  entry.actor,
                  entry.summary,
                  entry.case_id ? <Link to={`/cases/${entry.case_id}`} className="font-mono">{entry.case_number}</Link> : "",
                ],
              }))}
              empty="Nothing has been recorded yet."
            />
            <div className="flex items-center gap-3">
              <Button look="plain" disabled={page === 1} onClick={() => setPage(page - 1)}>
                Newer
              </Button>
              <span className="text-soft">
                Page {page} of {pages}
              </span>
              <Button look="plain" disabled={!next} onClick={() => setPage(page + 1)}>
                Older
              </Button>
            </div>
          </>
        )}
      </Loaded>
    </>
  );
}
