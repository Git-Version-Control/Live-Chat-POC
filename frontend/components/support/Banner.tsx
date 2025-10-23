import React from "react";
import { motion } from "framer-motion";
import { MessageCircle, HelpCircle, ChevronRight } from "lucide-react";

function Banner() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-gradient-to-r from-primary to-primary/80 text-white p-6  shadow-lg  overflow-hidden relative h-[100vh]"
    >
      <div className="absolute right-0 top-0 opacity-10">
        <HelpCircle size={120} />
      </div>

      <div className="flex flex-col md:flex-row items-start md:items-center gap-4">
        <div className="bg-white/20 p-3 rounded-full">
          <MessageCircle size={24} className="text-white" />
        </div>

        <div className="flex-1">
          <h2 className="text-xl md:text-2xl font-bold tracking-tight">
            Welcome to Our Support Center
          </h2>
          <p className="mt-2 text-white/90 leading-relaxed max-w-2xl">
            Need help? Our team is ready to assist you. Use the chat widget to
            connect instantly with our support specialists.
          </p>
        </div>
      </div>
    </motion.div>
  );
}

export default Banner;
