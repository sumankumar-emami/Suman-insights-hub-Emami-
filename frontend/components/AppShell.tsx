"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";

const navigation = [
  { label: "Home", href: "/" },
  { label: "Sales", href: "/sales" },
  { label: "Dashboard", href: "/dashboard", placeholder: true },
  { label: "Login", href: "/login", placeholder: true },
];

export function AppShell({ children }: Readonly<{ children: ReactNode }>) {
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex min-h-16 max-w-[1600px] items-center justify-between px-4 md:px-8">
          <Link
            href="/sales"
            className="text-lg font-bold tracking-tight text-emami-ink"
          >
            Emami Insights Hub
          </Link>
          <div className="flex items-center gap-4">
            <span className="hidden text-sm text-slate-600 sm:inline">
              Sales insights
            </span>
            <button
              type="button"
              className="rounded-md border border-slate-300 px-3 py-2 text-sm font-medium md:hidden"
              aria-expanded={menuOpen}
              aria-controls="primary-navigation"
              onClick={() => setMenuOpen((open) => !open)}
            >
              {menuOpen ? "Close" : "Menu"}
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto flex min-h-[calc(100vh-4rem)] max-w-[1600px] flex-col md:flex-row">
        <aside
          className={`${menuOpen ? "block" : "hidden"} w-full shrink-0 border-b border-slate-200 bg-white p-4 md:block md:w-60 md:border-b-0 md:border-r md:p-6`}
        >
          <nav id="primary-navigation" aria-label="Main navigation">
            <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
              Workspace
            </p>
            <ul className="space-y-1">
              {navigation.map((item) => {
                const active = pathname === item.href;
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      aria-current={active ? "page" : undefined}
                      onClick={() => setMenuOpen(false)}
                      className={`flex items-center justify-between rounded-md px-3 py-2.5 text-sm font-medium ${
                        active
                          ? "bg-emerald-50 text-emami-green"
                          : "text-slate-700 hover:bg-slate-100"
                      }`}
                    >
                      {item.label}
                      {item.placeholder && (
                        <span className="text-xs font-normal text-slate-500">
                          Soon
                        </span>
                      )}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </nav>
        </aside>

        <main
          id="main-content"
          tabIndex={-1}
          className="min-w-0 flex-1 px-4 py-6 md:px-8 md:py-10"
        >
          {children}
        </main>
      </div>
    </div>
  );
}
