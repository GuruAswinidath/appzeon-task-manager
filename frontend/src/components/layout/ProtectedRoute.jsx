"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getDashboardPath, useAuth } from "../../context/AuthContext";
import LoadingSpinner from "../common/LoadingSpinner";

export default function ProtectedRoute({ children, allowedRoles }) {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading) {
      if (!user) {
        router.replace("/login");
      } else if (allowedRoles && !allowedRoles.includes(user.role)) {
        router.replace(getDashboardPath(user.role));
      }
    }
  }, [user, loading, allowedRoles, router]);

  if (loading || !user) {
    return <LoadingSpinner label="Checking session..." />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <LoadingSpinner label="Redirecting..." />;
  }

  return children;
}
