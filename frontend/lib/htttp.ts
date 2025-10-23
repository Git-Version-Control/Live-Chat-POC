import axios from "axios";

// Create a function to get the base URL dynamically
export const getBaseURL = () => {
    // Check if window is available (client-side)
    if (typeof window === "undefined") {
        // Return a default value or from environment variable for server-side
        return process.env.NEXT_PUBLIC_API_URL || "/api";
    }

    const host = window.location.host;
    const protocol = window.location.protocol;

    // Special handling for localhost development
    if (host.includes("localhost") || host.includes("127.0.0.1")) {
        // You may need to adjust the port based on your backend configuration
        const port = "7779"; // Change this to your backend port if different
        return `${protocol}//${host.split(":")[0]}:${port}`;
        // return "https://api.dev.egsasha.com"; // Use a fixed URL for development
    }
    // For all domains and subdomains
    return `${protocol}//api.${host}`;
};

const axiosPrivateInstance = axios.create({
    baseURL: getBaseURL(),
    // withCredentials: true,
});

export default axiosPrivateInstance;