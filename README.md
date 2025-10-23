# Live Chat Support System

A comprehensive multi-user live support system with agent assignment, queue management, and real-time event tracking built with FastAPI, Redis, and Socket.IO.

## 🌟 Features

### Core Functionality
- **Real-time Chat**: WebSocket-based communication using Socket.IO
- **Queue Management**: Redis-based FIFO queue system with position tracking
- **Agent Assignment**: Automatic and manual agent assignment with load balancing
- **Event Tracking**: Comprehensive event logging and metrics calculation
- **Working Hours**: Configurable business hours with automatic chat disabling
- **Timeout Handling**: Automatic handling of user/agent timeouts and technical glitches

### User Features
- Queue position and estimated wait time
- Real-time status updates
- Typing indicators
- Chat history preservation
- Multiple product support

### Agent Features
- **WhatsApp-style Dashboard**: Multi-chat interface
- **Queue Visibility**: See all pending chats with waiting times
- **Chat Management**: Claim, transfer, and complete chats
- **Status Management**: Available, busy, away, offline states
- **Real-time Updates**: Live queue and chat updates
- **Chat History**: Full conversation timeline and events

### Admin Features
- System health monitoring
- Global metrics and analytics
- Agent management
- Configuration updates
- Data export and cleanup

## 📋 Requirements

- Python 3.8+
- Redis Server
- Modern web browser with WebSocket support

## 🚀 Quick Start

### 1. Install Redis
**Windows**: Download from [Redis.io](https://redis.io/download)
**Mac**: `brew install redis && brew services start redis`
**Linux**: `sudo apt install redis-server && sudo systemctl start redis`

### 2. Start the Application
```bash
python start.py
```

This will:
- Install all dependencies
- Check Redis connection
- Initialize mock data
- Start the server on http://localhost:8000

### 3. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **User Chat Interface**: http://localhost:8000/templates/user_chat.html
- **Agent Dashboard**: http://localhost:8000/templates/agent_dashboard.html

## 🏗️ Architecture

```
├── app/
│   ├── api/routes/          # FastAPI route handlers
│   │   ├── chat.py         # User chat endpoints
│   │   ├── agent.py        # Agent management endpoints
│   │   └── admin.py        # Admin and analytics endpoints
│   ├── core/               # Core system components
│   │   ├── config.py       # Application configuration
│   │   └── redis_client.py # Redis connection and operations
│   ├── models/             # Pydantic data models
│   │   └── schemas.py      # All data structures
│   ├── services/           # Business logic services
│   │   ├── queue_manager.py    # Queue and agent management
│   │   ├── socket_manager.py   # Socket.IO event handling
│   │   ├── event_tracker.py    # Event logging and metrics
│   │   └── timeout_handler.py  # Timeout monitoring
│   └── utils/              # Utility functions
│       ├── working_hours.py    # Business hours logic
│       └── mock_data.py        # Test data generation
├── templates/              # HTML interfaces
│   ├── user_chat.html      # User chat interface
│   └── agent_dashboard.html # Agent dashboard
└── main.py                # Application entry point
```

## 🔧 Configuration

Key settings in `app/core/config.py`:

```python
# Working Hours (24-hour format)
WORKING_HOURS_START = 9      # 9 AM
WORKING_HOURS_END = 18       # 6 PM
WORKING_DAYS = [0,1,2,3,4]   # Monday to Friday

# Timeout Settings (seconds)
ACCEPTABLE_IDLE_TIME = 300           # 5 minutes
QUEUE_WAIT_TIME_THRESHOLD = 600      # 10 minutes
AGENT_RESPONSE_TIMEOUT = 180         # 3 minutes

# Queue Settings
MAX_QUEUE_SIZE = 100
MAX_CHATS_PER_AGENT = 5
```

## 📊 Event Tracking

The system tracks all chat events with timestamps:

- `request_raised` - Initial chat request
- `queue_entry` - Added to queue
- `queue_timeout` - Queue timeout occurred
- `agent_assigned` - Agent claimed chat
- `first_response` - Agent's first message
- `agent_response` - Agent sent message
- `user_response` - User sent message
- `chat_completion` - Chat ended
- `technical_glitch_detected` - System error
- Various disconnect and timeout events

### Calculated Metrics
- **Queue Time**: `first_response_time - request_raised_time`
- **Turnaround Time**: `chat_completion_time - first_response_time`
- **Queue Timeout Rate**: `queue_timeout_events / total_requests`

## 🎭 Mock Data

The system includes pre-loaded mock data for testing:

### Mock Agents
- **Alice Johnson** (agent_001) - Available, handles Product 1 & 2
- **Bob Smith** (agent_002) - Available, handles Product 1 & 3
- **Carol Wilson** (agent_003) - Away, handles Product 2 & 3
- **David Brown** (agent_004) - Offline, handles all products

### Mock Products
- **product_1**: Customer Portal
- **product_2**: Payment Gateway
- **product_3**: Mobile App

## 📱 User Flow Scenarios

### Scenario 1: During Working Hours
1. **User starts chat** → Added to queue
2. **Agent claims chat** → Real-time connection established
3. **Chat conversation** → Messages tracked and stored
4. **Chat completion** → Agent marks as resolved/unresolved

### Scenario 2: Outside Working Hours
- Live chat disabled
- Users see working hours information
- No queue processing

### Timeout Scenarios
- **Queue Timeout**: Offer to extend wait or end chat
- **User Idle**: Agent can mark user as unavailable
- **Agent Unresponsive**: System notifies user and logs event
- **Technical Glitch**: Graceful error handling with retry options

## 🔌 API Endpoints

### Chat Endpoints (`/api/v1/chat/`)
- `POST /start` - Start new chat session
- `GET /queue-status/{chat_id}` - Get queue position
- `GET /chat/{chat_id}` - Get chat details
- `POST /end/{chat_id}` - End chat session
- `GET /working-hours` - Get business hours
- `POST /timeout/{chat_id}` - Handle queue timeout

### Agent Endpoints (`/api/v1/agent/`)
- `POST /register` - Register new agent
- `PUT /status` - Update agent status
- `GET /dashboard/{agent_id}` - Get dashboard data
- `POST /claim-chat` - Claim chat from queue
- `POST /complete-chat` - Complete chat session
- `POST /transfer-chat` - Transfer chat to another agent
- `GET /available/{product_id}` - Get available agents

### Admin Endpoints (`/api/v1/admin/`)
- `GET /system/status` - System health check
- `GET /analytics/dashboard` - Analytics data
- `GET /reports/export` - Export chat data
- `POST /maintenance/cleanup` - Clean old data
- `GET /config` - Get system configuration

## 🌐 Socket.IO Events

### User Events
- `join_user_room` - Join chat room
- `send_message` - Send chat message
- `typing_start/stop` - Typing indicators

### Agent Events
- `join_agent_room` - Join agent system
- `claim_chat` - Claim queued chat
- `complete_chat` - Complete chat session
- `agent_status_update` - Change status

### System Events
- `queue_status` - Queue position updates
- `system_message` - System notifications
- `new_message` - New chat messages
- `chat_completed` - Chat completion
- `queue_timeout` - Queue timeout notification

## 🧪 Testing

### Using the Web Interfaces

1. **Start a chat as a user**:
   - Open http://localhost:8000/templates/user_chat.html
   - Fill in the form and start a chat
   - You'll be added to the queue

2. **Handle chats as an agent**:
   - Open http://localhost:8000/templates/agent_dashboard.html
   - Login as one of the mock agents
   - Claim chats from the queue
   - Send messages and complete chats

3. **Monitor the system**:
   - Check API docs at http://localhost:8000/docs
   - Use admin endpoints for system status
   - View Redis data for debugging

### API Testing

Use the interactive API documentation at http://localhost:8000/docs to test all endpoints directly in your browser.

## 🛠️ Development

### Adding New Features

1. **New API endpoints**: Add to appropriate router in `app/api/routes/`
2. **New events**: Define in `app/core/config.py` and handle in services
3. **New data models**: Add to `app/models/schemas.py`
4. **New business logic**: Implement in `app/services/`

### Database Schema (Redis Keys)

- `chat_queue` - List of queued chats
- `agents` - Hash of agent data
- `chat_data` - Hash of chat information
- `chat_events` - Hash of event logs
- `chat_metrics` - Hash of calculated metrics
- `agent_chats:{agent_id}` - Set of active chats per agent

## 📈 Monitoring

### Health Check
```bash
curl http://localhost:8000/health
```

### System Status
```bash
curl http://localhost:8000/api/v1/admin/system/status
```

### Global Metrics
```bash
curl http://localhost:8000/api/v1/chat/metrics/global
```

## 🐛 Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   - Ensure Redis server is running
   - Check Redis configuration in `app/core/config.py`

2. **Socket.IO Connection Issues**
   - Check browser console for errors
   - Verify CORS settings
   - Ensure WebSocket support

3. **Mock Data Issues**
   - Check Redis for existing data
   - Restart application to reload mock data

4. **Agent Can't Claim Chats**
   - Verify agent is in "available" status
   - Check if agent has reached max concurrent chats
   - Ensure chat is still in queue

### Debug Mode

Set `DEBUG = True` in `app/core/config.py` for detailed logging.

## 📄 License

This project is for demonstration purposes. Feel free to modify and extend for your needs.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check Redis logs and application logs
4. Open an issue with detailed error information

---

**Built with ❤️ using FastAPI, Redis, and Socket.IO**