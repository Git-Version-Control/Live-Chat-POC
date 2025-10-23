"use client";
import { ChatMode, ParticipantStatus } from "../../types/chat";
import { Badge } from "../ui/badge";
import { Minimize, MessageSquare, MoreVertical, X } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "../ui/dropdown-menu";
import { Button } from "../ui/button";

const HUMAN_AGENT_MODE = "Agent Online";
const AI_ASSISTANT_MODE = "AI Assistant Mode";

interface WidgetChatHeaderProps {
  chatHeaderConfig: {
    title: string;
    chatMode: ChatMode;
    participantOnline?: boolean;
    onEndChat?: () => void;
    onMinimize?: () => void;
    onModeChange?: (mode: ChatMode) => void;
  };
}

export function WidgetChatHeader({ chatHeaderConfig }: WidgetChatHeaderProps) {
  const {
    title,
    chatMode,
    participantOnline = true,
    onEndChat,
    onMinimize,
    onModeChange,
  } = chatHeaderConfig;

  const getBadgeConfig = () => {
    switch (chatMode) {
      case "ai-chat":
        return {
          text: AI_ASSISTANT_MODE,
          bgColor: "bg-blue-100",
          textColor: "text-blue-800",
          dotColor: "bg-blue-500",
        };
      case "pre-chat":
        return {
          text: "Start Chat",
          bgColor: "bg-gray-100",
          textColor: "text-gray-800",
          dotColor: "bg-gray-500",
        };
      case "queued":
        return {
          text: "In Queue",
          bgColor: "bg-yellow-100",
          textColor: "text-yellow-800",
          dotColor: "bg-yellow-500",
        };
      case "active":
      case "live-chat":
        return {
          text: participantOnline ? "Agent Online" : "Agent Offline",
          bgColor: participantOnline ? "bg-green-100" : "bg-red-100",
          textColor: participantOnline ? "text-green-800" : "text-red-800",
          dotColor: participantOnline ? "bg-green-500" : "bg-red-500",
        };
      case "ended":
        return {
          text: "Chat Ended",
          bgColor: "bg-gray-100",
          textColor: "text-gray-800",
          dotColor: "bg-gray-500",
        };

      case "session-expiry-warned":
        return {
          text: "Session going to expire",
          bgColor: "bg-orange-100",
          textColor: "text-orange-800",
          dotColor: "bg-orange-500",
        };

      case "expired":
        return {
          text: "Session Expired",
          bgColor: "bg-red-100",
          textColor: "text-red-800",
          dotColor: "bg-red-500",
        };

      default:
        return {
          text: "Unknown Status",
          bgColor: "bg-gray-100",
          textColor: "text-gray-800",
          dotColor: "bg-gray-500",
        };
    }
  };

  const badgeConfig = getBadgeConfig();

  return (
    <div className="flex items-center justify-between p-2 border-b bg-background shadow-sm">
      <div className="flex items-center gap-3 px-1">
        {onModeChange && chatMode !== "pre-chat" && (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => onModeChange("pre-chat")}
            className="h-8 w-8 mr-1"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="m15 18-6-6 6-6" />
            </svg>
          </Button>
        )}
        <div>
          <div className="font-medium">{title}</div>
          <div className="text-xs text-muted-foreground flex items-center gap-2">
            <Badge
              variant="secondary"
              className={`text-xs py-0 h-5 flex items-center gap-1 ${badgeConfig.bgColor} ${badgeConfig.textColor}`}
            >
              <span
                className={`h-2 w-2 rounded-full ${badgeConfig.dotColor}`}
              ></span>
              {badgeConfig.text}
            </Badge>
          </div>
        </div>
      </div>
      <div className="flex items-center gap-2">
        {onMinimize && (
          <Button
            variant="ghost"
            size="icon"
            onClick={onMinimize}
            className="h-8 w-8"
          >
            <Minimize className="h-4 w-4" />
          </Button>
        )}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" className="h-8 w-8">
              <MoreVertical className="h-4 w-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem>
              <MessageSquare className="mr-2 h-4 w-4" />
              <span>View transcript</span>
            </DropdownMenuItem>
            <DropdownMenuItem className="text-destructive" onClick={onEndChat}>
              <X className="mr-2 h-4 w-4" />
              <span>End chat</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </div>
  );
}
