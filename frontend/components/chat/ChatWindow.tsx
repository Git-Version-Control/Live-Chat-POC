"use client";
import { useRef, useEffect } from "react";
import { ChatMode, Conversation } from "../../types/chat";
import { MessageBubble } from "./MessageBubble";
import { ChatInput } from "./ChatInput";
import { TypingIndicator } from "./TypingIndicator";

import { Bot } from "lucide-react";

interface ChatWindowProps {
  conversation: Conversation;
  onSendMessage?: (msg: string) => void;
  onEndChat?: () => void;
  onMinimize?: () => void;
  onFileAttachment?: (file: File) => void;
  className?: string;
  onRequestLiveChat?: () => void;
  showLiveChatRequest?: boolean;
  onModeChange?: (mode: ChatMode) => void;
}

export function ChatWindow({
  conversation,
  onRequestLiveChat,
  showLiveChatRequest,
  onSendMessage,
  onEndChat,
  onMinimize,
  onFileAttachment,
  onModeChange,
  className = "",
}: ChatWindowProps) {
  const isTyping = false;

  const messagesEndRef = useRef<HTMLDivElement>(null);
  // Scroll to bottom whenever messages change -> This has issue , only chat detail pane should scroll down not entire screen
  // useEffect(() => {
  //   messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  // }, [conversation.messages]);

  return (
    <div
      className={`flex flex-col h-full bg-background rounded-lg shadow-md ${className}`}
    >
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {conversation.messages.map((msg, index) => (
          <MessageBubble key={index} message={msg} />
        ))}

        {isTyping && <TypingIndicator />}

        {showLiveChatRequest && (
          <div className="flex items-start gap-2 sm:gap-3 p-2 sm:p-3">
            <div className="flex-shrink-0 h-12 w-12">
              <div className="h-full w-full rounded-full bg-blue-100 flex items-center justify-center">
                <Bot className="h-6 w-6" />
              </div>
            </div>
            <div className="flex flex-col max-w-[90%] items-start">
              <div className="rounded-lg p-3 shadow-sm bg-gray-100">
                <p className="text-base">
                  Would you like to escalate to a human agent?
                </p>
              </div>
              <div className="mt-2 flex gap-2">
                <button
                  className="py-1.5 px-4 bg-primary text-white text-sm rounded hover:bg-primary/90 transition-colors focus:outline-none focus:ring-1 focus:ring-primary/50"
                  onClick={onRequestLiveChat}
                >
                  Yes, connect me
                </button>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="w-full flex-shrink-0 border-t">
        <ChatInput
          onSend={onSendMessage || (() => {})}
          onAttachment={onFileAttachment}
          disabled={conversation.status === "CHAT_ENDED_WITHOUT_RESOLUTION"}
          placeholder={
            conversation.status === "CHAT_ENDED_WITHOUT_RESOLUTION"
              ? "This conversation has ended"
              : "Type your message..."
          }
        />

        {conversation.status === "CHAT_ENDED_WITHOUT_RESOLUTION" &&
          conversation.customerSatisfaction === undefined && (
            <div className="p-4 border-t bg-muted/20">
              <div className="text-center">
                <p className="text-sm font-medium mb-2">
                  How would you rate this conversation?
                </p>
                <div className="flex justify-center gap-2">
                  {[1, 2, 3, 4, 5].map((rating) => (
                    <button
                      key={rating}
                      className="h-10 w-10 rounded-full bg-background hover:bg-muted border flex items-center justify-center text-lg"
                      onClick={() => {
                        // This would trigger a satisfaction rating submission
                        console.log(`Rated: ${rating}`);
                      }}
                    >
                      {rating <= 3
                        ? ["😞", "😐", "🙂"][rating - 1]
                        : rating <= 5
                        ? "😀"
                        : ""}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}
      </div>
    </div>
  );
}
