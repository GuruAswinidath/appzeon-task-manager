import AppShell from "../../../components/layout/AppShell";
import DashboardView from "../../../components/dashboard/DashboardView";

export default function DeveloperDashboardPage() {
  return (
    <AppShell allowedRoles={["developer", "project_manager", "admin"]}>
      <DashboardView endpoint="/dashboard/developer" title="Developer Dashboard" />
    </AppShell>
  );
}
