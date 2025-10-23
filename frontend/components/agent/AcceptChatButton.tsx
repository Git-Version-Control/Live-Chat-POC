import React from "react";
import { Button } from "@/components/ui/button";

interface AcceptChatButtonProps {
  chatId: string;
  pickupChat: (chatId: string) => void;
}

const AcceptChatButton: React.FC<AcceptChatButtonProps> = ({
  chatId,
  pickupChat,
}) => {
  const handleAccept = (e: React.MouseEvent) => {
    e.stopPropagation();
    console.log("Accepting chat:", chatId);
    pickupChat(chatId);
  };

  return (
    <Button
      className="ml-auto px-2 py-0.5 bg-green-500 hover:bg-green-600 text-white rounded text-xs h-auto"
      size="sm"
      variant="default"
      onClick={handleAccept}
    >
      Accept
    </Button>
  );
};

export default AcceptChatButton;
