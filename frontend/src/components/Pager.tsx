import { Button } from "./Button";

/** Newer and older pages of a long list. Hidden when everything fits on one page. */
export function Pager({ page, pages, choose }: { page: number; pages: number; choose: (page: number) => void }) {
  if (pages <= 1) return null;
  return (
    <nav aria-label="Pages" className="flex flex-wrap items-center gap-3">
      <Button look="plain" disabled={page <= 1} onClick={() => choose(page - 1)}>
        Previous
      </Button>
      <span className="text-soft">
        Page {page} of {pages}
      </span>
      <Button look="plain" disabled={page >= pages} onClick={() => choose(page + 1)}>
        Next
      </Button>
    </nav>
  );
}
