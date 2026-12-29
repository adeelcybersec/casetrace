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
  all.push(["Account", [["/notifications", "Notifications", "bell"], ["/organization", "Organization", "users"], ["/profile", "Profile", "profile"]]]);
  return all;
}

function Menu({ me }: { me: Me }) {
  const look = ({ isActive }: { isActive: boolean }) =>
    `flex min-h-10 items-center gap-3 rounded-md px-3 text-[15px] font-semibold no-underline ${isActive ? "bg-teal/15 text-teal" : "text-soft hover:bg-off hover:text-ink"}`;
  return (
    <nav aria-label="Main" className="flex flex-col gap-6 border-line bg-navy px-3 py-5 md:sticky md:top-0 md:h-screen md:w-[240px] md:flex-none md:border-r">
      <div className="flex items-center gap-2.5 px-3">
        <img src="/logo-mark.png" alt="" className="size-10 rounded-lg" />
        <div>
          <div className="text-lg/tight font-bold">CaseTrace</div>
          <div className="text-xs tracking-wide text-muted uppercase">Forensic case management</div>
        </div>
      </div>
      <div className="flex flex-wrap gap-5 md:flex-col">
        {groups(me).map(([title, links]) => (
          <div key={title} className="flex flex-col gap-1">
            <div className="px-3 text-xs font-semibold tracking-wider text-muted uppercase">{title}</div>
            {links.map(([to, text, icon]) => (
              <NavLink key={to} to={to} end={to === "/"} className={look}>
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
    <header className="flex flex-wrap items-center justify-between gap-3 border-b border-line bg-navy/60 px-4 py-3 md:px-10">
      <span className="text-sm text-muted">{today}</span>
      <div className="flex items-center gap-4 text-[15px]">
        <NotificationBell />
        <span>
          <strong>{me.name}</strong>
          {me.is_administrator && <span className="ml-2 rounded bg-off px-2 py-0.5 text-xs text-soft">Administrator</span>}
        </span>
        <button type="button" className="flex min-h-10 cursor-pointer items-center gap-2 text-soft hover:text-ink" onClick={() => logout().then(() => navigate("/login"))}>
          <Icon name="logout" />
          Log out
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
            <div className="flex min-h-screen flex-col md:flex-row">
              <a href="#main" className="sr-only bg-card p-3 focus:not-sr-only">
                Skip to the main content
              </a>
              <Menu me={me} />
              <div className="min-w-0 flex-1">
                <TopBar me={me} />
                <main id="main" className="px-4 py-6 md:px-10 md:pt-8 md:pb-12">
                  <div className="flex max-w-[1180px] flex-col gap-7">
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
