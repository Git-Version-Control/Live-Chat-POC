"use client"
import { useState } from 'react';
import { mockConversation } from '../mock/mockData';
import { Conversation } from '../types/chat';

export function useMockConversation(): [Conversation, (msg: string) => void] {
    const [conversation, setConversation] = useState<Conversation>(mockConversation);

    const sendMessage = (msg: string) => {
        setConversation((prev) => ({
            ...prev,
            messages: [
                ...prev.messages,
                {
                    id: `msg-${prev.messages.length + 1}`,
                    conversationId: prev.id,
                    sender: prev.participants[0], // user
                    content: msg,
                    type: 'text',
                    timestamp: new Date().toISOString(),
                    read: false,
                },
            ],
        }));
    };

    return [conversation, sendMessage];
}
