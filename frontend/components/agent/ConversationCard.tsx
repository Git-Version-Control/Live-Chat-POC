import { Conversation, Participant } from "@/types/chat";
import React, { useState } from "react";
import { Avatar, AvatarImage } from "../ui/avatar";
import { AvatarFallback } from "@radix-ui/react-avatar";
import ConversationDetailsDialog from "./ConversationDetailsDialog";

function ConversationCard({
  conv,
  selectedConversation,
  setSelectedChatId,
  pickupChat,
}: {
  conv: Conversation;
  selectedConversation?: Conversation | null;
  setSelectedChatId: (id: string) => void;
  pickupChat: (chatId: string) => void;
}) {
  const lastMessage = conv.messages[conv.messages.length - 1];
  const isActive =
    selectedConversation && conv.chat_id === selectedConversation.chat_id;

  const userEmail = conv.participants.find(
    (p: Participant) => p.role === "USER"
  )?.userEmail;

  const [openConversationDetails, setOpenConversationDetails] = useState(false);
  const handleOpenDetails = () => {
    setOpenConversationDetails(true);
  };

  const handleCloseDetails = () => {
    setOpenConversationDetails(false);
  };

  const handleCardClick = () => {
    if (conv.status === "QUEUED") {
      handleOpenDetails();
    } else {
      setSelectedChatId(conv.chat_id);
    }
  };

  return (
    <div
      key={conv.chat_id}
      className={`p-3 hover:bg-muted/50 cursor-pointer ${
        isActive ? "bg-muted" : ""
      }`}
      onClick={handleCardClick}
    >
      <div className="flex items-center gap-3">
        <Avatar>
          {/* <AvatarImage src={user?.avatarUrl} alt={user?.name} /> */}
          <AvatarFallback>{userEmail?.charAt(0) || "U"}</AvatarFallback>
        </Avatar>

        <div className="flex-1 min-w-0">
          <div className="flex justify-between items-center">
            <h3 className="font-medium truncate">{userEmail || "User"}</h3>
            <span className="text-xs text-muted-foreground">
              {new Date(conv.updatedAt).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          </div>

          <p className="text-sm text-muted-foreground truncate">
            {lastMessage?.content || conv.title}
          </p>

          <div className="flex items-center gap-2 mt-1">
            <span
              className={`px-2 py-0.5 rounded-full text-xs ${
                conv.status === "LIVE_CHAT"
                  ? "bg-green-100 text-green-700"
                  : conv.status === "QUEUED"
                  ? "bg-blue-100 text-blue-700"
                  : "bg-gray-100 text-gray-700"
              }`}
            >
              {conv.status}
            </span>

            {conv.product.productName && (
              <span className="px-2 py-0.5 bg-gray-100 rounded-full text-xs text-gray-700">
                {conv.product.productName}
              </span>
            )}

            {/* Use the ConversationDetailsDialog for queued chats */}
            {conv.status === "QUEUED" && (
              <ConversationDetailsDialog
                conversation={conv}
                pickupChat={pickupChat}
                renderPopup={openConversationDetails}
                onClose={handleCloseDetails}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default ConversationCard;
