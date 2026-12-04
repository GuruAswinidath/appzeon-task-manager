"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getDashboardPath, useAuth } from "../context/AuthContext";
import LoadingSpinner from "../components/common/LoadingSpinner";

export default function HomePage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading) {
      router.replace(user ? getDashboardPath(user.role) : "/login");
    }
  }, [user, loading, router]);

  return <LoadingSpinner label="Redirecting..." />;
}
