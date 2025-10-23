"use client";
import React from "react";
import { useLogout } from "@/context/Auth/hooks";
import { useUser } from "@/context/User";
import { Button } from "../ui/button";
import {
  DropdownMenu,
  DropdownMenuTrigger,
  DropdownMenuContent,
  DropdownMenuItem,
} from "../ui/dropdown-menu";
import { useRouter, usePathname } from "next/navigation";

function Header() {
  const { logout } = useLogout();
  const { user } = useUser();
  const router = useRouter();
  const pathname = usePathname();
  const handleLogin = () => {
    if (pathname !== "/login") {
      router.push("/login");
    }
  };

  return (
    <header className="flex items-center justify-between p-4 bg-primary text-primary-foreground shadow-md">
      <h1 className="text-lg font-bold">EG AI COE - Live Support</h1>
      {user ? (
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" className="text-sm">
              Welcome, {user.userEmail}
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onClick={logout}>Logout</DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      ) : (
        <Button
          variant="link"
          className="text-sm text-primary-foreground cursor-pointer"
          onClick={handleLogin}
        >
          Login
        </Button>
      )}
    </header>
  );
}

export default Header;
