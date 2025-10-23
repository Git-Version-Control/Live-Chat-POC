import { useUser } from "@/context/User";
import React from "react";
import { useRouter, usePathname } from "next/navigation";
import { User } from "@/types/user";
import { DoorClosedLocked, LockIcon } from "lucide-react";

const AGENT_ROUTES = ["/agent"];

const USER_ROUTES = ["/user"];

const hasAccessToPage = (user: User, page: string) => {
  const isAgentRoute = AGENT_ROUTES.includes(page);
  const isUserRoute = USER_ROUTES.includes(page);

  if (isAgentRoute && user?.role !== "CUSTOMER_SUPPORT") {
    return false;
  }
  if (isUserRoute && user?.role !== "USER") {
    return false;
  }
  return true;
};

function ProtectedRoute({
  children,
  routes,
}: {
  children: React.ReactNode;
  routes?: string[];
}) {
  const { user } = useUser();
  const router = useRouter();
  const pathname = usePathname();

  const renderAuthError = (
    title: string,
    buttonText: string,
    destination: string,
    buttonColor: string
  ) => (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50 px-4">
      <div className="max-w-md w-full p-8 flex flex-col items-center bg-white rounded-lg shadow-lg text-center">
        {/* use lucide react icon */}
        <LockIcon className="h-16 w-16 text-gray-400 mb-4" />
        <h1 className="text-2xl font-bold text-gray-800 mb-4">{title}</h1>
        <p className="text-gray-600 mb-6">Please log in to continue.</p>
        <button
          className={`w-full py-2 px-4 ${buttonColor} cursor-pointer text-white rounded-md hover:opacity-90 transition-opacity focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500`}
          onClick={() => router.push(destination)}
        >
          {buttonText}
        </button>
      </div>
    </div>
  );

  if ((!user || !user.userId) && (!routes || routes.includes(pathname))) {
    return renderAuthError(
      "Authentication Required",
      "Go to Login",
      "/login",
      "bg-blue-600"
    );
  } else if (user && !hasAccessToPage(user, pathname)) {
    return renderAuthError(
      "Access Denied",
      "Return to Home",
      "/",
      "bg-red-600"
    );
  }

  return <>{children}</>;
}

export default ProtectedRoute;
