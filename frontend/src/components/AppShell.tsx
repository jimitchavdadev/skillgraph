"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import {
  Award,
  BarChart3,
  Briefcase,
  Compass,
  GitFork,
  Layers,
  LogIn,
  LogOut,
  Menu,
  Route,
  X,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: Compass },
  { href: "/taxonomy", label: "Skill Taxonomy", icon: Layers },
  { href: "/graph", label: "Prerequisite DAG", icon: GitFork },
  { href: "/evidence", label: "Evidence & Review", icon: Award },
  { href: "/roles", label: "Role Profiles", icon: Briefcase },
  { href: "/gap-analysis", label: "Gap Analysis", icon: BarChart3 },
  { href: "/learning-paths", label: "Learning Paths", icon: Route },
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-slate-50 text-slate-900">
      <header className="lg:hidden flex items-center justify-between px-4 py-3 bg-slate-950 text-white border-b border-slate-800">
        <Link href="/" className="font-bold tracking-tight text-lg flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-teal-400" />
          SkillGraph
        </Link>
        <button
          type="button"
          onClick={() => setMobileOpen((v) => !v)}
          aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
          className="p-2 rounded-lg hover:bg-slate-800 focus:outline-none focus:ring-2 focus:ring-teal-400"
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </header>

      <aside
        aria-label="Primary navigation"
        className={`${
          mobileOpen ? "block" : "hidden"
        } lg:block lg:w-64 lg:shrink-0 bg-slate-950 text-slate-100 border-r border-slate-800 flex flex-col justify-between`}
      >
        <div className="p-5 space-y-6">
          <Link href="/" className="hidden lg:flex items-center gap-2.5 font-bold text-xl tracking-tight text-white">
            <span className="h-3 w-3 rounded-full bg-teal-400 shadow-sm shadow-teal-400/50" />
            SkillGraph
          </Link>
          <p className="text-xs uppercase tracking-wider text-slate-400 font-semibold">
            Skills Intelligence
          </p>
          <nav className="space-y-1">
            {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
              const active = pathname === href;
              return (
                <Link
                  key={href}
                  href={href}
                  onClick={() => setMobileOpen(false)}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    active
                      ? "bg-teal-500/15 text-teal-300 border border-teal-500/30"
                      : "text-slate-300 hover:bg-slate-900 hover:text-white"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" aria-hidden="true" />
                  <span>{label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="p-4 border-t border-slate-800 bg-slate-900/50">
          {user ? (
            <div className="space-y-3">
              <div>
                <p className="text-sm font-semibold text-white truncate">{user.full_name}</p>
                <p className="text-xs text-slate-400 truncate">{user.email}</p>
                <span className="inline-block mt-1.5 px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide rounded bg-teal-500/20 text-teal-300">
                  {user.role}
                </span>
              </div>
              <button
                type="button"
                onClick={logout}
                className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 transition-colors"
              >
                <LogOut className="w-3.5 h-3.5" aria-hidden="true" />
                Sign out
              </button>
            </div>
          ) : (
            <Link
              href="/login"
              onClick={() => setMobileOpen(false)}
              className="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-lg text-sm font-semibold bg-teal-600 hover:bg-teal-500 text-white transition-colors"
            >
              <LogIn className="w-4 h-4" aria-hidden="true" />
              Sign in
            </Link>
          )}
        </div>
      </aside>

      <main className="flex-1 min-w-0 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
        {children}
      </main>
    </div>
  );
}
