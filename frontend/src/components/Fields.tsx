import type { ComponentProps, ReactNode } from "react";

const BOX = "w-full rounded-lg border bg-white px-3.5 text-ink";
const edge = (error?: string) => (error ? "border-bad" : "border-edge");

interface FieldProps {
  name: string;
  label: string;
  error?: string;
}

function Field({ name, label, error, children }: FieldProps & { children: ReactNode }) {
  return (
    <div className="flex w-full flex-col gap-1.5">
      <label htmlFor={name} className="text-[15px] font-semibold">
        {label}
      </label>
      {children}
      {error && (
        <span id={`${name}-error`} className="text-sm text-bad">
          {error}
        </span>
      )}
    </div>
  );
}

// Screen readers read the error together with the field.
const errorProps = (name: string, error?: string) => ({
  "aria-invalid": Boolean(error),
  "aria-describedby": error ? `${name}-error` : undefined,
});

export function TextField({ name, label, error, ...rest }: FieldProps & ComponentProps<"input">) {
  return (
    <Field {...{ name, label, error }}>
      <input id={name} name={name} {...errorProps(name, error)} {...rest} className={`${BOX} h-[46px] ${edge(error)}`} />
    </Field>
  );
}

export function TextArea({ name, label, error, ...rest }: FieldProps & ComponentProps<"textarea">) {
  return (
    <Field {...{ name, label, error }}>
      <textarea id={name} name={name} rows={3} {...errorProps(name, error)} {...rest} className={`${BOX} py-3 leading-normal ${edge(error)}`} />
    </Field>
  );
}

export function SelectField({ name, label, error, ...rest }: FieldProps & ComponentProps<"select">) {
  return (
    <Field {...{ name, label, error }}>
      <select id={name} name={name} {...errorProps(name, error)} {...rest} className={`${BOX} h-[46px] ${edge(error)}`} />
    </Field>
  );
}

export function FileField({ name, label, error, ...rest }: FieldProps & ComponentProps<"input">) {
  return (
    <Field {...{ name, label, error }}>
      <input id={name} name={name} type="file" {...errorProps(name, error)} {...rest} className={`${BOX} py-2.5 ${edge(error)}`} />
    </Field>
  );
}

export function CheckField({ name, label, value, ...rest }: Omit<FieldProps, "error"> & ComponentProps<"input">) {
  const id = value ? `${name}-${value}` : name;
  return (
    <label htmlFor={id} className="flex min-h-11 items-center gap-3">
      <input id={id} name={name} type="checkbox" value={value} {...rest} className="size-5 accent-teal" />
      {label}
    </label>
  );
}
