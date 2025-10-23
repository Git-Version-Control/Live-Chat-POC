import { MessageSquare } from "lucide-react";
import React from "react";

function QueueMessageCard() {
  return (
    <div className="p-6 flex flex-col items-center justify-center h-full">
      <div className="mb-6 relative">
        <div className="absolute inset-0 flex items-center justify-center animate-ping opacity-25">
          <MessageSquare className="h-14 w-14 text-blue-400" />
        </div>
        <MessageSquare className="h-16 w-16 text-blue-500 relative z-10" />
      </div>
      <h3 className="text-xl font-medium text-gray-800 mb-2">
        You&apos;re in queue
      </h3>
      <p className="text-gray-600 text-center mb-4">
        We&apos;ll connect you with an agent as soon as possible.
      </p>
      <div className="flex space-x-2 items-center mt-2">
        <div
          className="w-2 h-2 rounded-full bg-blue-500 animate-bounce"
          style={{ animationDelay: "0ms" }}
        ></div>
        <div
          className="w-2 h-2 rounded-full bg-blue-500 animate-bounce"
          style={{ animationDelay: "300ms" }}
        ></div>
        <div
          className="w-2 h-2 rounded-full bg-blue-500 animate-bounce"
          style={{ animationDelay: "600ms" }}
        ></div>
      </div>
    </div>
  );
}

export default QueueMessageCard;
