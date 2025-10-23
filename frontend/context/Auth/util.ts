// import { loginWidget } from "@/api/widget";
import { AxiosError } from "axios";
import { getUser, login } from "@/services/user";
import axiosPrivateInstance, { getBaseURL } from "@/lib/htttp";

import { keycloakManager } from "@/lib/keycloak";
import { User } from "@/types/user";
import { LanguageCode } from "../Language/types";
import axios from "axios";


export const checkUserInStorage = async () => {
    try {
        const storedUser = localStorage.getItem("user");
        if (storedUser) {
            const parsedUser: User = JSON.parse(storedUser);

            // Validate that the user object has required properties
            if (
                parsedUser &&
                (parsedUser.userId || parsedUser.userEmail) &&
                parsedUser.role
            ) {
                // Check if user is still valid (if validUntil is set)
                if (parsedUser.validUntil) {
                    const validUntil = new Date(parsedUser.validUntil);
                    const now = new Date();

                    if (now > validUntil) {
                        localStorage.removeItem("user");
                        return false
                    }
                }

                return true
            } else {
                localStorage.removeItem("user");
                return false
            }
        } else {
            return false
        }
    } catch (error) {
        console.error("Error parsing stored user data:", error);
        // Clear invalid data
        localStorage.removeItem("user");
        return false
    }
};

export const widgetAuthentication = async (
    queryParams: { t: string; uid: string },
): Promise<{ access_token: string; user: User }> => {
    try {
        const widget_auth_token = queryParams.t;
        const uid = queryParams.uid;

        if (!widget_auth_token || !uid) {
            console.error(
                "[Auth] Missing required widget authentication parameters"
            );
            throw new Error("Missing required authentication parameters");
        }
        // create axios instance with base URL without credentials
        const axiosInstance = axios.create({
            baseURL: getBaseURL(),
            withCredentials: false, // No credentials needed for widget login
        });

        // const widgetLoginResponse = await loginWidget(
        //     axiosInstance,
        //     widget_auth_token,
        //     uid
        // );

        // dummy response for testing
        const widgetLoginResponse = {
            access_token: "dummy_access_token",
            user_email_for_ticket_creation: "dummy_user_email@example.com",
            user_id: "dummy_user_id",
            role: "USER",
            product_id: 1,
            lang_culture_code: "en-US",
            title: "Dummy User",
        } // Replace with actual type if available

        const { access_token } = widgetLoginResponse;
        if (!widgetLoginResponse.user_email_for_ticket_creation) {
            console.error("[Auth] Missing user email in widget login response");
            throw new Error("Missing user email in widget login response");
        }
        const user = {
            userEmail: widgetLoginResponse.user_email_for_ticket_creation,
            userId: widgetLoginResponse.user_id,
            isWidgetUser: true,
            role: widgetLoginResponse.role,
            productId: widgetLoginResponse.product_id,
            widgetUserDetails: {
                languageCultureCode: widgetLoginResponse.lang_culture_code,
                title: widgetLoginResponse.title,
                role: widgetLoginResponse.role,
            },
            products: []
        } as User;


        localStorage.setItem('preferred-language', widgetLoginResponse.lang_culture_code as LanguageCode);

        axiosPrivateInstance.defaults.headers.common[
            "Authorization"
        ] = `Bearer ${access_token}`;

        // Keep query parameters in URL
        return { access_token, user };
    } catch (error) {
        console.error("[Auth] Widget authentication error:", error);
        // Extract error details from HTTP exception
        const axiosError = error as AxiosError<{ detail: string }>;
        const errorDetail = axiosError?.response?.data?.detail || "Unknown error";

        // Check if it's a token expired error
        const isTokenExpired =
            errorDetail.includes("Token has expired") ||
            errorDetail.includes("token has expired");

        // if (!isTokenExpired) {
        //     // Only redirect for non-token-expiration errors
        //     window.location.href = window.location.origin + "/login";
        // }
        throw error
    }
};

// Standard authentication function
export const standardAuthentication = async (
): Promise<{ access_token: string; user: User }> => {
    try {

        const keyCloakSession = await keycloakManager.getKeycloakSession();

        if (keyCloakSession) {
            // Set the bearer in the axios instance
            axiosPrivateInstance.defaults.headers.common[
                "Authorization"
            ] = `Bearer ${keyCloakSession.token}`;
        } else {
            console.error("[Auth] Keycloak user email is undefined");
            throw new Error("Keycloak user email is undefined");
        }

        // Get token from backend (which uses auth_token from Keycloak)
        const tokenResponse = await axiosPrivateInstance.post("/auth/token");
        const { access_token } = tokenResponse.data;

        // Set access token to axios instance
        axiosPrivateInstance.defaults.headers.common[
            "Authorization"
        ] = `Bearer ${access_token}`;
        const userResponse = await login(access_token);

        if (!userResponse) {
            console.error("[Auth] User response is undefined or null");
            throw new Error("User response is undefined or null");
        }

        const user = {
            userId: userResponse.user_id,
            userEmail: userResponse.user_email,
            tenantId: userResponse.tenant_id,
            role: userResponse.role,
            validFrom: userResponse.valid_from,
            tenantName: userResponse.tenant_name,
            products: userResponse.products?.map((p) => { return { productId: p.product_id, productName: p.product_name } }) || [],
        } as User;

        return { access_token, user };
    } catch (error) {
        console.error("[Auth] Standard authentication error:", error);
        throw error;
    }
};