"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import AppShell from "../../components/layout/AppShell";
import LoadingSpinner from "../../components/common/LoadingSpinner";
import ErrorBanner from "../../components/common/ErrorBanner";
import EmptyState from "../../components/common/EmptyState";
import Pagination from "../../components/common/Pagination";
import StatusBadge from "../../components/common/StatusBadge";
import { useAuth } from "../../context/AuthContext";
import { apiRequest } from "../../services/api";

export default function ProjectsPage() {
  const { user } = useAuth();
  const [data, setData] = useState({ items: [], total: 0, page: 1, pages: 1 });
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [managers, setManagers] = useState([]);
  const [developers, setDevelopers] = useState([]);
  const [form, setForm] = useState({
    name: "",
    description: "",
    status: "active",
    start_date: "",
    end_date: "",
    manager_id: "",
    developer_ids: [],
  });

  const fetchProjects = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams({ page: String(page), limit: "9" });
      if (search.trim()) params.set("search", search.trim());
      if (statusFilter) params.set("status", statusFilter);
      const res = await apiRequest(`/projects?${params.toString()}`);
      setData(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [page, search, statusFilter]);

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  useEffect(() => {
    if (user?.role === "admin") {
      apiRequest("/users?role=project_manager&limit=100")
        .then((res) => setManagers(res.items || []))
        .catch(() => {});
      apiRequest("/users?role=developer&limit=100")
        .then((res) => setDevelopers(res.items || []))
        .catch(() => {});
    }
  }, [user]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await apiRequest("/projects", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          start_date: form.start_date || null,
          end_date: form.end_date || null,
          manager_id: form.manager_id ? Number(form.manager_id) : null,
          developer_ids: form.developer_ids.map(Number),
        }),
      });
      setShowModal(false);
      setForm({
        name: "",
        description: "",
        status: "active",
        start_date: "",
        end_date: "",
        manager_id: "",
        developer_ids: [],
      });
      fetchProjects();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/projects/${id}`, { method: "DELETE" });
      fetchProjects();
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleDeveloper = (id) => {
    setForm((prev) => ({
      ...prev,
      developer_ids: prev.developer_ids.includes(id)
        ? prev.developer_ids.filter((d) => d !== id)
        : [...prev.developer_ids, id],
    }));
  };

  return (
    <AppShell>
      <div className="page-header">
        <h1 className="page-title">Projects</h1>
        {user?.role === "admin" && (
          <button type="button" className="btn btn-primary" onClick={() => setShowModal(true)}>
            + New Project
          </button>
        )}
      </div>

      <ErrorBanner message={error} />

      <div className="toolbar">
        <input
          className="input"
          placeholder="Search projects..."
          value={search}
          onChange={(e) => {
            setPage(1);
            setSearch(e.target.value);
          }}
        />
        <select
          className="select"
          value={statusFilter}
          onChange={(e) => {
            setPage(1);
            setStatusFilter(e.target.value);
          }}
        >
          <option value="">All Statuses</option>
          <option value="planned">Planned</option>
          <option value="active">Active</option>
          <option value="on_hold">On Hold</option>
          <option value="completed">Completed</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : data.items.length === 0 ? (
        <EmptyState title="No projects found" />
      ) : (
        <>
          <div className="cards-grid">
            {data.items.map((p) => (
              <div key={p.id} className="card" style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start", gap: 8 }}>
                  <Link href={`/projects/${p.id}`} style={{ fontWeight: 700, fontSize: "1.08rem", color: "#4f46e5" }}>
                    {p.name}
                  </Link>
                  <StatusBadge value={p.status} />
                </div>
                <p style={{ fontSize: "0.88rem", color: "#64748b", flex: 1 }}>
                  {p.description || "No description provided."}
                </p>
                <div style={{ fontSize: "0.82rem", color: "#475569" }}>
                  <div>Manager: {p.manager ? p.manager.name : "Unassigned"}</div>
                  <div>Developers: {p.developers?.length || 0}</div>
                  {p.end_date && <div>Target End: {p.end_date}</div>}
                </div>
                <div style={{ display: "flex", justifyContent: "space-between", paddingTop: 8 }}>
                  <Link href={`/projects/${p.id}`} className="btn btn-secondary btn-sm">
                    View Details
                  </Link>
                  {user?.role === "admin" && (
                    <button type="button" className="btn btn-danger btn-sm" onClick={() => handleDelete(p.id)}>
                      Delete
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
          <Pagination page={data.page} pages={data.pages} total={data.total} onPageChange={setPage} />
        </>
      )}

      {showModal && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <h2 style={{ marginBottom: 16 }}>Create Project</h2>
            <form onSubmit={handleCreate}>
              <div className="form-group">
                <label className="form-label">Project Name</label>
                <input
                  className="input"
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label className="form-label">Description</label>
                <textarea
                  className="textarea"
                  rows={3}
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                />
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <div className="form-group">
                  <label className="form-label">Start Date</label>
                  <input
                    type="date"
                    className="input"
                    value={form.start_date}
                    onChange={(e) => setForm({ ...form, start_date: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">End Date</label>
                  <input
                    type="date"
                    className="input"
                    value={form.end_date}
                    onChange={(e) => setForm({ ...form, end_date: e.target.value })}
                  />
                </div>
              </div>
              <div className="form-group">
                <label className="form-label">Project Manager</label>
                <select
                  className="select"
                  value={form.manager_id}
                  onChange={(e) => setForm({ ...form, manager_id: e.target.value })}
                >
                  <option value="">Unassigned</option>
                  {managers.map((m) => (
                    <option key={m.id} value={m.id}>{m.name}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Assign Developers</label>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                  {developers.map((d) => (
                    <label key={d.id} style={{ display: "flex", alignItems: "center", gap: 4, fontSize: "0.85rem" }}>
                      <input
                        type="checkbox"
                        checked={form.developer_ids.includes(d.id)}
                        onChange={() => toggleDeveloper(d.id)}
                      />
                      {d.name}
                    </label>
                  ))}
                </div>
              </div>
              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Create Project
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </AppShell>
  );
}
