import Keycloak from "keycloak-js";

// Constants
const KEYCLOAK_SESSION_KEY = 'keycloakSession';
const TOKEN_REFRESH_INTERVAL = 4 * 60 * 1000; // 4 minutes in milliseconds
const LOCALHOST_CLIENT_ID = 'localhost';
const LOGOUT_REDIRECT_URI = '/login?loggedOut=true';

// Types
interface StoredKeycloakSession {
    token: string;
    refreshToken: string;
    timeSkew: number;
    authenticated: boolean;
}

class KeycloakManager {
    private static instance: KeycloakManager;
    private keycloakInstance: Keycloak | null = null;
    private refreshInterval: NodeJS.Timeout | null = null;

    private constructor() { }

    static getInstance(): KeycloakManager {
        if (!KeycloakManager.instance) {

            KeycloakManager.instance = new KeycloakManager();
        }
        return KeycloakManager.instance;
    }

    private getClientId(): string {
        // Check if window is available (client-side)
        if (typeof window === 'undefined') {
            return process.env.NEXT_PUBLIC_KEYCLOAK_CLIENT_ID || '';
        }

        const host = window.location.host;

        // Special handling for localhost development
        if (host.includes('localhost') || host.includes('127.0.0.1')) {
            return LOCALHOST_CLIENT_ID;
        }

        // Extract the domain parts
        const parts = host.split('.');

        if (parts.length >= 2) {
            // Get the second-to-last part, which should be the main domain name without the TLD
            return parts[parts.length - 2];
        }

        return host;
    }

    private getKeycloakConfig() {
        return {
            url: process.env.NEXT_PUBLIC_KEYCLOAK_URL || "",
            realm: process.env.NEXT_PUBLIC_KEYCLOAK_REALM || "",
            clientId: this.getClientId(),
        };
    }

    getKeycloakInstance(): Keycloak {
        if (!this.keycloakInstance) {
            this.keycloakInstance = new Keycloak(this.getKeycloakConfig());
        }
        return this.keycloakInstance;
    }

    async getKeycloakSession(): Promise<Keycloak | null> {
        try {
            const kc = this.getKeycloakInstance();

            const session = this.getStoredSession();
            if (session) {
                return session;
            }

            if (!kc.authenticated) {
                const authenticated = await kc.init({
                    onLoad: "login-required",
                    flow: "standard",
                    redirectUri: window.location.origin + "/login"
                });

                if (!authenticated) {
                    await kc.login();
                    return kc;
                }
            }

            this.startTokenRefresh(kc);
            return kc;
        } catch (error) {
            console.error("Keycloak init error:", error);
            return null;
        }
    }

    private startTokenRefresh(kc: Keycloak): void {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }

        this.refreshInterval = setInterval(async () => {
            try {
                await kc.updateToken(30);
                this.updateSession(kc);
            } catch (error) {
                console.error("Token refresh failed:", error);
                this.removeSession();
            }
        }, TOKEN_REFRESH_INTERVAL);
    }

    saveSession(kc: Keycloak): void {
        if (typeof window === 'undefined') return;

        const sessionData: StoredKeycloakSession = {
            token: kc.token || '',
            refreshToken: kc.refreshToken || '',
            timeSkew: kc.timeSkew || 0,
            authenticated: kc.authenticated || false,
        };

        localStorage.setItem(KEYCLOAK_SESSION_KEY, JSON.stringify(sessionData));
    }

    removeSession(): void {
        if (typeof window === 'undefined') return;

        localStorage.removeItem(KEYCLOAK_SESSION_KEY);

        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }

    updateSession(kc: Keycloak): void {
        if (typeof window === 'undefined') return;

        const existingSession = localStorage.getItem(KEYCLOAK_SESSION_KEY);
        if (existingSession) {
            this.saveSession(kc);
        }
    }

    getStoredSession(): Keycloak | null {
        if (typeof window === 'undefined') return null;

        const sessionData = localStorage.getItem(KEYCLOAK_SESSION_KEY);
        if (!sessionData) return null;

        try {
            const parsedSession: StoredKeycloakSession = JSON.parse(sessionData);

            if (!this.isSessionValid(parsedSession)) {
                this.removeSession();
                return null;
            }

            const kc = this.getKeycloakInstance();
            kc.token = parsedSession.token;
            kc.refreshToken = parsedSession.refreshToken;
            kc.timeSkew = parsedSession.timeSkew;
            kc.authenticated = parsedSession.authenticated;

            return kc;
        } catch (error) {
            console.error("Error parsing stored session:", error);
            this.removeSession();
            return null;
        }
    }

    private isSessionValid(session: StoredKeycloakSession): boolean {
        if (!session.token) return false;

        try {
            const tokenPayload = JSON.parse(atob(session.token.split('.')[1]));
            const tokenExpiration = tokenPayload.exp;

            if (tokenExpiration) {
                const currentTime = Math.floor(Date.now() / 1000);
                return tokenExpiration > currentTime;
            }
        } catch (error) {
            console.error("Error validating token:", error);
        }

        return false;
    }

    async logout(): Promise<void> {
        const kc = this.getKeycloakInstance();

        try {
            await kc.logout({
                redirectUri: window.location.origin + LOGOUT_REDIRECT_URI,
            });
            this.removeSession();
        } catch (error) {
            console.error("Keycloak logout error:", error);
        }
    }
}

// Export singleton instance methods
export const keycloakManager = KeycloakManager.getInstance();

// export const get_client_id = () => keycloakManager['getClientId']();
// export const getKeycloakInstance = () => keycloakManager.getKeycloakInstance();
// export const getKeycloakSession = () => keycloakManager.getKeycloakSession();
// export const saveKeycloakSession = (kc: Keycloak) => keycloakManager.saveSession(kc);
// export const removeKeycloakSession = () => keycloakManager.removeSession();
// export const updateKeycloakSession = (kc: Keycloak) => keycloakManager.updateSession(kc);
// export const getStoredKeycloakSession = () => keycloakManager.getStoredSession();
// export const isKeycloakSessionValid = (session: any) => keycloakManager['isSessionValid'](session);
export const logout = () => keycloakManager.logout();

