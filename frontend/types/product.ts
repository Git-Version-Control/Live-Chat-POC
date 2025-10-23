export type ResourceType = "FILE" | "WEB" | "JIRA" | "CONFLUENCE" | "CUSTOM_WEB";



export type IngestionStatus =
    | "STARTING"
    | "IN_PROGRESS"
    | "COMPLETE"
    | "FAILED"
    | "STOPPING"
    | "STOPPED";

export interface Product {
    productId: number;
    productName: string;
    ingestionStatus: IngestionStatus;
    languageCultureCode: string;
    kbId?: string;
    supportDetails?: {
        support_email?: string;
        sender_address?: string;
        support_emails?: string[];
        smtp_endpoint?: string;
    };
    isKbReady?: boolean;

}



export interface ProductOverview {
    productId: number;
    productName: string;
    isReady?: boolean
}
