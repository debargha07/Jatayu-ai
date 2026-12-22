"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, Loader2 } from "lucide-react";
import { JatayuLogo } from "@/components/brand/JatayuLogo";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function RegisterPage() {
  const router = useRouter();
  const { setToken, setUser } = useAppStore();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    const cleanEmail = email.trim().toLowerCase();
    const cleanName = fullName.trim();

    if (!cleanEmail || !password || !cleanName) {
      setError("Please fill in all required fields.");
      setLoading(false);
      return;
    }

    try {
      const res = await api.register({
        email: cleanEmail,
        password,
        full_name: cleanName,
      });
      setToken(res.access_token);
      setUser(res.user);
      router.push("/onboarding");
    } catch (err: any) {
      setError(err.message || "Registration failed. Please check your network or try another email.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-cream text-ink flex items-center justify-center p-6 selection:bg-orchid selection:text-ink">
      <div className="w-full max-w-md card-editorial bg-white p-8 sm:p-10 rounded-[28px] border-2 border-ink shadow-float space-y-6">
        <div className="text-center space-y-2">
          <Link href="/" className="inline-block mb-2">
            <JatayuLogo variant="full" size="lg" />
          </Link>
          <h1 className="font-heading font-extrabold text-xl text-ink">
            Create your JATAYU Account
          </h1>
          <p className="text-xs text-ink-muted font-serif italic">
            "Go beyond papers. Discover possibilities."
          </p>
        </div>

        {error && (
          <div className="rounded-[16px] border-2 border-ink bg-[#FAF4EA] p-3 text-xs text-ink font-semibold">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-ink mb-1.5">Full Name</label>
            <input
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Dr. Jennifer Vance"
              className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-semibold focus:border-orchid focus:outline-none"
              required
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-ink mb-1.5">Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="scholar@university.edu"
              className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-semibold focus:border-orchid focus:outline-none"
              required
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-ink mb-1.5">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-semibold focus:border-orchid focus:outline-none"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="btn-ink w-full py-3 text-xs font-bold shadow-elevated flex items-center justify-center gap-2"
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin text-orchid" /> : <span>Start Researching</span>}
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </form>

        <div className="text-center text-xs text-ink-muted">
          Already have an account?{" "}
          <Link href="/login" className="font-bold text-ink hover:text-orchid-dark underline underline-offset-2">
            Sign In
          </Link>
        </div>
      </div>
    </div>
  );
}
