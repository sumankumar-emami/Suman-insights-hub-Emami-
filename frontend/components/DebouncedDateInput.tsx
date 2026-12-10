"use client";

import { useEffect, useRef, useState } from "react";

type DebouncedDateInputProps = {
  label: string;
  value: string;
  onChange: (value: string | undefined) => void;
};

const inputClassName =
  "mt-1 block min-h-11 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm";

export function DebouncedDateInput({
  label,
  value,
  onChange,
}: DebouncedDateInputProps) {
  const [draft, setDraft] = useState(value);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(
    () => () => {
      if (timer.current) clearTimeout(timer.current);
    },
    [],
  );

  return (
    <label className="text-sm font-medium text-slate-700">
      {label}
      <input
        className={inputClassName}
        type="date"
        value={draft}
        onChange={(event) => {
          const nextValue = event.target.value;
          setDraft(nextValue);
          if (timer.current) clearTimeout(timer.current);
          timer.current = setTimeout(() => {
            onChange(nextValue || undefined);
            timer.current = null;
          }, 350);
        }}
      />
    </label>
  );
}
