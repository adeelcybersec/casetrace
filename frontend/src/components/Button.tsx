import type { ButtonHTMLAttributes } from "react";
import { Link, type LinkProps } from "react-router";

const LOOKS = {
  main: "bg-teal text-white border-teal",
  plain: "bg-white text-ink border-edge",
  danger: "bg-white text-bad border-bad",
};
const SHAPE =
  "inline-flex min-h-[46px] cursor-pointer items-center justify-center rounded-lg border px-5 font-semibold no-underline disabled:cursor-wait disabled:opacity-60";

type Look = { look?: keyof typeof LOOKS };

export function Button({ look = "main", ...rest }: Look & ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button type="button" {...rest} className={`${SHAPE} ${LOOKS[look]}`} />;
}

export function LinkButton({ look = "main", ...rest }: Look & LinkProps) {
  return <Link {...rest} className={`${SHAPE} ${LOOKS[look]}`} />;
}
