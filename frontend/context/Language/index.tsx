"use client";
import React, { createContext, useContext, useEffect, useState } from "react";
import { LanguageCode, LanguageContextType } from "./types";

export const LanguageContext = createContext<LanguageContextType>({
  languageCultureCode: "en-US",
  setLanguageCultureCode: () => {},
});

export const LanguageProvider: React.FC<{
  children: React.ReactNode;
}> = ({ children }) => {
  const [languageCultureCode, setLanguageCultureCode] =
    useState<LanguageCode>("en-US");

  useEffect(() => {
    const storedLanguage = localStorage.getItem(
      "languageCultureCode"
    ) as LanguageCode;
    if (storedLanguage) {
      setLanguageCultureCode(storedLanguage);
    }
  }, []);

  useEffect(() => {
    localStorage.setItem("languageCultureCode", languageCultureCode);
  }, [languageCultureCode]);

  const value: LanguageContextType = {
    languageCultureCode,
    setLanguageCultureCode,
  };
  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguageContext = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error(
      "useLanguageContext must be used within a LanguageContextProvider"
    );
  }
  return context;
};
