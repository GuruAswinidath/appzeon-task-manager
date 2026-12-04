"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import AppShell from "../../../components/layout/AppShell";
import LoadingSpinner from "../../../components/common/LoadingSpinner";
import ErrorBanner from "../../../components/common/ErrorBanner";
import StatusBadge from "../../../components/common/StatusBadge";
import { apiRequest } from "../../../services/api";

export default function ProjectDetailPage() {
  const { id } = useParams();
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    Promise.all([apiRequest(`/projects/${id}`), apiRequest(`/tasks?project_id=${id}&limit=50`)])
      .then(([projRes, taskRes]) => {
        if (!active) return;
        setProject(projRes);
        setTasks(taskRes.items || []);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [id]);

  return (
    <AppShell>
      {loading ? (
        <LoadingSpinner />
      ) : error ? (
        <ErrorBanner message={error} />
      ) : project ? (
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          <div className="page-header">
            <div>
              <Link href="/projects" style={{ fontSize: "0.85rem", color: "#4f46e5" }}>
                ← Back to Projects
              </Link>
              <h1 className="page-title" style={{ marginTop: 4 }}>{project.name}</h1>
            </div>
            <StatusBadge value={project.status} />
          </div>

          <div className="card">
            <p style={{ marginBottom: 12 }}>{project.description || "No description provided."}</p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 20, fontSize: "0.9rem", color: "#475569" }}>
              <div><strong>Manager:</strong> {project.manager ? project.manager.name : "Unassigned"}</div>
              <div><strong>Start:</strong> {project.start_date || "—"}</div>
              <div><strong>End:</strong> {project.end_date || "—"}</div>
            </div>
            <div style={{ marginTop: 14 }}>
              <strong style={{ fontSize: "0.9rem" }}>Team Developers:</strong>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 8 }}>
                {project.developers?.length ? (
                  project.developers.map((d) => (
                    <span key={d.id} className="badge badge-low">{d.name}</span>
                  ))
                ) : (
                  <span style={{ color: "#64748b", fontSize: "0.88rem" }}>No developers assigned</span>
                )}
              </div>
            </div>
          </div>

          <div className="card">
            <h2 style={{ fontSize: "1.1rem", marginBottom: 12 }}>Project Tasks ({tasks.length})</h2>
            {tasks.length === 0 ? (
              <p style={{ color: "#64748b", fontSize: "0.9rem" }}>No tasks in this project yet.</p>
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Title</th>
                      <th>Assignee</th>
                      <th>Priority</th>
                      <th>Status</th>
                      <th>Due Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {tasks.map((t) => (
                      <tr key={t.id}>
                        <td>
                          <Link href={`/tasks/${t.id}`} style={{ color: "#4f46e5", fontWeight: 600 }}>
                            {t.title}
                          </Link>
                        </td>
                        <td>{t.assignee ? t.assignee.name : "Unassigned"}</td>
                        <td><StatusBadge value={t.priority} /></td>
                        <td><StatusBadge value={t.status} /></td>
                        <td>{t.due_date || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </AppShell>
  );
}
