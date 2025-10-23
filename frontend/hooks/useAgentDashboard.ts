"use client"
import { useState, useEffect, useCallback, act } from 'react';
import { Conversation, ChatState, Message } from '../types/chat';
import { Agent } from '@/types/user';
import { useUser } from '@/context/User';
import { mockActiveConversations, mockAllConversations, mockQueuedConversations } from '@/mock/agentMockData';
import { Socket } from 'socket.io-client';
import LiveChatAgentService from '@/lib/agentSocket';
import { Mapper } from '@/services/chat';

interface ChatExpiryEvent {
  chat_id: string;
  message: string;
  expires_in_minutes: number;
  can_extend: boolean;
}


export function useAgentDashboard() {
    const { user } = useUser()
    const [agent, setAgent] = useState<Agent>({
        name: user?.userEmail || '',
        email: user?.userEmail || '',
        id: user?.userId || '',
        status: 'available',
    });
    // some mock data for active and queued conversations


    const [activeConversations, setActiveConversations] = useState<Conversation[]>([]);
    const [queuedConversations, setQueuedConversations] = useState<Conversation[]>([]);
    const [selectedChatId, setSelectedChatId] = useState<string | null>(null);
    const [socket, setSocket] = useState<Socket | null>(null);
    const [chatExpiryNotification, setChatExpiryNotification] = useState<ChatExpiryEvent | null>(null);




    const selectedConversation = activeConversations.find(
        (conv) => conv.chat_id === selectedChatId
    );

    const selectedConvUser = selectedConversation?.participants.find(p => p.role === 'USER');

    useEffect(() => {
        const agentService = new LiveChatAgentService();
        agentService.connect();
        const socket = agentService.get_socket()

        socket.on('agent_conversations', (data) => {
            console.log('Received conversations:', data.conversations);
            const { conversations } = data;
            setActiveConversations(Mapper.mapToConversations(conversations).filter((conv: Conversation) => conv.status === 'LIVE_CHAT'));
            setQueuedConversations(Mapper.mapToConversations(conversations).filter((conv: Conversation) => conv.status === 'QUEUED'));
        });

        socket.on('queue_updated', data => {
            console.log(data, "for the new updates in queue")
            const { queue } = data
            setQueuedConversations(Mapper.mapToConversations(queue));
        })


        socket.on('new_message', (data) => {
            console.log('New message received:', data);
            const { chat_id, message } = data;



            setActiveConversations((prev) => {
                return prev.map((conv) => {
                    if (conv.chat_id === chat_id) {
                        const newMessage = Mapper.messageToFrontend(message);
                        // Check if message with this ID already exists

                        // following is jugaad need to debug immediately why the message repeats ( looks like rerender issue)
                        const messageExists = conv.messages.some(
                            existingMsg => existingMsg.messageId === newMessage.messageId
                        );

                        // Only add the message if it doesn't already exist
                        if (!messageExists) {
                            return {
                                ...conv,
                                messages: [...conv.messages, newMessage],
                            };
                        }
                    }
                    return conv;
                });
            });
        });

        socket.on('chat_expiry_warning', (data: ChatExpiryEvent) => {
            console.log('Chat expiry warning received:', data);
            setChatExpiryNotification(data);
        });



        setSocket(socket);

        if (user && user.userEmail) {
            agentService.connect_agent(user);
            agentService.get_all_queued_conversations(user.userEmail)
        }

        // Mock data for active conversations
        // setActiveConversations(mockActiveConversations);
    }, [user]);

    const updateAgentStatus = useCallback((status: Agent['status'], customMessage?: string) => {
        setAgent(prev => ({
            ...prev,
            status,
        }));
    }, []);

    const pickupChat = useCallback((chatId: string) => {
        // Find the conversation in the queued list
        console.log('Picking up chat:', chatId);
        // debugger
        const conversation = queuedConversations.find(conv => conv.chat_id === chatId);
        if (!conversation || !socket || !user) return;

        // Trigger the backend claim request
        const agentService = new LiveChatAgentService();
        agentService.claim_conversation(user, conversation, socket);

        // Remove the conversation from queued conversations
        setQueuedConversations(prev => prev.filter(conv => conv.chat_id !== chatId));

        // Move the conversation to active conversations
        setActiveConversations(prev => [...prev, { ...conversation, status: "LIVE_CHAT" }]);

        // Select the new conversation
        setSelectedChatId(chatId);
    }, [queuedConversations, socket, user]);

    const endChat = useCallback((chatId: string) => {

    }, [activeConversations]);

    const sendMessage = useCallback((chatId: string, content: string) => {
        const conversation = activeConversations.find(conv => conv.chat_id === chatId);
        if (!conversation) return;

        // Send the message

        // Scroll to the bottom of the chat
        // messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
        const message: Message = {
            role: 'CUSTOMER_SUPPORT',
            content,
            timeStamp: new Date().toISOString(),
            messageId: Date.now(),
            type: 'text',
        };
        setActiveConversations((prev: Conversation[]) => {
            return prev.map((conv: Conversation) => {
                if (conv.chat_id === chatId) {
                    return {
                        ...conv,
                        messages: [...conv.messages, message],
                    };
                }
                return conv;
            });
        });


        const agentService = new LiveChatAgentService();
        agentService.send_message(chatId, message, socket!);

    }, [activeConversations, agent]);

    const chatHeaderConfig = {
        title: selectedConvUser?.userEmail || 'Chat with User',
        status: selectedConvUser?.status || 'available',
    };

    const closeChatExpiryNotification = useCallback(() => {
        setChatExpiryNotification(null);
    }, []);

    const viewExpiringChat = useCallback((chatId: string) => {
        setSelectedChatId(chatId);
    }, []);

    return {
        agent,
        activeConversations,
        queuedConversations,
        selectedConversation,
        selectedChatId,
        setSelectedChatId,
        updateAgentStatus,
        pickupChat,
        endChat,
        sendMessage,
        chatHeaderConfig,
        chatExpiryNotification,
        closeChatExpiryNotification,
        viewExpiringChat
    };
}
