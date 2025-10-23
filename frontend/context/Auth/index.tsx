import { createContext, useEffect, useState, ReactNode } from "react";
import { AuthContextType } from "./types";
export const AuthContext = createContext<AuthContextType>({
  accessToken: null,
  storeAccessToken: () => null,
  isLoggingIn: false,
  setIsLoggingIn: () => false,
});
export const AuthProvider: React.FC<{ children: ReactNode }> = ({
  children,
}) => {
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [isLoggingIn, setIsLoggingIn] = useState<boolean>(false);

  const storeAccessToken = (token: string | null) => {
    // if (token) {
    //   localStorage.setItem("accessToken", token);
    // }
    setAccessToken(token);
  };

  useEffect(() => {
    // Check if access token is already stored in localStorage
    const storedToken = localStorage.getItem("accessToken");
    if (storedToken) {
      setAccessToken(storedToken);
    } else {
      // If no token is found, redirect to login page or handle accordingly
      console.warn("No access token found, redirecting to login.");
      // You can implement a redirect here if needed
    }
  }, []);

  const value: AuthContextType = {
    accessToken,
    storeAccessToken,
    isLoggingIn,
    setIsLoggingIn,
  };

  // check if the access token is set in localStorage , route to login page if not

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
