"use client";
import { useState } from "react";
import { ChatWindow } from "../../components/chat/ChatWindow";
import { useAgentDashboard } from "../../hooks/useAgentDashboard";
import { Conversation } from "../../types/chat";
import ConversationCard from "@/components/agent/ConversationCard";
import NoConversationMessage from "@/components/agent/NoConversationMessage";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { AgentChatHeader } from "@/components/chat/AgentChatHeader";
import { ChatExpiryNotification } from "@/components/agent/ChatExpiryNotification";

export default function AgentChatPage() {
  const {
    activeConversations,
    queuedConversations,
    selectedConversation,
    setSelectedChatId,
    sendMessage,
    endChat,
    pickupChat,
    chatHeaderConfig,
    chatExpiryNotification,
    closeChatExpiryNotification,
    viewExpiringChat,
  } = useAgentDashboard();

  const [activeTab, setActiveTab] = useState<"active" | "queued" | "all">(
    "active"
  );

  // Get conversations based on active tab
  const getConversations = () => {
    switch (activeTab) {
      case "active":
        return activeConversations;
      case "queued":
        return queuedConversations;
      case "all":
        return [...activeConversations, ...queuedConversations];
      default:
        return activeConversations;
    }
  };

  const handleSendMessage = (text: string) => {
    if (selectedConversation) {
      sendMessage(selectedConversation.chat_id, text);
    }
  };

  const handleEndChat = () => {
    if (selectedConversation) {
      endChat(selectedConversation.chat_id);
    }
  };

  return (
    <>
      <ChatExpiryNotification
        notification={chatExpiryNotification}
        onClose={closeChatExpiryNotification}
        onViewChat={viewExpiringChat}
      />
      
    <div className="flex h-[calc(100vh-4rem)] overflow-hidden">
      {/* Sidebar with conversations list */}
      <div className="w-80 border-r flex flex-col bg-background">
        <div className="p-4 border-b">
          <h2 className="font-semibold text-lg">Conversations</h2>
          <div className="mt-2">
            <Tabs
              value={activeTab}
              onValueChange={(value) =>
                setActiveTab(value as "active" | "queued" | "all")
              }
              className="w-full"
            >
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="active">Active</TabsTrigger>
                <TabsTrigger value="queued">Queued</TabsTrigger>
                <TabsTrigger value="all">All</TabsTrigger>
              </TabsList>
            </Tabs>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto">
          {getConversations().length === 0 ? (
            <div className="p-4 text-center text-muted-foreground">
              No conversations found
            </div>
          ) : (
            <div className="divide-y">
              {getConversations().map((conv: Conversation) => (
                <ConversationCard
                  key={conv.chat_id}
                  conv={conv}
                  selectedConversation={selectedConversation}
                  setSelectedChatId={setSelectedChatId}
                  pickupChat={pickupChat}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Main chat area */}
      <div className="flex-1 flex flex-col">
        {selectedConversation ? (
          <div className="flex h-full">
            {/* Chat window */}
            <div className="flex-1 border-r flex flex-col">
              <AgentChatHeader
                title={chatHeaderConfig.title}
                status={chatHeaderConfig.status}
              />
              <div className="flex-1 overflow-hidden">
                <ChatWindow
                  conversation={selectedConversation}
                  onSendMessage={handleSendMessage}
                  onEndChat={handleEndChat}
                  className="rounded-none shadow-none h-full"
                />
              </div>
            </div>
            {/* AI Assistant pane */}
            {/* <AIAssistantPane conversation={selectedConversation} /> */}
          </div>
        ) : (
          <NoConversationMessage />
        )}
      </div>
    </div>
    </>
  );
}
