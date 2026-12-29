import { useCallback, useState } from "react";
import { useNavigate } from "react-router";
import { getNotifications, markNoticeRead, markNoticesRead } from "../api";
import { Button } from "../components/Button";
import { formatTime } from "../components/format";
import { Loaded } from "../components/Loaded";
import { Pager } from "../components/Pager";
import { PageHeader } from "../components/Parts";
import { useToast } from "../components/Toast";
import { useLoad } from "../components/useLoad";
import type { Notice } from "../types";

/** All my notices, a page at a time. Choose some and mark them read, or open one. */
export function NotificationsPage() {
  const [page, setPage] = useState(1);
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [chosen, setChosen] = useState<Set<number>>(new Set());
  const state = useLoad(useCallback(() => getNotifications(page, 20, unreadOnly), [page, unreadOnly]));
  const navigate = useNavigate();
  const toast = useToast();

  const after = (text: string) => () => {
    setChosen(new Set());
    toast(text);
    state.reload();
  };
  const toggle = (id: number) => setChosen((now) => {
    const next = new Set(now);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    return next;
  });
  const open = (notice: Notice) => {
    if (!notice.read) void markNoticeRead(notice.id);
    if (notice.link) navigate(notice.link);
  };
  const show = (onlyUnread: boolean) => {
    setUnreadOnly(onlyUnread);
    setPage(1);
    setChosen(new Set());
  };

  return (
    <>
      <PageHeader title="Notifications">Tasks given to you, cases you were added to, handovers, reports and requests to join.</PageHeader>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div role="group" aria-label="Show" className="flex gap-2">
          <Button look={unreadOnly ? "plain" : "main"} onClick={() => show(false)}>All</Button>
          <Button look={unreadOnly ? "main" : "plain"} onClick={() => show(true)}>Unread</Button>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button look="plain" disabled={!chosen.size} onClick={() => void markNoticesRead([...chosen]).then(after(`${chosen.size} marked as read.`))}>
            Mark selected as read ({chosen.size})
          </Button>
          <Button look="plain" onClick={() => void markNoticesRead().then(after("All marked as read."))}>
            Mark all as read
          </Button>
        </div>
      </div>
      <Loaded state={state}>
        {(answer) =>
          answer.results.length ? (
            <>
              <p className="text-soft">{answer.unread} unread of {answer.count} {unreadOnly ? "shown" : "in all"}</p>
              <ul className="flex flex-col overflow-hidden rounded-[10px] border border-line bg-card">
                <li className="flex items-center gap-3 border-b border-line bg-head px-4 py-2 text-sm text-soft">
                  <input
                    type="checkbox"
                    aria-label="Choose every notice on this page"
                    checked={answer.results.every((one) => chosen.has(one.id))}
                    onChange={(event) => setChosen(event.target.checked ? new Set(answer.results.map((one) => one.id)) : new Set())}
                    className="size-6 cursor-pointer"
                  />
                  Choose all on this page
                </li>
                {answer.results.map((notice) => (
                  <li key={notice.id} className={`flex items-start gap-3 border-b border-row px-4 py-3 last:border-b-0 ${notice.read ? "" : "bg-teal/5"}`}>
                    <input type="checkbox" aria-label={`Choose: ${notice.text}`} checked={chosen.has(notice.id)} onChange={() => toggle(notice.id)} className="mt-1.5 size-6 cursor-pointer" />
                    <button type="button" onClick={() => open(notice)} className={`flex-1 cursor-pointer text-left ${notice.read ? "text-soft" : "font-semibold"}`}>
                      {notice.text}
                      {!notice.read && <span className="sr-only"> (unread)</span>}
                      <span className="block text-sm font-normal text-muted">{formatTime(notice.created_at)}</span>
                    </button>
                    {!notice.read && <span className="mt-2 size-2 flex-none rounded-full bg-teal" aria-hidden="true" />}
                  </li>
                ))}
              </ul>
              <Pager page={answer.page} pages={answer.pages} choose={(next) => (setPage(next), setChosen(new Set()))} />
            </>
          ) : (
            <p className="rounded-[10px] border border-line bg-card p-6 text-soft">{unreadOnly ? "No unread notices." : "No notices yet."}</p>
          )
        }
      </Loaded>
    </>
  );
}
