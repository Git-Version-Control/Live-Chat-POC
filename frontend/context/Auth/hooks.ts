import { useContext, useEffect, useRef } from "react";
import { usePathname, useRouter } from "next/navigation";
import { AuthContext } from ".";
import { UserContext, useUser } from "../User";
import { LanguageContext } from "../Language";
import { LanguageCode } from "../Language/types";
import { standardAuthentication, widgetAuthentication } from "./util";
import { User } from "@/types/user";


// Hook for getting authenticated user info
export function useAuth() {
    const { accessToken, storeAccessToken } = useContext(AuthContext);
    const { user } = useContext(UserContext);

    // currently user and accesstoken are seperate, but we can combine them
    // in the future if needed
    const isAuthenticated = !!accessToken && !!user;
    const setAccessToken = (token: string) => {
        storeAccessToken(token);
    }


    return { user, accessToken, isAuthenticated, setAccessToken };
}

// Hook for handling login functionality
export function useLogin() {
    const { accessToken, storeAccessToken, isLoggingIn, setIsLoggingIn } =
        useContext(AuthContext);
    const { setUser, user } = useContext(UserContext);
    const { setLanguageCultureCode } = useContext(LanguageContext);

    const pathname = usePathname();

    // Use a ref to store query parameters safely ( for widget authentication )
    const authParamsRef = useRef<{ t: string; uid: string }>({ t: "", uid: "" });

    useEffect(() => {
        if (typeof window !== 'undefined') {
            const params = new URLSearchParams(window.location.search);
            authParamsRef.current = {
                t: params.get("t") || "",
                uid: params.get("uid") || ""
            };
        }
    }, []);

    // Main login function that decides which auth flow to use
    const authenticate = async (): Promise<{ access_token: string; user: User }> => {
        if (pathname === "/widget") {
            return await widgetAuthentication({
                t: authParamsRef.current.t,
                uid: authParamsRef.current.uid
            });
        }
        return await standardAuthentication();
    };

    const login = () => {
        if (isLoggingIn || accessToken) {
            return;
        }

        setIsLoggingIn(true);
    }

    // Effect to trigger login when needed ( if not already logged in and isLoggingIn is set to true )
    useEffect(() => {
        if (!isLoggingIn || accessToken) {
            return;
        }

        authenticate()
            .then((data) => {
                storeAccessToken(data.access_token);
                setUser(data.user);
                if (typeof window !== 'undefined') {
                    localStorage.setItem("user", JSON.stringify(data.user));
                }
                const userLanguageCultureCode = data.user?.isWidgetUser
                    ? data.user.widgetUserDetails?.languageCultureCode
                    : data.user.languageCultureCode;
                setLanguageCultureCode(userLanguageCultureCode as LanguageCode);
            })
            .catch((error) => {
                console.error("[Auth] Error during login process:", error);
            })
            .finally(() => {
                setIsLoggingIn(false);
            });
    }, [accessToken, storeAccessToken, isLoggingIn, authenticate, setUser, setLanguageCultureCode, setIsLoggingIn]);

    return { login, isLoggingIn, isAuthenticated: !!accessToken && !!user };
}

export function useLogout() {
    const { setUser } = useUser();
    const router = useRouter();

    const logout = () => {
        if (typeof window !== 'undefined') {
            localStorage.removeItem("user");
        }

        setUser(null);
        router.push("/login");
    }

    return { logout };
}
