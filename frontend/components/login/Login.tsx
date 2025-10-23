"use client";
import { useGlobalConfig } from "@/context/GlobalConfig/hook";
import { useUser } from "@/context/User";
import { getUsers } from "@/services/user";
import { useRouter } from "next/navigation";
import { useState, useEffect } from "react";
import { User } from "@/types/user";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  CardFooter,
} from "../ui/card";
import { Button } from "../ui/button";
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "../ui/select";
import { Label } from "../ui/label";

function Login() {
  const { globalConfig, updateConfig } = useGlobalConfig();
  const { user, setUser } = useUser();
  const router = useRouter();

  const [users, setUsers] = useState<User[]>([]);
  const [selectedUser, setSelectedUser] = useState<User | null>(null);
  const [roleFilter, setRoleFilter] = useState<"USER" | "CUSTOMER_SUPPORT">(
    "USER"
  );

  useEffect(() => {
    async function fetchUsers() {
      const response = await getUsers();
      const users_data: User[] = response.users.map((user) => ({
        userEmail: user.user_email,
        role: user.role || "USER", // Default to USER if role is not defined
        userId: user.user_id,
        products:
          user.products.map((product) => ({
            productId: product.product_id,
            productName: product.product_name,
          })) || [],
      }));
      setUsers(users_data);
    }
    fetchUsers();
  }, []);

  const handleLogin = () => {
    if (selectedUser) {
      setUser(selectedUser);
      if (selectedUser.role === "USER") {
        router.push("/user");
      } else if (selectedUser.role === "CUSTOMER_SUPPORT") {
        router.push("/agent");
      }
    }
  };

  const filteredUsers = users.filter((user) => user.role === roleFilter);

  return (
    <Card className="w-full max-w-md mx-auto p-6">
      <CardHeader>
        <CardTitle className="text-center text-xl font-bold">Login</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="roleFilter">Filter by Role</Label>
          <Select
            value={roleFilter}
            onValueChange={(value) =>
              setRoleFilter(value as "USER" | "CUSTOMER_SUPPORT")
            }
          >
            <SelectTrigger id="roleFilter">
              <SelectValue placeholder="Select role" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="USER">User</SelectItem>
              <SelectItem value="CUSTOMER_SUPPORT">Customer Support</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label htmlFor="userSelect">Select User</Label>
          <Select
            value={selectedUser?.userId || ""}
            onValueChange={(value) =>
              setSelectedUser(
                users.find((user) => user.userId === value) || null
              )
            }
          >
            <SelectTrigger id="userSelect">
              <SelectValue placeholder="Select a user" />
            </SelectTrigger>
            <SelectContent>
              {filteredUsers.map((user) => (
                <SelectItem
                  key={user.userId || "unknown"}
                  value={user.userId || "unknown"}
                >
                  {user.userEmail}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </CardContent>
      <CardFooter className="flex justify-end">
        <Button onClick={handleLogin} disabled={!selectedUser}>
          Login
        </Button>
      </CardFooter>
    </Card>
  );
}

export default Login;
