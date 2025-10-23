"use client";

import { useState, useEffect } from "react";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Clock, AlertTriangle } from "lucide-react";

interface ChatExpiryEvent {
  chat_id: string;
  message: string;
  expires_in_minutes: number;
  can_extend: boolean;
}

interface ChatExpiryNotificationProps {
  notification: ChatExpiryEvent | null;
  onClose: () => void;
  onViewChat?: (chatId: string) => void;
}

export function ChatExpiryNotification({ 
  notification, 
  onClose, 
  onViewChat 
}: ChatExpiryNotificationProps) {
  const [countdown, setCountdown] = useState<number>(0);

  useEffect(() => {
    if (notification) {
      setCountdown(notification.expires_in_minutes * 60); // Convert to seconds
      
      const timer = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timer);
            onClose(); // Auto-close when countdown reaches 0
            return 0;
          }
          return prev - 1;
        });
      }, 1000);

      return () => clearInterval(timer);
    }
  }, [notification, onClose]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  if (!notification) return null;

  return (
    <Dialog open={!!notification} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-orange-600">
            <AlertTriangle className="h-5 w-5" />
            Chat Session Expiring
          </DialogTitle>
        </DialogHeader>
        
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium">Chat ID:</span>
            <Badge variant="outline" className="font-mono">
              {notification.chat_id}
            </Badge>
          </div>
          
          <div className="flex items-center justify-center">
            <div className="flex items-center gap-2 text-orange-600">
              <Clock className="h-6 w-6" />
              <span className="text-2xl font-bold font-mono">
                {formatTime(countdown)}
              </span>
            </div>
          </div>
          
          <div className="text-center text-sm text-muted-foreground">
            {notification.message}
          </div>
        </div>

        <DialogFooter className="flex gap-2">
          <Button variant="outline" onClick={onClose}>
            Dismiss
          </Button>
          {onViewChat && (
            <Button 
              onClick={() => {
                onViewChat(notification.chat_id);
                onClose();
              }}
              className="bg-orange-600 hover:bg-orange-700"
            >
              View Chat
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}