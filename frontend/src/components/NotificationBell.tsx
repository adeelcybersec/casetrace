import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router";
import { getNotifications, markNoticeRead, markNoticesRead } from "../api";
import type { Notice } from "../types";
import { formatTime } from "./format";
import { Icon } from "./Icons";
import { useToast } from "./Toast";

// A short wait between looks, so a new notice appears soon without asking the server too often.
const LOOK_EVERY = 30_000;
// The bell shows the newest few; the notifications page shows them all.
const SHOWN = 5;

/** The bell in the top bar: how many notices are unread, and a panel with the latest ones. */
export function NotificationBell() {
  const [notices, setNotices] = useState<Notice[]>([]);
  const [unread, setUnread] = useState(0);
  const [open, setOpen] = useState(false);
  const seen = useRef<Set<number> | null>(null);
  const toast = useToast();
  const navigate = useNavigate();

  useEffect(() => {
    let current = true;
    const look = () =>
      getNotifications(1, SHOWN)
        .then((answer) => {
          if (!current) return;
          // The first look only remembers; later looks show each new unread notice as a toast.
          if (seen.current) answer.results.filter((one) => !one.read && !seen.current?.has(one.id)).forEach((one) => toast(one.text, one.link));
          seen.current = new Set(answer.results.map((one) => one.id));
          setNotices(answer.results);
          setUnread(answer.unread);
        })
        .catch(() => undefined);
    void look();
    const timer = setInterval(look, LOOK_EVERY);
    return () => {
      current = false;
      clearInterval(timer);
    };
  }, [toast]);

  function openNotice(notice: Notice) {
    setOpen(false);
    if (!notice.read) {
      setUnread((count) => Math.max(0, count - 1));
      setNotices((all) => all.map((one) => (one.id === notice.id ? { ...one, read: true } : one)));
      void markNoticeRead(notice.id);
    }
    if (notice.link) navigate(notice.link);
  }

  function readAll() {
    setUnread(0);
    setNotices((all) => all.map((one) => ({ ...one, read: true })));
    void markNoticesRead();
  }

  return (
    <div className="sm:relative">
      <button type="button" aria-expanded={open} aria-label={`Notifications, ${unread} unread`} onClick={() => setOpen(!open)} className="relative grid size-10 cursor-pointer place-items-center rounded-md text-soft hover:bg-off hover:text-ink">
        <Icon name="bell" />
        {unread > 0 && <span className="absolute -top-0.5 -right-0.5 grid min-w-5 place-items-center rounded-full bg-bad px-1 text-xs font-bold text-page">{unread > 99 ? "99+" : unread}</span>}
      </button>
      {open && (
        <div role="dialog" aria-label="Notifications" className="absolute inset-x-4 top-full z-40 mt-2 flex max-h-[70vh] sm:left-auto sm:right-0 sm:w-[380px] flex-col overflow-hidden rounded-xl border border-line bg-card shadow-2xl">
          <div className="flex items-center justify-between border-b border-line px-4 py-3">
            <strong>Notifications</strong>
            {unread > 0 && (
              <button type="button" className="cursor-pointer text-sm font-semibold text-teal" onClick={readAll}>
                Mark all as read
              </button>
            )}
          </div>
          {notices.length ? (
            <ul className="overflow-y-auto">
              {notices.map((notice) => (
                <li key={notice.id} className="border-b border-row last:border-b-0">
                  <button type="button" onClick={() => openNotice(notice)} className={`flex w-full cursor-pointer gap-3 px-4 py-3 text-left hover:bg-off ${notice.read ? "text-soft" : ""}`}>
                    <span className={`mt-2 size-2 flex-none rounded-full ${notice.read ? "bg-transparent" : "bg-teal"}`} aria-hidden="true" />
                    <span>
                      {notice.text}
                      {!notice.read && <span className="sr-only"> (unread)</span>}
                      <span className="block text-xs text-muted">{formatTime(notice.created_at)}</span>
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <p className="p-4 text-soft">Nothing yet. You will see tasks, cases you are added to, handovers and requests here.</p>
          )}
          <Link to="/notifications" onClick={() => setOpen(false)} className="border-t border-line px-4 py-3 text-center font-semibold">
            View all notifications
          </Link>
        </div>
      )}
    </div>
  );
}
