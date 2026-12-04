import AppShell from "../../../components/layout/AppShell";
import DashboardView from "../../../components/dashboard/DashboardView";

export default function ManagerDashboardPage() {
  return (
    <AppShell allowedRoles={["project_manager", "admin"]}>
      <DashboardView endpoint="/dashboard/manager" title="Project Manager Dashboard" />
    </AppShell>
  );
}
