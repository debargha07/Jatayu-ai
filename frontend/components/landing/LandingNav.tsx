"use client";

import React, { useState } from "react";
import Link from "next/link";
import { JatayuLogo } from "@/components/brand/JatayuLogo";
import { Menu, X, ArrowRight } from "lucide-react";

export function LandingNav() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 w-full bg-cream/90 backdrop-blur-md border-b-2 border-ink">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-20 flex items-center justify-between">
        {/* Left: Brand Logo & Wordmark */}
        <Link href="/" className="group flex items-center gap-2">
          <JatayuLogo variant="full" size="md" />
        </Link>

        {/* Center: Desktop Navigation Links */}
        <nav className="hidden md:flex items-center gap-8 font-heading text-xs font-bold text-ink">
          <Link
            href="#hero"
            className="hover:text-orchid-dark transition-colors py-1 relative after:content-[''] after:absolute after:bottom-0 after:left-0 after:w-0 after:h-0.5 after:bg-orchid hover:after:w-full after:transition-all"
          >
            About
          </Link>
          <Link
            href="#features"
            className="hover:text-orchid-dark transition-colors py-1 relative after:content-[''] after:absolute after:bottom-0 after:left-0 after:w-0 after:h-0.5 after:bg-orchid hover:after:w-full after:transition-all"
          >
            Features
          </Link>
          <Link
            href="#how-it-works"
            className="hover:text-orchid-dark transition-colors py-1 relative after:content-[''] after:absolute after:bottom-0 after:left-0 after:w-0 after:h-0.5 after:bg-orchid hover:after:w-full after:transition-all"
          >
            How it works
          </Link>
          <Link
            href="/discover"
            className="hover:text-orchid-dark transition-colors py-1 flex items-center gap-1.5"
          >
            <span>Explore</span>
            <span className="w-1.5 h-1.5 rounded-full bg-orchid animate-pulse" />
          </Link>
        </nav>

        {/* Right: Auth Action Pills */}
        <div className="hidden md:flex items-center gap-3">
          <Link
            href="/login"
            className="btn-outline-ink px-5 py-2 text-xs font-bold hover:border-orchid-dark transition-all"
          >
            Log in
          </Link>
          <Link
            href="/register"
            className="btn-orchid px-5 py-2 text-xs font-bold flex items-center gap-1.5 border-2 border-ink shadow-sm hover:scale-105 transition-transform"
          >
            <span>Sign up</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {/* Mobile Hamburger Button */}
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="md:hidden p-2 rounded-full border-2 border-ink bg-white text-ink"
          aria-label="Toggle navigation"
        >
          {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div className="md:hidden border-b-2 border-ink bg-cream p-5 space-y-4 animate-in slide-in-from-top-2">
          <nav className="flex flex-col gap-3 font-heading text-sm font-bold text-ink">
            <Link
              href="#hero"
              onClick={() => setMobileMenuOpen(false)}
              className="py-1 hover:text-orchid-dark"
            >
              About
            </Link>
            <Link
              href="#features"
              onClick={() => setMobileMenuOpen(false)}
              className="py-1 hover:text-orchid-dark"
            >
              Features
            </Link>
            <Link
              href="#how-it-works"
              onClick={() => setMobileMenuOpen(false)}
              className="py-1 hover:text-orchid-dark"
            >
              How it works
            </Link>
            <Link
              href="/discover"
              onClick={() => setMobileMenuOpen(false)}
              className="py-1 text-orchid-dark flex items-center gap-1.5"
            >
              <span>Explore Literature</span>
              <span className="w-2 h-2 rounded-full bg-orchid" />
            </Link>
          </nav>

          <div className="pt-3 border-t border-cream-border flex flex-col gap-2.5">
            <Link
              href="/login"
              onClick={() => setMobileMenuOpen(false)}
              className="btn-outline-ink text-center py-2 text-xs font-bold w-full"
            >
              Log in
            </Link>
            <Link
              href="/register"
              onClick={() => setMobileMenuOpen(false)}
              className="btn-ink text-center py-2.5 text-xs font-bold w-full"
            >
              Sign up
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}

