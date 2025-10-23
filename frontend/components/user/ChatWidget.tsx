import { useEffect, useState } from "react";
import { Transition } from "@headlessui/react";
import { Card, CardContent } from "@/components/ui/card";
import { MessageSquare, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import AIChatSelection from "@/components/chat/AIChatSelection";
import { ChatWindow } from "@/components/chat/ChatWindow";
import { useUserChat } from "@/hooks/useUserChat";
import { WidgetChatHeader } from "../chat/WidgetChatHeader";
import QueueMessageCard from "./QueueMessageCard";
import QueueExpiryCountdown from "./QueueExpiryCountdown";
import QueueExpiryCard from "./QueueExpiryCard";

export function ChatWidget() {
  const {
    expiryTimer,
    conversation,
    sendMessage,
    onChatSelection,
    handleFileAttachment,
    requestLiveChat,
    chatHeaderConfig,
    extendChatExpiry,
  } = useUserChat();

  const { chatMode, isWidgetOpen } = chatHeaderConfig;

  useEffect(() => {
    console.log("Chat mode changed:", chatMode);
    console.log("Current conversation:", conversation);
  }, [chatMode, conversation]);

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col items-end">
      {/* Chat toggle button */}
      <Button
        className={`rounded-full cursor-pointer ${
          chatHeaderConfig.isWidgetOpen ? "h-12 w-12 mb-2" : "h-14 w-14"
        } shadow-lg flex items-center justify-center transition-all`}
        onClick={chatHeaderConfig.onToggleWidget}
      >
        {chatHeaderConfig.isWidgetOpen ? (
          <X className="h-5 w-5 " />
        ) : (
          <MessageSquare className="h-6 w-6 " />
        )}
      </Button>

      {/* Chat window with smooth transition */}
      <Transition
        show={chatHeaderConfig.isWidgetOpen}
        enter="transition-opacity duration-300 ease-out"
        enterFrom="opacity-0 transform scale-95"
        enterTo="opacity-100 transform scale-100"
        leave="transition-all duration-200 ease-in"
        leaveFrom="opacity-100 transform scale-100"
        leaveTo="opacity-0 transform scale-95"
      >
        <Card className="w-[400px] h-[600px] flex flex-col overflow-hidden p-0">
          <CardContent className="p-0 flex-1 flex flex-col h-full">
            {chatMode === "pre-chat" && (
              <AIChatSelection onChatSelection={onChatSelection} />
            )}

            {chatMode !== "pre-chat" && (
              <div className="flex-shrink-0">
                <WidgetChatHeader chatHeaderConfig={chatHeaderConfig} />
              </div>
            )}

            {/* when chat mode is queued display a beatiful card showing you have been added to queue please wait until we connect agent on our end with good message and wordings */}
            {chatMode === "queued" && <QueueMessageCard />}

            {/* implement when chat mode is live chat */}
            {chatMode === "live-chat" && conversation && (
              <ChatWindow
                conversation={conversation}
                onSendMessage={sendMessage}
                onFileAttachment={handleFileAttachment}
                onRequestLiveChat={requestLiveChat}
              />
            )}

            {chatMode === "session-expiry-warned" && expiryTimer && (
              <QueueExpiryCountdown
                seconds={expiryTimer}
                extendChatExpiry={extendChatExpiry}
              />
              // <QueueExpiryCard
              //   reset={() => chatHeaderConfig.onModeChange("pre-chat")}
              // />
            )}

            {chatMode === "expired" && (
              <QueueExpiryCard
                reset={() => chatHeaderConfig.onModeChange("pre-chat")}
              />
            )}

            {(chatMode === "ai-chat" ||
              chatMode === "active" ||
              chatMode === "ended") &&
              conversation && (
                <div className="flex-1 flex flex-col overflow-hidden">
                  <ChatWindow
                    conversation={conversation}
                    onSendMessage={sendMessage}
                    onFileAttachment={handleFileAttachment}
                    onRequestLiveChat={requestLiveChat}
                    showLiveChatRequest={true}
                  />
                </div>
              )}
          </CardContent>
        </Card>
      </Transition>
    </div>
  );
}
