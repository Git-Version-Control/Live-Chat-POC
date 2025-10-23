// Mock data for development and testing
import { Conversation, Participant, Agent, Message, Team } from '../types/chat';

export const mockUser: Participant = {
    id: 'user-1',
    name: 'Jane Doe',
    role: 'user',
    avatarUrl: '/user-avatar.jpg',
    email: 'jane.doe@example.com',
    department: 'Customer',
    isTyping: false,
};

export const mockAgent: Agent = {
    id: 'agent-1',
    name: 'John Agent',
    role: 'agent',
    avatarUrl: '/support-avatar.jpg',
    status: 'available',
    teams: ['team-support'],
    expertiseTags: ['billing', 'technical', 'account'],
    customStatusMessage: 'Ready to help',
    maxConcurrentChats: 5,
    metrics: {
        responseTime: 35, // seconds
        resolutionRate: 92, // percent
        customerSatisfaction: 4.8, // out of 5
        totalChatsHandled: 348,
    },
    isTyping: false,
};

export const mockTechnicalAgent: Agent = {
    id: 'agent-2',
    name: 'Sarah Tech',
    role: 'agent',
    avatarUrl: '/support-avatar.jpg',
    status: 'busy',
    teams: ['team-technical'],
    expertiseTags: ['installation', 'troubleshooting', 'bugs'],
    customStatusMessage: 'Handling technical issues',
    maxConcurrentChats: 3,
    isTyping: false,
};

export const mockSalesAgent: Agent = {
    id: 'agent-3',
    name: 'Mike Sales',
    role: 'agent',
    avatarUrl: '/support-avatar.jpg',
    status: 'available',
    teams: ['team-sales'],
    expertiseTags: ['pricing', 'demos', 'enterprise'],
    customStatusMessage: 'Available for sales inquiries',
    maxConcurrentChats: 4,
    isTyping: false,
};

export const mockSupportTeam: Team = {
    id: 'team-support',
    name: 'Customer Support',
    members: [mockAgent],
    queues: [],
    department: 'Support',
    availableAgents: 3,
    totalAgents: 5,
    avgResponseTime: 45, // seconds
};

export const mockTechnicalTeam: Team = {
    id: 'team-technical',
    name: 'Technical Support',
    members: [mockTechnicalAgent],
    queues: [],
    department: 'Technical',
    availableAgents: 1,
    totalAgents: 4,
    avgResponseTime: 60, // seconds
};

export const mockSalesTeam: Team = {
    id: 'team-sales',
    name: 'Sales Team',
    members: [mockSalesAgent],
    queues: [],
    department: 'Sales',
    availableAgents: 2,
    totalAgents: 3,
    avgResponseTime: 30, // seconds
};

export const mockMessages: Message[] = [
    {
        id: 'msg-1',
        conversationId: 'conv-1',
        sender: mockUser,
        content: 'Hello, I need help with my order #12345.',
        type: 'text',
        timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString(), // 5 minutes ago
        read: true,
        deliveredAt: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
        readAt: new Date(Date.now() - 1000 * 60 * 4.5).toISOString(),
    },
    {
        id: 'msg-2',
        conversationId: 'conv-1',
        sender: mockAgent,
        content: 'Hi Jane, I am here to help you with your order! Could you please provide more details about the issue?',
        type: 'text',
        timestamp: new Date(Date.now() - 1000 * 60 * 4).toISOString(), // 4 minutes ago
        read: true,
        deliveredAt: new Date(Date.now() - 1000 * 60 * 4).toISOString(),
        readAt: new Date(Date.now() - 1000 * 60 * 3.5).toISOString(),
    },
    {
        id: 'msg-3',
        conversationId: 'conv-1',
        sender: mockUser,
        content: 'I placed the order yesterday, but I need to change the shipping address.',
        type: 'text',
        timestamp: new Date(Date.now() - 1000 * 60 * 3).toISOString(), // 3 minutes ago
        read: true,
        deliveredAt: new Date(Date.now() - 1000 * 60 * 3).toISOString(),
        readAt: new Date(Date.now() - 1000 * 60 * 2.5).toISOString(),
    },
    {
        id: 'msg-4',
        conversationId: 'conv-1',
        sender: mockAgent,
        content: 'I can help with that. What is the new shipping address you would like to use?',
        type: 'text',
        timestamp: new Date(Date.now() - 1000 * 60 * 2).toISOString(), // 2 minutes ago
        read: true,
        deliveredAt: new Date(Date.now() - 1000 * 60 * 2).toISOString(),
        readAt: new Date(Date.now() - 1000 * 60 * 1.5).toISOString(),
    },
    {
        id: 'msg-5',
        conversationId: 'conv-1',
        sender: mockUser,
        content: 'The new address is 123 New Street, Anytown, ST 12345',
        type: 'text',
        timestamp: new Date(Date.now() - 1000 * 60 * 1).toISOString(), // 1 minute ago
        read: true,
        deliveredAt: new Date(Date.now() - 1000 * 60 * 1).toISOString(),
        readAt: new Date(Date.now() - 1000 * 60 * 0.5).toISOString(),
    },
];

export const mockQuickReplies: Message = {
    id: 'msg-qr-1',
    conversationId: 'conv-1',
    sender: mockAgent,
    content: 'Would you like me to update your address now?',
    type: 'quick_reply',
    timestamp: new Date().toISOString(),
    read: false,
    deliveredAt: new Date().toISOString(),
    metadata: {
        options: [
            {
                id: 'opt-1',
                text: 'Yes, update now',
                value: 'update_address',
            },
            {
                id: 'opt-2',
                text: 'No, I changed my mind',
                value: 'cancel_update',
            },
            {
                id: 'opt-3',
                text: 'Tell me more about address changes',
                value: 'more_info',
            },
        ],
    },
};

export const mockConversation: Conversation = {
    id: 'conv-1',
    participants: [mockUser, mockAgent],
    messages: [...mockMessages, mockQuickReplies],
    status: 'active',
    queuePosition: 0,
    estimatedWaitTime: 0,
    category: 'Order Issue',
    priority: 'medium',
    createdAt: new Date(Date.now() - 1000 * 60 * 10).toISOString(), // 10 minutes ago
    updatedAt: new Date().toISOString(),
    teamId: 'team-support',
    tags: ['order', 'address-change'],
};
