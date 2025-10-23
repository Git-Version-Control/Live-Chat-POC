import { useUser } from "@/context/User";
import { getUserAIChats, AIChat, Mapper } from "@/services/chat";
import { useQuery } from "@tanstack/react-query";
import { Conversation, Message } from "@/types/chat";


export const useUserAIChats = () => {

    const { user } = useUser();

    const {
        data: aiChats,
        isLoading,
        error,
    } = useQuery<Conversation[]>({
        queryKey: ["aiChats"],
        queryFn: async () => {
            const data = await getUserAIChats(user?.userEmail || "");
            return Mapper.mapToConversations(data.chats);
        },
        enabled: !!user?.userEmail, // Only run if user email is available
    });

    return {
        aiChats,
        isLoading,
        error,
    };
}