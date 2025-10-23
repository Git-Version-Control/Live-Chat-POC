import { Conversation, Message } from "@/types/chat";
import { Socket } from "socket.io-client";
import { Mapper } from "@/services/chat";
import socketInstance from "@/lib/socketInstance";
import { UserRole } from "@/types/user";


class LiveChatUserService {

    private socket: Socket;

    constructor() {
        this.socket = socketInstance;
    }

    connect(userId: string) {
        this.socket.connect();
    }

    disconnect() {
        this.socket.disconnect();
    }

    addUserToLCQueue(conversation: Conversation, socket: Socket) {

        // check if connected else first connect
        if (!socket.connected) {
            socket.connect();
        }
        socket.emit("join_chat_queue", Mapper.conversationToBackend(conversation));
    }

    extendChatExpiry(chat_id: string, socket: Socket) {

        socket.emit("extend_chat_session", {
            chat_id: chat_id,
            extend: true,
            additional_minutes: 5
        });
    }

    joinRoom(roomId: string, socket: Socket) {
        socket.emit("join_room", { room_id: roomId });
    }

    getSocket() {
        return this.socket;
    }

    onChatStatus(callback: (status: string) => void) {
        this.socket.on("chat_status", callback);
    }

    // Optionally, add a method to remove the listener
    offChatStatus(callback: (status: string) => void) {
        this.socket.off("chat_status", callback);
    }


    send_message(chatId: string, message: Message) {
        const role: UserRole = "CUSTOMER_SUPPORT"
        this.socket.emit("chat_message", { chat_id: chatId, message: Mapper.messageToBackend(message), role: role });
    }


}


// Interface for backend conversation format


// example usage
const liveChatUserService = new LiveChatUserService();
export default liveChatUserService;