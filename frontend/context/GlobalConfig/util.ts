import { GlobalConfig, GlobalConfigAction } from "@/types/global";

// Global config reducer function
export const globalConfigReducer = (state: GlobalConfig, action: GlobalConfigAction): GlobalConfig => {
    switch (action.type) {
        case 'SET_PRODUCT':
            return {
                ...state,
                product: action.payload,
            };
        case 'SET_GROUPS':
            return {
                ...state,
                groupIds: action.payload,
            };
        case 'SET_DOCUMENTS':
            return {
                ...state,
                documentIds: action.payload,
            };
        case 'SET_WEB_DOCUMENTS':
            return {
                ...state,
                webDocumentIds: action.payload,
            };
        case 'SET_CONFLUENCE_DOCUMENTS':
            return {
                ...state,
                confluenceDocumentIds: action.payload,
            };
        case 'REMOVE_CONFLUENCE_DOCUMENT':
            return {
                ...state,
                confluenceDocumentIds: state.confluenceDocumentIds?.filter(id => id !== action.payload) || [],
            };
        case 'ADD_GROUP':
            return {
                ...state,
                groupIds: [...(state.groupIds || []), action.payload],
            };
        case 'REMOVE_GROUP':
            return {
                ...state,
                groupIds: state.groupIds?.filter(id => id !== action.payload) || [],
            };
        case 'ADD_DOCUMENT':
            return {
                ...state,
                documentIds: [...(state.documentIds || []), action.payload],
            };
        case 'REMOVE_DOCUMENT':
            return {
                ...state,
                documentIds: state.documentIds?.filter(id => id !== action.payload) || [],
            };
        case 'REMOVE_WEB_DOCUMENT':
            return {
                ...state,
                webDocumentIds: state.webDocumentIds?.filter(id => id !== action.payload) || [],
            };
        case 'RESET':
            return {
                ...state,
                documentIds: [],
                groupIds: [],
                webDocumentIds: [],
                confluenceDocumentIds: [],
            };
        case 'SET_GLOBAL_CONFIG':
            return {
                ...action.payload,
            };
        case 'SET_TOTAL_AVAILABLE_PRODUCTS':
            return {
                ...state,
                totalAvailableProducts: action.payload,
            };
        case 'SET_LOADING_TENANT_SETUP':
            return {
                ...state,
                isLoadingTenantSetup: action.payload,
            };
        default:
            return state;
    }
};