// user context
"use client";
import React, { createContext, useContext, useState } from "react";
import { UserContextType } from "./types";

export const UserContext = createContext<UserContextType>({
  user: null,
  setUser: () => {},
  isUserLoading: false,
  setIsUserLoading: () => null,
  isLoginInitiated: false,
  setIsLoginInitiated: () => false,
});

export const UserProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const [user, setUser] = useState<UserContextType["user"]>(null);
  const [isLoginInitiated, setIsLoginInitiated] = useState(false);

  const value: UserContextType = {
    user,
    setUser,
    isUserLoading: false, // This can be managed with a state if needed
    setIsUserLoading: () => null,
    isLoginInitiated,
    setIsLoginInitiated,
  };

  return <UserContext.Provider value={value}>{children}</UserContext.Provider>;
};

export const useUser = () => {
  const context = useContext(UserContext);

  if (!context) {
    throw new Error("useUserContext must be used within a UserContextProvider");
  }
  return context;
};
