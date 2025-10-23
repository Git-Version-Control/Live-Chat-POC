"use client";
import { Message } from "../../types/chat";
import { Avatar, AvatarFallback, AvatarImage } from "../ui/avatar";
import { format } from "date-fns";
import {
  Check,
  CheckCheck,
  Bot,
  UserCircle,
  HeadphonesIcon,
} from "lucide-react";
import { useUser } from "@/context/User";

interface MessageBubbleProps {
  message: Message;
}

const aiBotAvatarUrl = "/ai-bot-avatar.png"; // Placeholder for AI bot avatar URL
const userAvatarUrl = "/default-avatar.png"; // Placeholder for user avatar URL
const supportAvatarUrl = "/support-avatar.png"; // Placeholder for support avatar URL

export function MessageBubble({
  message,
  size = "large",
}: MessageBubbleProps & {
  size?: "small" | "default" | "large";
}) {
  const { user } = useUser();
  const isUser = message.role === "USER";
  const isSupport = message.role === "CUSTOMER_SUPPORT";
  const isAI = message.role === "ASSISTANT";

  // Size variations
  const avatarSizes = {
    small: "h-8 w-8",
    default: "h-10 w-10",
    large: "h-12 w-12",
  };

  const textSizes = {
    small: "text-xs",
    default: "text-sm",
    large: "text-base",
  };

  const maxWidths = {
    small: "max-w-[70%]",
    default: "max-w-[80%]",
    large: "max-w-[90%]",
  };

  return (
    <>
      <div
        className={`flex items-start gap-2 sm:gap-3 p-2 sm:p-3 ${
          isUser ? "flex-row-reverse ml-auto" : ""
        }`}
      >
        <Avatar className={`flex-shrink-0 ${avatarSizes[size]}`}>
          <AvatarImage
            src={
              isAI
                ? aiBotAvatarUrl
                : isSupport
                ? supportAvatarUrl
                : userAvatarUrl
            }
            alt="User Avatar"
          />
          <AvatarFallback
            className={`${
              isAI ? "bg-blue-100" : isSupport ? "bg-green-100" : "bg-gray-100"
            }`}
          >
            {isAI ? (
              <Bot
                className={`${
                  size === "small"
                    ? "h-4 w-4"
                    : size === "large"
                    ? "h-6 w-6"
                    : "h-5 w-5"
                }`}
              />
            ) : isSupport ? (
              <HeadphonesIcon
                className={`${
                  size === "small"
                    ? "h-4 w-4"
                    : size === "large"
                    ? "h-6 w-6"
                    : "h-5 w-5"
                }`}
              />
            ) : (
              <UserCircle
                className={`${
                  size === "small"
                    ? "h-4 w-4"
                    : size === "large"
                    ? "h-6 w-6"
                    : "h-5 w-5"
                }`}
              />
            )}
          </AvatarFallback>
        </Avatar>

        <div
          className={`flex flex-col ${maxWidths[size]} ${
            isUser ? "items-end" : "items-start"
          }`}
        >
          <div
            className={`rounded-lg p-2 sm:p-3 shadow-sm ${
              isUser
                ? "bg-primary text-white"
                : isSupport
                ? "bg-green-50 border border-green-200"
                : "bg-gray-100"
            }`}
          >
            <p className={textSizes[size]}>{message.content}</p>
          </div>
          <div className="flex items-center gap-1 mt-1 text-xs text-gray-500">
            <span>
              {new Date(message.timeStamp).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          </div>
        </div>
      </div>
    </>
  );
}
