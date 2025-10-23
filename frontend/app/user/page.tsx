"use client";
import { ChatWidget } from "@/components/user/ChatWidget";
import Banner from "@/components/support/Banner";

export default function UserChatPage() {
  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50 ">
      <div className="w-full  mx-auto h-full">
        {/* Chat widget */}
        <Banner />
        <ChatWidget />
        {/* Page content */}
      </div>
    </div>
  );
}
