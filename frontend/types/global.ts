import { ProductOverview } from "./product";

export type GlobalConfigAction =
    | { type: 'SET_PRODUCT'; payload: ProductOverview }
    | { type: 'SET_GROUPS'; payload: number[] }
    | { type: 'SET_DOCUMENTS'; payload: string[] }
    | { type: 'SET_WEB_DOCUMENTS'; payload: string[] }
    | { type: 'SET_CONFLUENCE_DOCUMENTS'; payload: string[] }
    | { type: 'ADD_GROUP'; payload: number }
    | { type: 'REMOVE_GROUP'; payload: number }
    | { type: 'ADD_DOCUMENT'; payload: string }
    | { type: 'REMOVE_DOCUMENT'; payload: string }
    | { type: 'REMOVE_WEB_DOCUMENT'; payload: string }
    | { type: 'REMOVE_CONFLUENCE_DOCUMENT'; payload: string }
    | { type: 'RESET' }
    | { type: 'SET_GLOBAL_CONFIG', payload: GlobalConfig }
    | { type: 'SET_TOTAL_AVAILABLE_PRODUCTS', payload: number }
    | { type: 'SET_LOADING_TENANT_SETUP', payload: boolean };

export interface GlobalConfig {
    product: ProductOverview;
    documentIds?: string[];
    groupIds?: number[];
    languageCultureCode?: string;
    webDocumentIds?: string[];
    confluenceDocumentIds?: string[];
    totalAvailableProducts: number;
    isLoadingTenantSetup: boolean; // used to indicate tenant intial load or while switching tenants
}

