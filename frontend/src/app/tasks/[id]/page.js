"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import AppShell from "../../../components/layout/AppShell";
import LoadingSpinner from "../../../components/common/LoadingSpinner";
import ErrorBanner from "../../../components/common/ErrorBanner";
import StatusBadge from "../../../components/common/StatusBadge";
import { useAuth } from "../../../context/AuthContext";
import { apiRequest } from "../../../services/api";

export default function TaskDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [task, setTask] = useState(null);
  const [comments, setComments] = useState([]);
  const [activity, setActivity] = useState([]);
  const [commentText, setCommentText] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [t, c, a] = await Promise.all([
        apiRequest(`/tasks/${id}`),
        apiRequest(`/tasks/${id}/comments`),
        apiRequest(`/tasks/${id}/activity`),
      ]);
      setTask(t);
      setComments(c);
      setActivity(a);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleStatusChange = async (newStatus) => {
    setError("");
    try {
      await apiRequest(`/tasks/${id}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status: newStatus }),
      });
      loadAll();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAddComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    setError("");
    try {
      await apiRequest(`/tasks/${id}/comments`, {
        method: "POST",
        body: JSON.stringify({ content: commentText.trim() }),
      });
      setCommentText("");
      loadAll();
    } catch (err) {
      setError(err.message);
    }
  };

  const availableStatuses =
    user?.role === "developer"
      ? ["Pending", "In Progress", "In Review"]
      : ["Pending", "In Progress", "In Review", "Completed"];

  return (
    <AppShell>
      {loading ? (
        <LoadingSpinner />
      ) : (
        <>
          <ErrorBanner message={error} />
          {task && (
            <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
              <div className="page-header">
                <div>
                  <Link href="/tasks" style={{ fontSize: "0.85rem", color: "#4f46e5" }}>
                    ← Back to Tasks
                  </Link>
                  <h1 className="page-title" style={{ marginTop: 4 }}>{task.title}</h1>
                </div>
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <StatusBadge value={task.priority} />
                  <StatusBadge value={task.status} />
                  {task.is_overdue && <StatusBadge value="overdue" />}
                </div>
              </div>

              <div className="card">
                <p style={{ marginBottom: 14 }}>{task.description || "No description provided."}</p>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 20, fontSize: "0.9rem", color: "#475569", marginBottom: 16 }}>
                  <div><strong>Project:</strong> {task.project_name || `#${task.project_id}`}</div>
                  <div><strong>Assignee:</strong> {task.assignee ? task.assignee.name : "Unassigned"}</div>
                  <div><strong>Start Date:</strong> {task.start_date || "—"}</div>
                  <div><strong>Due Date:</strong> {task.due_date || "—"}</div>
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                  <strong style={{ fontSize: "0.9rem" }}>Update Status:</strong>
                  {availableStatuses.map((s) => (
                    <button
                      key={s}
                      type="button"
                      className={`btn btn-sm ${task.status === s ? "btn-primary" : "btn-secondary"}`}
                      onClick={() => handleStatusChange(s)}
                      disabled={task.status === s}
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>

              <div className="charts-grid">
                <div className="card">
                  <h2 style={{ fontSize: "1.08rem", marginBottom: 12 }}>Comments ({comments.length})</h2>
                  <form onSubmit={handleAddComment} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
                    <input
                      className="input"
                      placeholder="Write a comment or progress update..."
                      value={commentText}
                      onChange={(e) => setCommentText(e.target.value)}
                    />
                    <button type="submit" className="btn btn-primary btn-sm">
                      Post
                    </button>
                  </form>
                  <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                    {comments.length === 0 ? (
                      <p style={{ color: "#64748b", fontSize: "0.88rem" }}>No comments yet.</p>
                    ) : (
                      comments.map((c) => (
                        <div key={c.id} style={{ padding: 12, background: "#f8fafc", borderRadius: 8, border: "1px solid #e2e8f0" }}>
                          <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem", color: "#64748b", marginBottom: 4 }}>
                            <strong>{c.author ? c.author.name : "User"}</strong>
                            <span>{new Date(c.created_at).toLocaleString()}</span>
                          </div>
                          <p style={{ fontSize: "0.9rem" }}>{c.content}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                <div className="card">
                  <h2 style={{ fontSize: "1.08rem", marginBottom: 12 }}>Activity History</h2>
                  <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                    {activity.length === 0 ? (
                      <p style={{ color: "#64748b", fontSize: "0.88rem" }}>No activity recorded.</p>
                    ) : (
                      activity.map((a) => (
                        <div key={a.id} style={{ fontSize: "0.86rem", paddingBottom: 8, borderBottom: "1px solid #f1f5f9" }}>
                          <div>
                            <strong>{a.actor ? a.actor.name : "System"}</strong> —{" "}
                            <span>{a.action.replace(/_/g, " ")}</span>
                            {a.old_value || a.new_value ? (
                              <span style={{ color: "#475569" }}>
                                {" "}({a.old_value || "None"} → {a.new_value || "None"})
                              </span>
                            ) : null}
                          </div>
                          <div style={{ fontSize: "0.76rem", color: "#64748b" }}>
                            {new Date(a.created_at).toLocaleString()}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </AppShell>
  );
}
