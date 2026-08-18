"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  BookOpen,
  CandlestickChart,
  Globe,
  LayoutDashboard,
  LineChart,
  Newspaper,
  PieChart,
  Radio,
  Settings,
} from "lucide-react";
import type { JSX, ReactNode } from "react";

import { cn } from "@/lib/cn";

interface NavItem {
  href: string;
  label: string;
  icon: typeof LayoutDashboard;
}

const NAV: NavItem[] = [
  { href: "/", label: "Command", icon: LayoutDashboard },
  { href: "/quotes", label: "Quotes", icon: Radio },
  { href: "/portfolio", label: "Portfolio", icon: PieChart },
  { href: "/macro", label: "Macro", icon: Globe },
  { href: "/events", label: "Events", icon: Newspaper },
  { href: "/research", label: "Research", icon: BookOpen },
  { href: "/backtest", label: "Backtest", icon: Activity },
  { href: "/project", label: "Project", icon: LineChart },
  { href: "/trades", label: "Trades", icon: CandlestickChart },
  { href: "/settings", label: "Settings", icon: Settings },
];

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps): JSX.Element {
  const pathname = usePathname();

  return (
    <div className="min-h-dvh bg-background text-foreground">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:bg-surface-raised focus:px-3 focus:py-2"
      >
        Skip to main content
      </a>
      <div className="mx-auto flex max-w-[1440px] flex-col lg:flex-row">
        <header className="border-b border-border lg:hidden">
          <div className="flex items-center justify-between px-4 py-3">
            <p className="text-sm font-semibold tracking-wide">Aegis</p>
            <p className="text-xs text-muted">Paper desk</p>
          </div>
          <nav aria-label="Primary" className="flex gap-1 overflow-x-auto px-2 pb-2">
            {NAV.map((item) => (
              <NavLink key={item.href} item={item} active={pathname === item.href} compact />
            ))}
          </nav>
        </header>
        <aside className="sticky top-0 hidden h-dvh w-56 shrink-0 border-r border-border p-4 lg:block">
          <p className="text-sm font-semibold tracking-wide">Aegis</p>
          <p className="mt-1 text-xs text-muted">Systematic paper desk</p>
          <nav aria-label="Primary" className="mt-8 flex flex-col gap-1">
            {NAV.map((item) => (
              <NavLink key={item.href} item={item} active={pathname === item.href} />
            ))}
          </nav>
        </aside>
        <main id="main" className="min-w-0 flex-1 px-4 py-6 sm:px-6 lg:px-8">
          {children}
        </main>
      </div>
    </div>
  );
}

interface NavLinkProps {
  item: NavItem;
  active: boolean;
  compact?: boolean;
}

function NavLink({ item, active, compact = false }: NavLinkProps): JSX.Element {
  const Icon = item.icon;
  return (
    <Link
      href={item.href}
      aria-current={active ? "page" : undefined}
      className={cn(
        "inline-flex min-h-11 cursor-pointer items-center gap-2 px-3 text-sm transition-colors duration-200",
        compact ? "whitespace-nowrap" : "w-full",
        active
          ? "bg-surface-raised text-foreground"
          : "text-muted hover:bg-surface hover:text-foreground",
      )}
    >
      <Icon className="size-4 shrink-0" aria-hidden="true" />
      {item.label}
    </Link>
  );
}
