"use client"
import { useState, useCallback, useEffect } from 'react';
import { ChatMode, Conversation, Message } from '../types/chat';
import { useUserAIChats } from './useUserAIChats';
import { Socket } from 'socket.io-client';
import { Mapper } from '@/services/chat';
// import { socketInstance } from '@/lib/socket';
import liveChatUserService from '@/lib/userSocket';
import { useUser } from '@/context/User';


export function useUserChat() {
    // Initial state with pre-chat form, queued chat, or active chat
    const [isWidgetOpen, setIsWidgetOpen] = useState(true);
    const [chatMode, setChatMode] = useState<ChatMode>('pre-chat');
    const [conversation, setConversation] = useState<Conversation | null>(null);
    const [socket, setSocket] = useState<Socket | null>(null);
    const [expiryTimer, setExpiryTimer] = useState<number | null>(null);


    const { user } = useUser();
    const agent = conversation?.participants.find(
        (p) => p.role === "CUSTOMER_SUPPORT"
    );

    // Get agent status for display
    const title = conversation?.product.productName + " Chat Support" || "Chat Support";


    const { aiChats } = useUserAIChats();


    // countdown timer for chat expiry if chat expiry is not null
    useEffect(() => {
        if (chatMode === 'session-expiry-warned' && expiryTimer) {
            // Set initial timer value
            let remainingTime = expiryTimer;
            setExpiryTimer(remainingTime);

            // Update timer every second
            const intervalId = setInterval(() => {
                remainingTime -= 1;
                setExpiryTimer(remainingTime);

                // When timer reaches zero, expire the session
                if (remainingTime <= 0) {
                    clearInterval(intervalId);
                    setChatMode('expired');
                }
            }, 1000);

            return () => {
                clearInterval(intervalId);
            };
        }
    }, [chatMode, expiryTimer]);

    // Connect to the socket
    useEffect(() => {
        const socket = liveChatUserService.getSocket();

        socket.on('queue_added', (data) => {
            console.log("User added to queue:", data);
        });

        socket.on('chat_expiry_warning', (data) => {
            console.log("Chat expiry warning:", data);
            setChatMode('session-expiry-warned');
            setExpiryTimer(data.expires_in_minutes * 60); // Set expiry time from server
        });

        socket.on('new_message', (data) => {
            console.log('New message received:', data);
            const { chat_id, message } = data;
            setConversation((prev) => {
                if (!prev || prev.chat_id !== chat_id) return prev;
                console.log("prev messages", prev.messages);

                const newMessage = Mapper.messageToFrontend(message);
                // Check if message with this ID already exists

                // following is jugaad need to debug immediately why the message repeats ( looks like rerender issue)

                const messageExists = prev.messages.some(msg => msg.messageId === newMessage.messageId);

                // Only add the message if it doesn't already exist
                if (!messageExists) {
                    return {
                        ...prev,
                        messages: [...prev.messages, newMessage],
                    };
                }
                return prev; // Return unchanged if message already exists
            });
        });

        setSocket(socket);
    }, []);

    const extendChatExpiry = useCallback(() => {
        if (conversation && socket) {
            liveChatUserService.extendChatExpiry(conversation.chat_id, socket);
            setChatMode('queued')
            console.log("Requesting chat expiry extension for:", conversation.chat_id);
        }
    }, [conversation, socket]);

    const goBackPreChat = useCallback(() => {
        setChatMode('pre-chat');
        setConversation(null);
    }, []);

    const handleModeChange = useCallback((mode: ChatMode) => {
        if (mode === 'pre-chat') {
            // Reset conversation
            goBackPreChat();
        }

    }, [goBackPreChat]);



    // Start a new chat
    const requestLiveChat = useCallback(() => {
        console.log("Requesting live chat...", conversation);
        liveChatUserService.addUserToLCQueue(conversation!, socket!);
        liveChatUserService.joinRoom(conversation!.chat_id, socket!);
        setChatMode('queued');

    }, [conversation, socket]);

    const onChatSelection = useCallback((chatId: string) => {
        const selectedChat = aiChats?.find(chat => chat.chat_id === chatId);
        if (selectedChat) {
            console.log("Selected chat:", selectedChat);
            setConversation(selectedChat);
            setChatMode('ai-chat');
        }
    }, [aiChats]);

    // Send a message as the user
    const sendMessage = useCallback((content: string) => {
        if (!conversation) return;
        const newMessage: Message = {
            role: 'USER',
            content,
            messageId: Date.now(),
            timeStamp: new Date().toISOString(),
            type: 'text',
        };
        setConversation(prev => {
            if (!prev) return null;
            return {
                ...prev,
                messages: [...prev.messages, newMessage],
                updatedAt: new Date().toISOString(),
            };
        });
        liveChatUserService.send_message(conversation.chat_id, newMessage);
    }, [conversation]);


    // End the chat
    const endChat = useCallback(() => {
        if (!conversation) return;
        setChatMode('ended');
    }, [conversation]);

    // Submit satisfaction rating
    const submitSatisfactionRating = useCallback((rating: number) => {

        // Update conversation with rating
        setConversation(prev => {
            if (!prev) return null;
            return {
                ...prev,
                customerSatisfaction: rating,
                updatedAt: new Date().toISOString(),
            };
        });
    }, []);

    const handleFileAttachment = useCallback((file: File) => {
        console.log("File attached:", file);
        // In a real implementation, you would upload the file and send it as a message
    }, []);

    const chatHeaderConfig = {
        title,
        chatMode,
        onEndChat: endChat,
        onModeChange: handleModeChange,
        humanAgentStatus: agent ? agent.status : 'offline',
        isWidgetOpen: isWidgetOpen,
        onToggleWidget: () => setIsWidgetOpen(!isWidgetOpen),
    };


    useEffect(() => {
        const handleChatStatus = (status: string) => {
            console.log("Chat status updated:", status);
            if (status === "Connecting you to an agent...") {
                setChatMode('live-chat');
                setConversation((prev) => ({
                    ...prev!,
                    status: "LIVE_CHAT",
                }));
            }
        };

        liveChatUserService.onChatStatus(handleChatStatus);

        return () => {
            liveChatUserService.offChatStatus(handleChatStatus);
        };
    }, []);


    return {
        extendChatExpiry,
        expiryTimer,
        user,
        conversation,
        requestLiveChat,
        sendMessage,
        submitSatisfactionRating,
        onChatSelection,
        handleFileAttachment,
        chatHeaderConfig
    };
}
