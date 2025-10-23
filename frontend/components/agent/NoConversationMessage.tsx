import React from "react";

function NoConversationMessage() {
  return (
    <div className="flex items-center justify-center h-full">
      <div className="max-w-md p-6 bg-background rounded-lg shadow-md">
        <h3 className="text-lg font-semibold mb-2">No conversation selected</h3>
        <p className="text-muted-foreground">
          Select a conversation from the sidebar to start chatting
        </p>
      </div>
    </div>
  );
}

export default NoConversationMessage;
