import { GlobalConfigContext } from "@/context/GlobalConfig";
import { GlobalConfig } from "@/types/global";
import { ProductOverview } from "@/types/product";
import { useContext, useEffect, useMemo, useReducer } from "react";

type SelectionMetadataData = {
    isGroupsSelected: boolean;
    isDocumentsSelected: boolean;
    groupCount: number;
    documentCount: number;
    isWebDocumentsSelected: boolean;
    webDocumentsCount: number;
    isConfluenceDocumentsSelected: boolean; // Add this line
    confluenceDocumentsCount: number; // Add this line
};


export function useGlobalConfig() {
    const { globalConfig, dispatch } = useContext(GlobalConfigContext);

    const metadata: SelectionMetadataData = useMemo(() => ({
        isGroupsSelected: (globalConfig?.groupIds?.length || 0) > 0,
        isDocumentsSelected: (globalConfig?.documentIds?.length || 0) > 0,
        isWebDocumentsSelected: (globalConfig?.webDocumentIds?.length || 0) > 0,
        isConfluenceDocumentsSelected: (globalConfig?.confluenceDocumentIds?.length || 0) > 0, // Add this line
        groupCount: globalConfig?.groupIds?.length || 0,
        documentCount: globalConfig?.documentIds?.length || 0,
        webDocumentsCount: globalConfig?.webDocumentIds?.length || 0,
        confluenceDocumentsCount: globalConfig?.confluenceDocumentIds?.length || 0, // Add this line

    }), [globalConfig]);

    const updateConfig = {
        setGroups: (groupIds: number[]) => dispatch({ type: 'SET_GROUPS', payload: groupIds }),
        setDocuments: (documentIds: string[]) => dispatch({ type: 'SET_DOCUMENTS', payload: documentIds }),
        addGroup: (groupId: number) => dispatch({ type: 'ADD_GROUP', payload: groupId }),
        removeGroup: (groupId: number) => dispatch({ type: 'REMOVE_GROUP', payload: groupId }),
        addDocument: (documentId: string) => dispatch({ type: 'ADD_DOCUMENT', payload: documentId }),
        removeDocument: (documentId: string) => dispatch({ type: 'REMOVE_DOCUMENT', payload: documentId }),
        reset: () => dispatch({ type: 'RESET' }),
        setProduct: (product: ProductOverview) => dispatch({ type: 'SET_PRODUCT', payload: product }),
        setWebDocuments: (webDocumentIds: string[]) => dispatch({ type: 'SET_WEB_DOCUMENTS', payload: webDocumentIds }),
        removeWebDocument: (webDocumentId: string) => dispatch({ type: 'REMOVE_WEB_DOCUMENT', payload: webDocumentId }),
        setConfluenceDocuments: (confluenceDocumentIds: string[]) => dispatch({ type: 'SET_CONFLUENCE_DOCUMENTS', payload: confluenceDocumentIds }), // Add this line
        removeConfluenceDocument: (confluenceDocumentId: string) => dispatch({ type: 'REMOVE_CONFLUENCE_DOCUMENT', payload: confluenceDocumentId }), // Add this line
        setGlobalConfig: (config: GlobalConfig) => dispatch({ type: 'SET_GLOBAL_CONFIG', payload: config }),
        setTotalAvailableProducts: (totalAvailableProducts: number) => dispatch({ type: 'SET_TOTAL_AVAILABLE_PRODUCTS', payload: totalAvailableProducts }),
        setLoadingTenantSetup: (isLoading: boolean) => dispatch({ type: 'SET_LOADING_TENANT_SETUP', payload: isLoading }),
    }

    return { globalConfig, updateConfig, metadata };
}