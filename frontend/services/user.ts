import axiosPrivateInstance from "@/lib/htttp";
import { paths } from "@/apiSchema";

export type UsersResponse = paths["/api/users"]["get"]["responses"]["200"]["content"]["application/json"]

export const getUsers = async () => {
    try {
        const response = await axiosPrivateInstance.get<UsersResponse>("/api/users");
        return response.data;
    } catch (error) {
        console.error("Error fetching users:", error);
        throw error;
    }
};

export const getUser = async (userId: string) => {
    try {
        const response = await axiosPrivateInstance.get(`/api/users/${userId}`);
        return response.data;
    } catch (error) {
        console.error("Error fetching user:", error);
        throw error;
    }
};

export const login = async (token: string) => {
    try {
        const response = await axiosPrivateInstance.post("/api/login", { token });
        return response.data;
    } catch (error) {
        console.error("Error during login:", error);
        throw error;
    }
}