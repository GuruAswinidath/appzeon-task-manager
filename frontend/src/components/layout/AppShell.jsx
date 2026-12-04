"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { getDashboardPath, useAuth } from "../../context/AuthContext";
import ProtectedRoute from "./ProtectedRoute";

export default function AppShell({ children, allowedRoles }) {
  const { user, logout } = useAuth();
  const pathname = usePathname();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navItems = user
    ? [
        { label: "Dashboard", href: getDashboardPath(user.role) },
        { label: "Projects", href: "/projects" },
        { label: "Tasks", href: "/tasks" },
        ...(user.role === "admin" ? [{ label: "Users", href: "/users" }] : []),
        { label: "Profile", href: "/profile" },
      ]
    : [];

  return (
    <ProtectedRoute allowedRoles={allowedRoles}>
      <div className="app-shell">
        <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
          <div className="sidebar-logo">Appzeon</div>
          <nav className="sidebar-nav">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={`nav-link ${pathname.startsWith(item.href) ? "active" : ""}`}
                onClick={() => setSidebarOpen(false)}
              >
                {item.label}
              </Link>
            ))}
          </nav>
          <button type="button" className="btn btn-secondary btn-sm" onClick={logout}>
            Sign Out
          </button>
        </aside>

        <div className="main-area">
          <header className="topbar">
            <div className="topbar-left">
              <button
                type="button"
                className="mobile-menu-btn"
                onClick={() => setSidebarOpen((prev) => !prev)}
                aria-label="Toggle navigation"
              >
                ☰
              </button>
              <span style={{ fontWeight: 600, fontSize: "0.95rem" }}>
                Project & Team Management
              </span>
            </div>
            {user && (
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <span style={{ fontSize: "0.88rem", color: "#475569" }}>
                  {user.name} ({user.role.replace("_", " ")})
                </span>
              </div>
            )}
          </header>

          <main className="page-content">{children}</main>
        </div>
      </div>
    </ProtectedRoute>
  );
}
