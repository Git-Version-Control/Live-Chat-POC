import React from "react";

interface QueueExpiryCountdownProps {
  seconds: number;
  extendChatExpiry: () => void;
}

function QueueExpiryCountdown({
  seconds,
  extendChatExpiry,
}: QueueExpiryCountdownProps) {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;

  return (
    <div className="p-6 flex flex-col items-center justify-center">
      <h3 className="text-xl font-medium text-gray-800 mb-2">
        Queue time remaining
      </h3>
      <div className="text-3xl font-bold text-blue-500 mb-4">
        {minutes.toString().padStart(2, "0")}:
        {remainingSeconds.toString().padStart(2, "0")}
      </div>
      <p className="text-gray-600 text-center mb-4">
        Our agents may be busy or unavailable, which is why it&apos;s taking a
        while to connect. Your ticket may expire during this time.
      </p>
      <p className="text-gray-600 text-center mb-4">
        Please stay on this page to maintain your position.
      </p>
      <button
        onClick={extendChatExpiry}
        className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors"
      >
        Extend Wait Time
      </button>
    </div>
  );
}

export default QueueExpiryCountdown;
