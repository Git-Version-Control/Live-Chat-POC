import { User } from "@/types/user";

export type UserContextType = {
    user: User | null;
    setUser: (user: User | null) => void;
    isUserLoading: boolean;
    setIsUserLoading: () => null;
    isLoginInitiated: boolean;
    setIsLoginInitiated: (isLoginInitiated: boolean) => void;
}