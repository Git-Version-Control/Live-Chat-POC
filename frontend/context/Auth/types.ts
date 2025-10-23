
export interface AuthContextType {
    accessToken: string | null;
    storeAccessToken: (token: string | null) => void;
    isLoggingIn: boolean;
    setIsLoggingIn: (isLoggingIn: boolean) => void;

}