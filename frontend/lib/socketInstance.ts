import { Socket, io } from 'socket.io-client';



const socketInstance = io(process.env.NEXT_PUBLIC_SOCKET_URL || 'http://localhost:7779', {
    transports: ['websocket'],
    autoConnect: false,
    reconnectionAttempts: 5,
    reconnectionDelay: 1000,
    reconnectionDelayMax: 5000,
});
export default socketInstance;