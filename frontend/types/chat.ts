import { Product, ProductOverview } from "./product";
import { UserRole } from "./user";

export interface Citation {
    id: string;
    text: string;
    page_no: number;
    source_title: string;
    link?: string;
    search_score?: number;
    document_id?: string;
}

export interface Message {
    role: ChatRole
    content: string | React.ReactNode;
    messageId: number;
    timeStamp: string;
    type: "text" | "image" | "file" | "video" | "audio";
    suggestions?: Suggestion[];
    citations?: Citation[];
    isLiked?: LikeStatus;
}

export interface ChatState {
    selectedProduct: Product | null;
    chatInfo: Message[];
    isAnswerGenerating: boolean;
    chatId?: string;
    status: ChatStatus;
    flow: ChatFlow;
}

export interface Citation {
    id: string;
    text: string;
    page_no: number;
    source_title: string;
    source_type: "FILE" | "WEB";
    link?: string;
    search_score?: number;
    server_message_id?: number;

}

export type SuggestionClickAction =
    | "PRODUCT_SELECT"
    | "LIKE_FEEDBACK"
    | "DISLIKE_FEEDBACK"
    | "CONTINUE_CHAT"
    | "RESOLVED"
    | "CLOSE_SESSION_WITHOUT_RESOLUTION"
    | "EMAIL_SUPPORT"
    | "RAISE_TICKET"
    | "LIVE_CHAT"
    | "PUZZLE";

export interface Suggestion {
    suggestion?: string;
    suggestionId: string | number;
    action?: SuggestionClickAction;
    disabled?: boolean;
}

export type ChatStatus =
    | "INITIAL"
    | "PRODUCT_SELECTED"
    | "ESCALATED_TO_HUMAN"
    | "RESOLVED"
    | "SWITCHED_PRODUCT"
    | "CHAT_ENDED_WITHOUT_RESOLUTION"
    | "RAISE_TICKET"
    | "QUEUED"
    | "LIVE_CHAT"
    | "EMAIL_SUPPORT"
    | "PUZZLE"
    | "ERROR";


export type ChatFlow = "DISLIKE" | "LIKE" | "NORMAL";


export type LikeStatus = "neutral" | "positive" | "negative";


export type ChatRole = UserRole

export enum AILoadingType {
    SEARCHING = 'searching',
    DEFAULT = 'default'
}

export type ParticipantStatus = "available" | "away" | "busy" | "offline";
export interface Participant {
    id: string;
    userEmail: string;
    role: UserRole
    status: ParticipantStatus;
}

export type Conversation = {
    chat_id: string;
    title: string;
    description: string;
    product: ProductOverview
    participants: Participant[];
    messages: Message[];
    status: ChatStatus
    updatedAt: string;
    customerSatisfaction?: number | null;
    liveChatRaisedAt: string | null;
};

export type ChatMode = 'ai-chat' | 'pre-chat' | 'queued' | 'active' | 'ended' | 'session-expiry-warned' | 'expired' | 'live-chat';

