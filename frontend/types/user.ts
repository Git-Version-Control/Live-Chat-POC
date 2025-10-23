import { ParticipantStatus } from "./chat";
import { ProductOverview } from "./product";

export type UserRole = "CUSTOMER_SUPPORT" | "USER" | "ASSISTANT"

export interface WidgetUserDetails {
    docIds?: string[];
    productId?: number;
    groupId?: number;
    languageCultureCode: string;
    externalIdentifier?: string;
    title: string; //this will be shown for the user while chat
    role: string;
}

export interface User {
    userEmail?: string;
    userId?: string;
    isWidgetUser?: boolean;
    productId?: number;
    languageCultureCode?: string;
    tenantId?: string;
    role: UserRole;
    validUntil?: Date;
    widgetUserDetails?: WidgetUserDetails;
    validFrom?: Date;
    tenantName?: string;
    products: ProductOverview[];
}

export interface Agent {
    name: string;
    email: string;
    id: string;
    status: ParticipantStatus
}

