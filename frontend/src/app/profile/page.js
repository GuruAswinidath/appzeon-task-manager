"use client";

import AppShell from "../../components/layout/AppShell";
import StatusBadge from "../../components/common/StatusBadge";
import { useAuth } from "../../context/AuthContext";

export default function ProfilePage() {
  const { user, logout } = useAuth();

  return (
    <AppShell>
      <div className="page-header">
        <h1 className="page-title">My Profile</h1>
      </div>

      {user && (
        <div className="card" style={{ maxWidth: 520 }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div>
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Full Name</div>
              <div style={{ fontWeight: 700, fontSize: "1.1rem" }}>{user.name}</div>
            </div>
            <div>
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Email</div>
              <div>{user.email}</div>
            </div>
            <div>
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Role</div>
              <StatusBadge value={user.role} />
            </div>
            <div>
              <div style={{ fontSize: "0.8rem", color: "#64748b" }}>Member Since</div>
              <div>{new Date(user.created_at).toLocaleDateString()}</div>
            </div>
            <div style={{ paddingTop: 10 }}>
              <button type="button" className="btn btn-danger btn-sm" onClick={logout}>
                Sign Out
              </button>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
