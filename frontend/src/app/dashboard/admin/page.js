import AppShell from "../../../components/layout/AppShell";
import DashboardView from "../../../components/dashboard/DashboardView";

export default function AdminDashboardPage() {
  return (
    <AppShell allowedRoles={["admin"]}>
      <DashboardView endpoint="/dashboard/admin" title="Admin Dashboard" />
    </AppShell>
  );
}
