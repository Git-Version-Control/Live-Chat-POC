"use client";
import { useState, useRef } from "react";
import { Button } from "../ui/button";
import { Textarea } from "../ui/textarea";
import { Paperclip, Send, Smile, Mic, MessageCircle } from "lucide-react";
import { Popover, PopoverContent, PopoverTrigger } from "../ui/popover";

interface ChatInputProps {
  onSend: (msg: string) => void;
  onAttachment?: (file: File) => void;
  disabled?: boolean;
  placeholder?: string;
}

export function ChatInput({
  onSend,
  onAttachment,
  disabled = false,
  placeholder = "Type your message...",
}: ChatInputProps & {
  onRequestLiveChat?: () => void;
  showLiveChatRequest?: boolean;
}) {
  const [value, setValue] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSend = () => {
    if (value.trim()) {
      onSend(value);
      setValue("");
    }
  };

  const handleFileSelect = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && onAttachment) {
      onAttachment(file);
      // Reset the input
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  // Handle emoji selection (this would be expanded with an actual emoji picker)
  const handleEmojiSelect = (emoji: string) => {
    setValue((prev) => prev + emoji);
  };

  return (
    <div className="border-t p-3">
      <div className="flex flex-col gap-2">
        <Textarea
          className="min-h-10 resize-none border rounded-lg p-3"
          placeholder={placeholder}
          value={value}
          onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) =>
            setValue(e.target.value)
          }
          onKeyDown={(e: React.KeyboardEvent<HTMLTextAreaElement>) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          disabled={disabled}
        />
        <div className="flex justify-between items-center">
          <div className="flex items-center gap-2">
            <input
              type="file"
              ref={fileInputRef}
              className="hidden"
              onChange={handleFileChange}
            />
            <Button
              type="button"
              size="icon"
              variant="ghost"
              onClick={handleFileSelect}
              disabled={disabled}
            >
              <Paperclip className="h-5 w-5" />
            </Button>
            <Popover>
              <PopoverTrigger asChild>
                <Button
                  type="button"
                  size="icon"
                  variant="ghost"
                  disabled={disabled}
                >
                  <Smile className="h-5 w-5" />
                </Button>
              </PopoverTrigger>
              <PopoverContent className="w-64">
                <div className="grid grid-cols-8 gap-2">
                  {["😊", "👍", "🙏", "❤️", "😂", "🎉", "👋", "🤔"].map(
                    (emoji) => (
                      <button
                        key={emoji}
                        className="text-xl hover:bg-muted p-2 rounded"
                        onClick={() => handleEmojiSelect(emoji)}
                      >
                        {emoji}
                      </button>
                    )
                  )}
                </div>
              </PopoverContent>
            </Popover>
            <Button
              type="button"
              size="icon"
              variant="ghost"
              disabled={disabled}
            >
              <Mic className="h-5 w-5" />
            </Button>
          </div>
          <Button
            type="button"
            size="sm"
            onClick={handleSend}
            disabled={disabled || !value.trim()}
            className="gap-1"
          >
            <Send className="h-4 w-4" />
            Send
          </Button>
        </div>
      </div>
    </div>
  );
}
