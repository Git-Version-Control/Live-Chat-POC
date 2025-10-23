import { paths, components } from "@/apiSchema";
import { DEFAULT_EXPIRY_MINUTES } from "@/constants/chat";
import axiosPrivateInstance from "@/lib/htttp";
import socketInstance from "@/lib/socketInstance";
import { Conversation, Message } from "@/types/chat";
import { UserRole } from "@/types/user";
import { Socket } from "socket.io-client";



export type UserAIChatsResponse = paths["/api/users/chats/{user_email}"]["get"]["responses"]["200"]["content"]["application/json"];
export type AIChat = paths["/api/users/chats/{user_email}"]["get"]["responses"]["200"]["content"]["application/json"]["chats"][number];
export type BackendConversation = components["schemas"]["Conversation"];
export type BackendMessage = components["schemas"]["Message"];

export const getUserAIChats = async (userEmail: string) => {
    const response = await axiosPrivateInstance.get<UserAIChatsResponse>(`/api/users/chats/${userEmail}`);
    return response.data;
}



// mapper for converting camelcase to expected backend ( snake case format )
export class Mapper {
    // Define interface for backend conversation format
    static conversationToBackend(conversation: Conversation): BackendConversation {
        return {
            chat_id: conversation.chat_id,
            title: conversation.title,
            description: conversation.description,
            product: {
                product_name: conversation.product.productName,
                product_id: conversation.product.productId
            },
            participants: conversation.participants.map(p => ({
                user_email: p.userEmail,
                role: p.role,
                id: p.id,
                status: p.status
            })),
            messages: conversation.messages.map(m => ({
                message_id: m.messageId,
                content: String(m.content),
                role: m.role,
                time_stamp: m.timeStamp,
                type: m.type,
                suggestions: m.suggestions
            })),
            status: conversation.status,
            updated_at: conversation.updatedAt,
            customer_satisfaction: conversation.customerSatisfaction ?? null,
            live_chat_raised_at: conversation.liveChatRaisedAt,
            expiry_minutes: DEFAULT_EXPIRY_MINUTES
        };
    }

    static mapToConversations(chats: AIChat[]): Conversation[] {
        return chats.map((chat: AIChat) => ({
            chat_id: chat.chat_id,
            title: chat.title,
            description: chat.description,
            messages: chat.messages.map((message) => ({
                role: message.role,
                content: message.content,
                timeStamp: message.time_stamp,
                messageId: message.message_id,
                type: message.type,
                suggestions: [],
                citations: [],
                isLiked: message.is_liked,
            })),
            product: {
                productId: chat.product.product_id,
                productName: chat.product.product_name,
            },
            participants: chat.participants.map((participant) => ({
                id: participant.id,
                userEmail: participant.user_email,
                role: participant.role,
                status: participant.status || "OFFLINE",
            })),
            liveChatRaisedAt: chat.live_chat_raised_at,
            updatedAt: chat.updated_at || new Date().toISOString(),
            status: chat.status,
        })) as Conversation[];
    }

    static messageToBackend(message: Message): BackendMessage {
        return {
            message_id: message.messageId,
            content: String(message.content),
            role: message.role,
            time_stamp: message.timeStamp,
            type: message.type,
            suggestions: message.suggestions
        };
    }

    static messageToFrontend(message: BackendMessage): Message {
        return {
            messageId: message.message_id,
            content: message.content,
            role: message.role as UserRole,
            timeStamp: message.time_stamp,
            type: message.type,
            // suggestions: message.suggestions || [],
            citations: [],
            isLiked: undefined, // Default value, can be updated later
        };
    }
}