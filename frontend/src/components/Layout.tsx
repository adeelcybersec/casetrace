import { useState } from "react";
import { Navigate, NavLink, Outlet, useLocation, useNavigate, useOutletContext } from "react-router";
import { getMe, logout } from "../api";
import type { Me } from "../types";
import { Icon, type IconName } from "./Icons";
import { Loaded } from "./Loaded";
import { NotificationBell } from "./NotificationBell";
import { Message } from "./Parts";
import { ToastProvider } from "./Toast";
import { useLoad } from "./useLoad";

interface Shared {
  me: Me;
}

type Link = [to: string, text: string, icon: IconName];

function groups(me: Me): [string, Link[]][] {
  const all: [string, Link[]][] = [
    ["Overview", [["/", "Dashboard", "dashboard"]]],
    ["Investigations", [["/cases", "Cases", "cases"], ["/evidence", "Evidence items", "evidence"], ["/handovers", "Handovers", "handover"]]],
  ];
  if (me.is_administrator) all.push(["Administration", [["/users", "Users", "users"], ["/audit", "Audit log", "audit"]]]);
  const account: Link[] = [["/notifications", "Notifications", "bell"], ["/organization", "Organization", "users"], ["/profile", "Profile", "profile"]];
  // A site administrator stays outside every organization, so that page has nothing for them to do.
  const outside = me.is_administrator && !me.organization;
  all.push(["Account", account.filter(([to]) => !(outside && to === "/organization"))]);
  return all;
}

function Menu({ me }: { me: Me }) {
  // Only small screens can close the menu. From the lg width it is always shown.
  const [open, setOpen] = useState(false);
  const look = ({ isActive }: { isActive: boolean }) =>
    `flex min-h-10 items-center gap-3 rounded-md px-3 text-[15px] font-semibold no-underline ${isActive ? "bg-teal/15 text-teal" : "text-soft hover:bg-off hover:text-ink"}`;
  return (
    <nav aria-label="Main" className="flex flex-col border-b border-line bg-navy lg:sticky lg:top-0 lg:h-screen lg:w-[240px] lg:flex-none lg:gap-6 lg:border-r lg:border-b-0 lg:px-3 lg:py-5">
      <div className="flex items-center justify-between gap-3 px-4 py-2 lg:px-3 lg:py-0">
        <div className="flex items-center gap-2.5">
          <img src="/logo-mark.png" alt="" className="size-10 rounded-lg" />
          <div>
            <div className="text-lg/tight font-bold">CaseTrace</div>
            <div className="text-xs tracking-wide text-muted uppercase max-sm:hidden">Forensic case management</div>
          </div>
        </div>
        <button type="button" aria-expanded={open} aria-controls="main-links" className="flex min-h-11 cursor-pointer items-center gap-2 rounded-md border border-edge px-3 font-semibold lg:hidden" onClick={() => setOpen(!open)}>
          <Icon name="menu" />
          Menu
        </button>
      </div>
      <div id="main-links" className={`flex-col gap-5 px-3 py-3 lg:flex lg:p-0 ${open ? "flex" : "hidden"}`}>
        {groups(me).map(([title, links]) => (
          <div key={title} className="flex flex-col gap-1">
            <div className="px-3 text-xs font-semibold tracking-wider text-muted uppercase">{title}</div>
            {links.map(([to, text, icon]) => (
              <NavLink key={to} to={to} end={to === "/"} className={look} onClick={() => setOpen(false)}>
                <Icon name={icon} />
                {text}
              </NavLink>
            ))}
          </div>
        ))}
      </div>
    </nav>
  );
}

function TopBar({ me }: { me: Me }) {
  const navigate = useNavigate();
  const today = new Date().toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  return (
    <header className="relative flex flex-wrap items-center justify-between gap-3 border-b border-line bg-navy/60 px-4 py-3 md:px-10">
      <span className="text-sm text-muted max-sm:hidden">{today}</span>
      <div className="ml-auto flex min-w-0 items-center gap-4 text-[15px]">
        <NotificationBell />
        <span className="flex min-w-0 items-center gap-2">
          <strong className="truncate">{me.name}</strong>
          {me.is_administrator && <span className="rounded bg-off px-2 py-0.5 text-xs text-soft">Administrator</span>}
        </span>
        <button type="button" className="flex min-h-10 cursor-pointer items-center gap-2 text-soft hover:text-ink max-sm:min-w-10 max-sm:justify-center" onClick={() => logout().then(() => navigate("/login"))}>
          <Icon name="logout" />
          <span className="max-sm:sr-only">Log out</span>
        </button>
      </div>
    </header>
  );
}

/** One sentence that the last screen left for this one. */
function Notice() {
  const { state } = useLocation() as { state: { notice?: string } | null };
  return state?.notice ? <Message look="wait">{state.notice}</Message> : null;
}

// Without an organization a person can only join one or make one, and change their profile.
const WITHOUT_ORGANIZATION = ["/organization", "/profile", "/notifications"];

/** The frame around every screen that needs a login. */
export function Layout() {
  const state = useLoad(getMe);
  const { pathname } = useLocation();
  if (state.error?.status === 401) return <Navigate to="/login" replace />;
  return (
    <Loaded state={state}>
      {(me) =>
        me.name && !me.organization && !me.is_administrator && !WITHOUT_ORGANIZATION.includes(pathname) ? (
          <Navigate to="/organization" replace />
        ) : me.name ? (
          <ToastProvider>
            <div className="flex min-h-screen flex-col lg:flex-row">
              <a href="#main" className="sr-only bg-card p-3 focus:not-sr-only">
                Skip to the main content
              </a>
              <Menu me={me} />
              <div className="min-w-0 flex-1">
                <TopBar me={me} />
                <main id="main" className="px-4 py-6 md:px-10 md:pt-8 md:pb-12">
                  <div className="mx-auto flex w-full max-w-[1400px] flex-col gap-7">
                    <Notice />
                    <Outlet context={{ me } satisfies Shared} />
                  </div>
                </main>
              </div>
            </div>
          </ToastProvider>
        ) : (
          <Navigate to="/name" replace />
        )
      }
    </Loaded>
  );
}

/** The person who is logged in. Only screens inside Layout can use it. */
export const useMe = () => useOutletContext<Shared>().me;
