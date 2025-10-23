import React from "react";
import { useUser } from "@/context/User";
import { useRouter } from "next/navigation";
import { useUserAIChats } from "@/hooks/useUserAIChats";
import { MessageCircle } from "lucide-react";
import { Conversation } from "@/types/chat";

function AIChatSelection({
  onChatSelection,
}: {
  onChatSelection: (chatId: string) => void;
}) {
  const { aiChats, isLoading, error } = useUserAIChats();
  const { user } = useUser();
  const router = useRouter();

  if (user === null)
    return (
      <div>
        Not Logged in, please login
        <button
          className="ml-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition"
          onClick={() => router.push("/login")}
        >
          Login
        </button>
      </div>
    );
  if (isLoading) return <div>Loading...</div>;
  if (error) return <div>Error loading AI chats</div>;

  return (
    <div className="p-4">
      <h2 className="text-lg font-semibold mb-4 text-primary">
        Continue AI Chat...
      </h2>
      <div className="space-y-4">
        {aiChats?.map((chat: Conversation) => (
          <div
            key={chat.chat_id}
            className="border border-gray-300 rounded-md p-4 shadow-sm hover:shadow-md transition-shadow cursor-pointer"
            onClick={() => onChatSelection(chat.chat_id)}
          >
            <h3 className="text-base font-medium text-gray-800 mb-2 flex items-center">
              <span className="mr-2 text-primary">
                <MessageCircle className="h-4 w-4" />
              </span>
              {chat.title}
            </h3>
            <p className="text-sm text-gray-600 mb-2">{chat.description}</p>
            <div className="text-xs text-gray-500">
              <p>
                <strong>Product:</strong> {chat.product.productName}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default AIChatSelection;
