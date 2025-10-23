import { Conversation } from "@/types/chat";

// Additional mock users and conversations for the agent dashboard
const activeConversationsMock: Conversation[] = [
    {
        chat_id: '1',
        title: 'Chat with User 1',
        description: 'Description of chat with user 1',
        product: { productId: 1, productName: 'Product 1' },
        participants: [
            { id: 'user1', userEmail: 'dormamu@example.com', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: 'Hello, I need help with my order.',
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: 'Sure, I can help you with that. Can you provide your order ID?',
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'LIVE_CHAT',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
    {
        chat_id: '3',
        title: 'Payment Processing Error',
        description: 'Customer experiencing payment failures at checkout',
        product: { productId: 3, productName: 'E-Commerce Platform' },
        participants: [
            { id: 'user3', userEmail: 'sarah.johnson@example.com', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: 'I keep getting an error when trying to complete my purchase. It says "Payment declined" but I know my card is valid.',
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: "I understand how frustrating that can be. Let me check what might be happening with the payment gateway. Could you tell me which payment method you're using?",
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'LIVE_CHAT',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
    {
        chat_id: '4',
        title: 'Account Access Issues',
        description: 'User unable to reset password through standard process',
        product: { productId: 4, productName: 'Customer Portal' },
        participants: [
            { id: 'user4', userEmail: 'david.miller@example.com', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: "I requested a password reset email 30 minutes ago but haven't received anything. I've checked my spam folder too.",
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: "I'm sorry to hear that. Let me check if there are any issues with our email delivery system. Could you confirm the email address on your account?",
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'LIVE_CHAT',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
];

const queuedConversationsMock: Conversation[] = [
    {
        chat_id: '2',
        title: 'Cannot login to AWS account',
        description: 'Description of chat with user 2',
        product: { productId: 2, productName: 'Product 2' },
        participants: [
            { id: 'user2', userEmail: 'gammath@eg.dk', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: 'I have a question about your product.',
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: 'Sure, what would you like to know?',
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'QUEUED',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
    {
        chat_id: '5',
        title: 'API Integration Failures',
        description: 'Developer experiencing 403 errors with REST API endpoints',
        product: { productId: 5, productName: 'Developer API' },
        participants: [
            { id: 'user5', userEmail: 'alex.chen@techcorp.com', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: "We're getting 403 Forbidden responses when calling your /transactions endpoint even though our API key should have the right permissions.",
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: "That shouldn't be happening. I'll need to check your account permissions. Could you provide your API client ID so I can investigate?",
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'QUEUED',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
    {
        chat_id: '6',
        title: 'Data Sync Problem',
        description: 'Mobile app not syncing with web dashboard',
        product: { productId: 6, productName: 'Enterprise Suite' },
        participants: [
            { id: 'user6', userEmail: 'jennifer.wong@bigcorp.com', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: "Changes I make on the mobile app aren't showing up on the web dashboard even after 24 hours. This is affecting our entire team.",
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: 'I understand this is disrupting your workflow. Let me check the sync service status. Have you tried logging out and back in on both platforms?',
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'QUEUED',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
    {
        chat_id: '7',
        title: 'Billing Cycle Discrepancy',
        description: 'Customer charged twice in single billing period',
        product: { productId: 7, productName: 'Subscription Service' },
        participants: [
            { id: 'user7', userEmail: 'robert.hughes@example.net', role: 'USER' }
        ],
        messages: [
            {
                role: 'USER',
                content: 'I noticed I was charged twice this month for my subscription. My bank statement shows two identical charges on different dates.',
                messageId: 1,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
            {
                role: 'ASSISTANT',
                content: 'I apologize for this error. Let me look into your billing history and see what happened. Could you confirm the last four digits of the card that was charged?',
                messageId: 2,
                timeStamp: new Date().toISOString(),
                type: 'text',
            },
        ],
        status: 'QUEUED',
        updatedAt: new Date().toISOString(),
        customerSatisfaction: null,
        liveChatRaisedAt: null,
    },
];


// Collections of conversations for different views
export const mockActiveConversations: Conversation[] = activeConversationsMock;
export const mockQueuedConversations: Conversation[] = queuedConversationsMock;
export const mockAllConversations: Conversation[] = [...mockActiveConversations, ...mockQueuedConversations];


