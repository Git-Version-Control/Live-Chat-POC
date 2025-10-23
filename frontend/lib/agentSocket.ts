import { Mapper } from "@/services/chat";
import socketInstance from "./socketInstance";
import { Conversation, Message } from "@/types/chat";
import { User, UserRole } from "@/types/user";
import { Socket } from "socket.io-client";

class LiveChatAgentService {

    private socket: Socket;

    constructor() {
        this.socket = socketInstance;
    }

    connect() {
        this.socket.connect();
        console.log("Agent socket connected");
    }

    get_socket() {
        return this.socket;
    }

    connect_agent(agent: User) {
        const productIds = agent.products.map(product => product.productId);
        this.socket.emit("agent_connect", { agent_email: agent.userEmail, product_ids: productIds });
    }

    get_all_queued_conversations(agentEmail: string) {
        this.socket.emit("get_all_queues", { agent_email: agentEmail });
    }

    send_message(chatId: string, message: Message, socket: Socket) {
        const role: UserRole = "CUSTOMER_SUPPORT"
        socket.emit("chat_message", { chat_id: chatId, message: Mapper.messageToBackend(message), role: role });
    }

    claim_conversation(agent: User, conversation: Conversation, socket: Socket) {
        socket.emit("claim_request", {
            agent_email: agent.userEmail,
            chat_id: conversation.chat_id,
            product_id: conversation.product.productId,
        });
    }

}


// Interface for backend conversation format


export default LiveChatAgentService;