// nordics and polish languages
export type LanguageCode = 'en-US' | 'da-DK' | 'fi-FI' | 'nb-NO' | 'sv-SE' | 'pl-PL';

export type LanguageContextType = {
    languageCultureCode: LanguageCode;
    setLanguageCultureCode: (languageCultureCode: LanguageCode) => void;
}