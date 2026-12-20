"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { UserRole } from "@/lib/types";

const DEMO_ACCOUNTS = [
  { label: "Learner (Maya Lin)", email: "maya.learner@skillgraph.dev", pass: "Learner123!" },
  { label: "Assessor (Dr. Alex Rivera)", email: "alex.assessor@skillgraph.dev", pass: "Assessor123!" },
  { label: "Admin (Jordan Vance)", email: "jordan.admin@skillgraph.dev", pass: "Admin123!" },
];

export default function LoginPage() {
  const router = useRouter();
  const { login, register } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [title, setTitle] = useState("Software Engineer");
  const [role, setRole] = useState<UserRole>("learner");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(email, password);
      } else {
        await register({ email, password, full_name: fullName, role, title });
      }
      router.push("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Authentication failed.");
    } finally {
      setSubmitting(false);
    }
  }

  async function quickDemoLogin(demoEmail: string, demoPass: string) {
    setError(null);
    setSubmitting(true);
    try {
      await login(demoEmail, demoPass);
      router.push("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Demo login failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="max-w-lg mx-auto py-8 space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between">
          <h1 className="text-xl font-bold text-slate-900">
            {mode === "login" ? "Sign in to SkillGraph" : "Create SkillGraph Account"}
          </h1>
          <button
            type="button"
            onClick={() => setMode(mode === "login" ? "register" : "login")}
            className="text-xs font-semibold text-teal-700 hover:underline"
          >
            {mode === "login" ? "Need an account?" : "Already registered?"}
          </button>
        </div>

        {error && (
          <div role="alert" className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-800">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === "register" && (
            <>
              <label className="block text-sm font-medium text-slate-700">
                Full Name
                <input
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <div className="grid grid-cols-2 gap-3">
                <label className="block text-sm font-medium text-slate-700">
                  Role
                  <select
                    value={role}
                    onChange={(e) => setRole(e.target.value as UserRole)}
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
                  >
                    <option value="learner">Learner</option>
                    <option value="assessor">Assessor</option>
                  </select>
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Title
                  <input
                    required
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </label>
              </div>
            </>
          )}

          <label className="block text-sm font-medium text-slate-700">
            Email
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@skillgraph.dev"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="block text-sm font-medium text-slate-700">
            Password
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-2.5 rounded-xl bg-teal-600 hover:bg-teal-500 text-white font-semibold text-sm disabled:opacity-60"
          >
            {submitting
              ? "Authenticating..."
              : mode === "login"
              ? "Sign in"
              : "Create Account"}
          </button>
        </form>
      </div>

      <div className="bg-slate-100 rounded-2xl border border-slate-200 p-5 space-y-3">
        <p className="text-xs font-bold uppercase tracking-wider text-slate-600">
          Seeded Demo Accounts (Local Evaluation Only)
        </p>
        <div className="grid grid-cols-1 gap-2">
          {DEMO_ACCOUNTS.map((acc) => (
            <button
              key={acc.email}
              type="button"
              disabled={submitting}
              onClick={() => quickDemoLogin(acc.email, acc.pass)}
              className="flex items-center justify-between px-3.5 py-2.5 rounded-xl bg-white border border-slate-200 hover:border-teal-400 text-left text-xs transition-colors"
            >
              <span className="font-semibold text-slate-800">{acc.label}</span>
              <span className="font-mono text-slate-500">{acc.email}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
