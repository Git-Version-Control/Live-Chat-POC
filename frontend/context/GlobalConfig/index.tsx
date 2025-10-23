"use client";
import React, { createContext, useContext, useReducer } from "react";
import { GlobalConfigContextType } from "./types";
import { globalConfigReducer } from "./util";

export const GlobalConfigContext = createContext<GlobalConfigContextType>({
  globalConfig: {
    product: {
      productId: 0,
      productName: "",
      isReady: false,
    },
    totalAvailableProducts: 0,
    confluenceDocumentIds: [],
    documentIds: [],
    webDocumentIds: [],
    groupIds: [],
    languageCultureCode: undefined,
    isLoadingTenantSetup: false, // Initialize loading state
  },
  dispatch: () => null,
});

export const GlobalConfigProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const [globalConfig, dispatch] = useReducer(globalConfigReducer, {
    product: { productId: 0, productName: "" },
    groupIds: [],
    documentIds: [],
    webDocumentIds: [],
    confluenceDocumentIds: [], // Add this line for Confluence
    languageCultureCode: "en-US",
    totalAvailableProducts: -1,
    isLoadingTenantSetup: false, // Initialize loading state
  });

  const value: GlobalConfigContextType = {
    globalConfig,
    dispatch,
  };
  return (
    <GlobalConfigContext.Provider value={value}>
      {children}
    </GlobalConfigContext.Provider>
  );
};

export const useGlobalConfigContext = () => {
  const context = useContext(GlobalConfigContext);
  if (!context) {
    throw new Error(
      "useGlobalConfigContext must be used within a GlobalConfigProvider"
    );
  }
  return context;
};
