import React, { use, useEffect, useState } from "react";
import { Conversation } from "@/types/chat";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { format } from "date-fns";
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";
import { Badge } from "@/components/ui/badge";
import { formatDistance } from "date-fns";

interface ConversationDetailsDialogProps {
  conversation: Conversation;
  pickupChat: (chatId: string) => void;
  showButton?: boolean; // Optional prop to control button visibility
  renderPopup?: boolean; // Optional prop to control rendering of the popup
  onClose?: () => void; // Optional callback for closing the dialog
}

const ConversationDetailsDialog: React.FC<ConversationDetailsDialogProps> = ({
  conversation,
  showButton = false,
  renderPopup = false,
  pickupChat,
  onClose,
}) => {
  const [open, setOpen] = useState(renderPopup);

  const handleClaim = () => {
    pickupChat(conversation.chat_id);
    setOpen(false);
  };

  const handleOpenChange = (isOpen: boolean) => {
    setOpen(isOpen);
    if (!isOpen && onClose) {
      onClose();
    }
  };

  useEffect(() => {
    setOpen(renderPopup);
  }, [renderPopup]);

  const userParticipant = conversation.participants.find(
    (p) => p.role === "USER"
  );

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      {showButton && (
        <DialogTrigger asChild>
          <Button
            className="ml-auto px-2 py-0.5 bg-blue-500 hover:bg-blue-600 text-white rounded text-xs h-auto"
            size="sm"
            variant="default"
            onClick={(e) => {
              e.stopPropagation();
              setOpen(true);
            }}
          >
            View Details
          </Button>
        </DialogTrigger>
      )}
      <DialogContent className="max-w-md md:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Conversation Details</DialogTitle>
          <DialogDescription>
            Review conversation details before claiming
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4 my-4">
          {/* Status and Time */}
          <div className="flex justify-between items-center">
            <Badge
              variant={
                conversation.status === "QUEUED" ? "secondary" : "default"
              }
              className="px-2 py-1"
            >
              {conversation.status}
            </Badge>
            <span className="text-sm text-muted-foreground">
              Created{" "}
              {formatDistance(new Date(conversation.updatedAt), new Date(), {
                addSuffix: true,
              })}
            </span>
          </div>

          {/* Title and Description */}
          <div>
            <h3 className="text-lg font-semibold">{conversation.title}</h3>
            <p className="text-sm text-muted-foreground mt-1">
              {conversation.description}
            </p>
          </div>

          {/* Product Details */}
          <div className="bg-muted p-3 rounded-md">
            <h4 className="text-sm font-medium mb-1">Product</h4>
            <div className="flex items-center gap-2">
              <span className="font-medium">
                {conversation.product.productName}
              </span>
            </div>
          </div>

          {/* Participant Details */}
          <div>
            <h4 className="text-sm font-medium mb-2">Customer</h4>
            <div className="flex items-center gap-3 p-3 bg-muted/50 rounded-md">
              <Avatar>
                <AvatarFallback>
                  {userParticipant?.userEmail?.charAt(0) || "U"}
                </AvatarFallback>
              </Avatar>
              <div>
                <p className="font-medium">{userParticipant?.userEmail}</p>
                <p className="text-sm text-muted-foreground">
                  User ID: {userParticipant?.id.substring(0, 8)}
                </p>
              </div>
            </div>
          </div>

          {/* Conversation Messages */}
          <Accordion type="single" collapsible className="w-full">
            <AccordionItem value="messages">
              <AccordionTrigger>View Conversation History</AccordionTrigger>
              <AccordionContent>
                <div className="max-h-64 overflow-y-auto space-y-3 p-2">
                  {conversation.messages.map((message, index) => (
                    <div
                      key={index}
                      className={`p-3 rounded-lg ${
                        message.role === "USER"
                          ? "bg-blue-100 ml-auto max-w-[80%]"
                          : "bg-gray-100 mr-auto max-w-[80%]"
                      }`}
                    >
                      <div className="flex justify-between items-center mb-1">
                        <span className="text-xs font-medium">
                          {message.role}
                        </span>
                        <span className="text-xs text-muted-foreground">
                          {format(new Date(message.timeStamp), "HH:mm")}
                        </span>
                      </div>
                      <p className="text-sm">{message.content as string}</p>
                    </div>
                  ))}
                </div>
              </AccordionContent>
            </AccordionItem>
          </Accordion>
        </div>

        <DialogFooter className="flex justify-between sm:justify-between">
          <Button variant="outline" onClick={() => setOpen(false)}>
            Cancel
          </Button>
          <Button
            onClick={handleClaim}
            className="bg-green-600 hover:bg-green-700"
          >
            Claim Conversation
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
};

export default ConversationDetailsDialog;
