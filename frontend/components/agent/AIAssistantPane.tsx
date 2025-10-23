"use client";

import { useState } from "react";
import { Conversation, Message } from "../../types/chat";
import { Avatar, AvatarFallback, AvatarImage } from "../ui/avatar";
import { Button } from "../ui/button";
import { Textarea } from "../ui/textarea";
import { SendIcon, Sparkles } from "lucide-react";

interface AIAssistantPaneProps {
  conversation: Conversation;
}

export function AIAssistantPane({ conversation }: AIAssistantPaneProps) {
  const [aiMessages, setAiMessages] = useState<Message[]>([
    {
      id: "ai-welcome",
      conversationId: conversation.id,
      sender: {
        id: "ai-assistant",
        name: "AI Assistant",
        role: "agent", // Use "agent" type since "system" isn't in the role types
        avatarUrl: "/globe.svg",
      },
      content:
        "I'm your AI assistant. I can help you with this conversation by providing summaries, suggested responses, and relevant information.",
      type: "text",
      timestamp: new Date().toISOString(),
      read: true,
      deliveredAt: new Date().toISOString(),
    },
  ]);

  const [aiInput, setAiInput] = useState("");

  // Generate a conversation summary based on the current conversation
  const generateConversationSummary = () => {
    // In a real implementation, this would call an AI service
    const user = conversation.participants.find((p) => p.role === "user");
    const summary = `
      Conversation with ${user?.name || "customer"} about ${
      conversation.category || "support"
    }.
      
      Key points:
      ${
        conversation.messages.length > 0
          ? "- Customer has inquired about their issue"
          : "- No messages yet"
      }
      ${conversation.priority ? `- Priority: ${conversation.priority}` : ""}
      
      Status: ${conversation.status}
      ${
        conversation.queuePosition
          ? `Queue position: ${conversation.queuePosition}`
          : ""
      }
      
      Recommendation: ${generateRecommendation()}
    `;

    addAiMessage(summary);
  };

  // Generate a recommendation based on the conversation context
  const generateRecommendation = () => {
    const lastUserMessage = [...conversation.messages]
      .reverse()
      .find((m) => m.sender.role === "user");

    if (!lastUserMessage)
      return "Wait for the customer to provide more details";

    // Simple keyword-based recommendation
    const content = lastUserMessage.content?.toLowerCase() || "";

    if (content.includes("refund") || content.includes("money back")) {
      return "The customer is asking about a refund. Check their order history and prepare to explain the refund policy.";
    } else if (content.includes("broken") || content.includes("not working")) {
      return "The customer is reporting a defective product. Get details about when they purchased it and what specifically isn't working.";
    } else if (content.includes("shipping") || content.includes("delivery")) {
      return "The customer has shipping concerns. Check their order tracking information to provide an update.";
    }

    return "Gather more information about the customer's specific needs.";
  };

  // Generate a suggested response
  const generateSuggestedResponse = () => {
    const lastUserMessage = [...conversation.messages]
      .reverse()
      .find((m) => m.sender.role === "user");

    if (!lastUserMessage) {
      addAiMessage("Wait for the customer to send a message first.");
      return;
    }

    // In a real implementation, this would call an AI service
    const content = lastUserMessage.content?.toLowerCase() || "";
    let suggestedResponse = "";

    if (content.includes("refund")) {
      suggestedResponse =
        "I understand you're inquiring about a refund. I'd be happy to look into that for you. Could you please provide your order number so I can check the status?";
    } else if (content.includes("shipping") || content.includes("delivery")) {
      suggestedResponse =
        "I see you're asking about your shipment. Let me check the tracking information for you. Based on what I can see, your package is currently [status]. Is there anything specific about the delivery you'd like to know?";
    } else if (content.includes("help") || content.includes("support")) {
      suggestedResponse =
        "I'm here to help! Could you please provide more details about what you need assistance with today?";
    } else {
      suggestedResponse =
        "Thank you for reaching out. I'd be happy to assist you with this. Could you please provide a few more details so I can better understand your needs?";
    }

    addAiMessage(`Suggested response: \n\n${suggestedResponse}`);
  };

  // Add an AI message to the chat
  const addAiMessage = (content: string) => {
    const newMessage: Message = {
      id: `ai-${Date.now()}`,
      conversationId: conversation.id,
      sender: {
        id: "ai-assistant",
        name: "AI Assistant",
        role: "agent", // Use "agent" type since "system" isn't in the role types
        avatarUrl: "/globe.svg",
      },
      content,
      type: "text",
      timestamp: new Date().toISOString(),
      read: true,
      deliveredAt: new Date().toISOString(),
    };

    setAiMessages((prev) => [...prev, newMessage]);
  };

  // Handle sending a message to the AI
  const handleSendToAi = () => {
    if (!aiInput.trim()) return;

    // Add the user's question to the AI chat
    const userQuestion: Message = {
      id: `agent-ai-${Date.now()}`,
      conversationId: conversation.id,
      sender: conversation.participants.find((p) => p.role === "agent") || {
        id: "agent",
        name: "Agent",
        role: "agent",
      },
      content: aiInput,
      type: "text",
      timestamp: new Date().toISOString(),
      read: true,
      deliveredAt: new Date().toISOString(),
    };

    setAiMessages((prev) => [...prev, userQuestion]);

    // In a real implementation, this would call an AI service for a response
    // Simulate AI thinking and responding
    setTimeout(() => {
      const aiResponse = `Based on your question "${aiInput}", here's what I can suggest:
      
      ${
        aiInput.toLowerCase().includes("how")
          ? "It looks like you're asking for guidance. "
          : ""
      }
      ${
        aiInput.toLowerCase().includes("why")
          ? "You're asking about reasoning. "
          : ""
      }
      
      The customer might be experiencing ${
        conversation.category || "an issue"
      } and would benefit from a clear explanation of our policies and process. 
      
      Would you like me to draft a detailed response addressing their specific concerns?`;

      addAiMessage(aiResponse);
      setAiInput("");
    }, 1500);
  };

  return (
    <div className="w-96 border-l flex flex-col h-full bg-gray-50">
      <div className="p-4 border-b bg-white flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Avatar className="h-8 w-8 bg-primary/10">
            <AvatarImage src="/globe.svg" alt="AI" />
            <AvatarFallback>
              <Sparkles className="h-4 w-4 text-primary" />
            </AvatarFallback>
          </Avatar>
          <h3 className="font-medium">AI Assistant</h3>
        </div>
        <div className="flex gap-2">
          <Button
            size="sm"
            variant="ghost"
            onClick={generateConversationSummary}
            title="Generate conversation summary"
          >
            Summary
          </Button>
          <Button
            size="sm"
            variant="ghost"
            onClick={generateSuggestedResponse}
            title="Get suggested response"
          >
            Suggest
          </Button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {aiMessages.map((message) => (
          <div
            key={message.id}
            className={`flex gap-2 ${
              message.sender.role === "agent" ? "justify-end" : ""
            }`}
          >
            {message.sender.role !== "agent" && (
              <Avatar className="h-8 w-8 mt-1">
                <AvatarImage
                  src={message.sender.avatarUrl}
                  alt={message.sender.name}
                />
                <AvatarFallback>
                  {message.sender.id === "ai-assistant" ? (
                    <Sparkles className="h-4 w-4 text-primary" />
                  ) : (
                    message.sender.name?.charAt(0) || "A"
                  )}
                </AvatarFallback>
              </Avatar>
            )}
            <div
              className={`rounded-lg p-3 max-w-[75%] ${
                message.sender.role === "agent"
                  ? "bg-primary text-primary-foreground ml-auto"
                  : "bg-white border"
              }`}
            >
              <div className="whitespace-pre-line text-sm">
                {message.content}
              </div>
              <div className="text-xs opacity-70 mt-1">
                {new Date(message.timestamp).toLocaleTimeString([], {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="p-3 border-t bg-white">
        <div className="flex gap-2">
          <Textarea
            value={aiInput}
            onChange={(e) => setAiInput(e.target.value)}
            placeholder="Ask the AI assistant..."
            className="min-h-[60px] resize-none"
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSendToAi();
              }
            }}
          />
          <Button
            size="icon"
            onClick={handleSendToAi}
            disabled={!aiInput.trim()}
            className="h-[60px]"
          >
            <SendIcon className="h-5 w-5" />
          </Button>
        </div>
      </div>
    </div>
  );
}
