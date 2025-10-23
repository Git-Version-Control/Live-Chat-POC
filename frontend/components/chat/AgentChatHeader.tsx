"use client";
import { Participant, ParticipantStatus } from "../../types/chat";
import { Minimize, MessageSquare, MoreVertical, X } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "../ui/dropdown-menu";
import { Button } from "../ui/button";

interface AgentChatHeaderProps {
  title: string;
  onEndChat?: () => void;
  onMinimize?: () => void;
  status?: ParticipantStatus;
}

export function AgentChatHeader({
  title,
  onEndChat,
  onMinimize,
  status = "available",
}: AgentChatHeaderProps) {
  // Status indicator color mapping
  const statusColorMap: Record<ParticipantStatus, string> = {
    available: "bg-green-500",
    away: "bg-amber-500",
    offline: "bg-gray-400",
    busy: "bg-red-500",
  };
  // Status text mapping
  const statusTextMap: Record<ParticipantStatus, string> = {
    available: "Online",
    away: "Away",
    offline: "Offline",
    busy: "Busy",
  };

  return (
    <div className="flex items-center justify-between p-2 border-b bg-background shadow-sm h-16 flex-shrink-0">
      <div className="flex items-center gap-3 px-1">
        <div className="relative px-1">
          <span
            className={`absolute bottom-0 right-0 h-3 w-3 rounded-full border-2 border-background ${
              statusColorMap[status] || "bg-gray-400"
            }`}
          ></span>
        </div>
        <div>
          <div className="font-medium">{title}</div>
          <div className="text-xs text-muted-foreground">
            {statusTextMap[status] || "Offline"}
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
