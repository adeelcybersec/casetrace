import type { ReactNode } from "react";

function SampleLabel() {
  const facts = [
    ["Item", "Mobile phone"],
    ["Seal", "S-1042"],
    ["Given by", "Ali"],
    ["Accepted by", "Bilal"],
  ];
  return (
    <div className="flex w-full max-w-[400px] flex-col gap-4 self-center rounded-xl bg-label px-7 py-6 text-page">
      <div className="size-[26px] self-center rounded-full bg-page" />
      <div className="flex justify-between text-sm font-semibold">
        <span>EVIDENCE</span>
        <span>Sample label</span>
      </div>
      <div className="font-mono text-2xl font-semibold">CT-2026-0001/E01</div>
      <div className="grid grid-cols-2 gap-3 border-t-2 border-page pt-3.5 text-[15px]">
        {facts.map(([name, value]) => (
          <div key={name}>
            {name}
            <strong className="block">{value}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}

/** The two halves of the login screen. The page that asks for a name uses it too. */
export function AuthFrame({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col-reverse bg-card md:flex-row">
      <aside className="flex flex-1 flex-col justify-between gap-12 border-r border-line bg-navy p-8 text-ink md:p-14">
        <img src="/logo.png" alt="CaseTrace, digital forensic case management" className="w-full max-w-[360px] self-center rounded-xl" />
        <SampleLabel />
        <p className="max-w-[24em] text-2xl/snug font-semibold text-balance">
          Know who held every item, and show that the record has not changed.
        </p>
      </aside>
      <main className="flex flex-1 items-center justify-center px-6 py-14">
        <div className="flex w-full max-w-[380px] flex-col gap-5">
          <h1 className="text-[32px]/tight font-bold">{title}</h1>
          {children}
        </div>
      </main>
    </div>
  );
}
