import { useState } from "react";
import { Link, Navigate, NavLink, Outlet, useLocation, useNavigate, useOutletContext } from "react-router";
import { getMe, logout } from "../api";
import type { Me, QuickCheck } from "../types";
import { Button } from "./Button";
import { Loaded } from "./Loaded";
import { Message } from "./Parts";
import { useLoad } from "./useLoad";

/** A file that was checked but not saved. Only the browser holds it. */
export interface Checked {
  file: File;
  result: QuickCheck;
  /** True while it is being saved, so that nobody saves it twice. */
  saving?: boolean;
}
type SetChecked = (checked: Checked | null) => void;
interface Shared {
  me: Me;
  checked: Checked | null;
  setChecked: SetChecked;
}

function Menu({ me }: { me: Me }) {
  const navigate = useNavigate();
  const links = [
    ["/", "Check a file"],
    ["/cases", "Cases"],
    ["/tasks", "Your tasks"],
    ["/handovers", "Handovers"],
    ...(me.is_administrator ? [["/users", "Users"]] : []),
  ];
  const look = ({ isActive }: { isActive: boolean }) =>
    `flex min-h-11 items-center rounded-lg px-3.5 font-semibold no-underline ${isActive ? "bg-label text-ink" : "text-white"}`;
  return (
    <nav aria-label="Main" className="flex flex-wrap items-center gap-3 bg-navy px-4 py-4 text-white md:w-[230px] md:flex-none md:flex-col md:items-stretch md:gap-7 md:py-7">
      <div className="px-3.5 text-xl font-bold">CaseTrace</div>
      <div className="flex flex-wrap gap-1.5 md:flex-col">
        {links.map(([to, text]) => (
          <NavLink key={to} to={to} end={to === "/"} className={look}>
            {text}
          </NavLink>
        ))}
      </div>
      <div className="px-3.5 text-[15px] leading-snug md:mt-auto">
        <strong>{me.name}</strong>
        {me.is_administrator && <div>Administrator</div>}
        <button type="button" className="block min-h-11 cursor-pointer underline" onClick={() => logout().then(() => navigate("/login"))}>
          Log out
        </button>
      </div>
    </nav>
  );
}

/** Reminds a person of the checked file while they open a case or register an item. */
function WaitingFile({ checked, setChecked }: { checked: Checked; setChecked: SetChecked }) {
  const { pathname } = useLocation();
  if (pathname === "/") return null;
  if (checked.saving) return <Message look="wait">{checked.file.name} is being saved and examined…</Message>;
  return (
    <Message look="wait">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <span>
          {checked.file.name} is checked but not saved yet. <Link to="/">Save it as evidence</Link>
        </span>
        <Button look="plain" onClick={() => setChecked(null)}>
          Forget it
        </Button>
      </div>
    </Message>
  );
}

/** One sentence that the last screen left for this one. */
function Notice() {
  const { state } = useLocation() as { state: { notice?: string } | null };
  return state?.notice ? <Message look="wait">{state.notice}</Message> : null;
}

/** The frame around every screen that needs a login. */
export function Layout() {
  const state = useLoad(getMe);
  const [checked, setChecked] = useState<Checked | null>(null);
  if (state.error?.status === 401) return <Navigate to="/login" replace />;
  return (
    <Loaded state={state}>
      {(me) =>
        me.name ? (
          <div className="flex min-h-screen flex-col md:flex-row">
            <a href="#main" className="sr-only bg-white p-3 focus:not-sr-only">
              Skip to the main content
            </a>
            <Menu me={me} />
            <main id="main" className="min-w-0 flex-1 px-4 py-6 md:px-10 md:pb-12 md:pt-9">
              <div className="flex max-w-[980px] flex-col gap-7">
                <Notice />
                {checked && <WaitingFile checked={checked} setChecked={setChecked} />}
                <Outlet context={{ me, checked, setChecked } satisfies Shared} />
              </div>
            </main>
          </div>
        ) : (
          <Navigate to="/name" replace />
        )
      }
    </Loaded>
  );
}

/** The person who is logged in. Only screens inside Layout can use it. */
export const useMe = () => useOutletContext<Shared>().me;

export function useChecked(): [Checked | null, SetChecked] {
  const { checked, setChecked } = useOutletContext<Shared>();
  return [checked, setChecked];
}
