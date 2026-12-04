"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "../../services/api";
import LoadingSpinner from "../common/LoadingSpinner";
import ErrorBanner from "../common/ErrorBanner";
import TaskStatusChart from "../charts/TaskStatusChart";
import TaskPriorityChart from "../charts/TaskPriorityChart";

export default function DashboardView({ endpoint, title }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    apiRequest(endpoint)
      .then((data) => {
        if (active) setStats(data);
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
  }, [endpoint]);

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorBanner message={error} />;
  if (!stats) return null;

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">{title}</h1>
        <span className="badge badge-active">Completion: {stats.completion_percentage}%</span>
      </div>

      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Total Projects</div>
          <div className="kpi-value">{stats.total_projects}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Total Tasks</div>
          <div className="kpi-value">{stats.total_tasks}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending</div>
          <div className="kpi-value">{stats.pending_tasks}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">In Progress</div>
          <div className="kpi-value" style={{ color: "#0ea5e9" }}>{stats.in_progress_tasks}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Completed</div>
          <div className="kpi-value" style={{ color: "#10b981" }}>{stats.completed_tasks}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Overdue</div>
          <div className="kpi-value" style={{ color: "#ef4444" }}>{stats.overdue_tasks}</div>
        </div>
      </div>

      <div className="charts-grid">
        <TaskStatusChart items={stats.status_breakdown} />
        <TaskPriorityChart items={stats.priority_breakdown} />
      </div>
    </div>
  );
}
