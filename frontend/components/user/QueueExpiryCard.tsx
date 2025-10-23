import React from "react";

function QueueExpiryCard({ reset }: { reset: () => void }) {
  return (
    <div className="p-6 flex flex-col items-center justify-center">
      <h3 className="text-xl font-medium text-gray-800 mb-2">
        Queue time expired
      </h3>
      <div className="text-3xl font-bold text-red-500 mb-4">00:00</div>
      <p className="text-gray-600 text-center mb-4">
        Your place in queue has expired. Please reinitiate the ticket.
      </p>
      <button
        onClick={reset}
        className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-300"
      >
        Chat Again
      </button>
    </div>
  );
}

export default QueueExpiryCard;
